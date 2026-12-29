"""Add one link to a published record, through Zenodo's current records API.

The older API does not keep every detail of a record, for example author roles, so
update-metadata refuses records with such details. This command sends the record back as
Zenodo describes it plus one link, reads the saved edit, and publishes it only if nothing
else changed.
"""

from __future__ import annotations

import copy
import re

import metadata_updates as updates
import zenodo


def reduced(value):
    """Keep only the id of vocabulary entries; Zenodo adds their titles when it answers."""
    if isinstance(value, dict):
        if "id" in value and isinstance(value.get("title"), dict):
            return {"id": value["id"]}
        return {key: reduced(item) for key, item in value.items()}
    return [reduced(item) for item in value] if isinstance(value, list) else value


def content(record: dict) -> dict:
    """The editable content of a record, in the form in which Zenodo accepts it back."""
    try:
        result = {"metadata": reduced(record["metadata"]), "custom_fields": reduced(record["custom_fields"]),
                  "access": {key: record["access"][key] for key in ("record", "files", "embargo")},
                  "pids": record["pids"],
                  "files": {key: record["files"][key] for key in ("enabled", "default_preview", "order")
                            if record["files"].get(key)}}
        links = result["metadata"].setdefault("related_identifiers", [])
    except (AttributeError, KeyError, TypeError) as exc:
        raise zenodo.DepositError("Cannot read the record's current metadata; nothing was sent") from exc
    if not result["files"].get("enabled") or not isinstance(links, list):
        raise zenodo.DepositError("This command supports only records with files; nothing was sent")
    return result


def same(one: dict, two: dict) -> bool:
    """Equal content. Saving may remove HTML class attributes from a description; nothing else may differ."""
    def plain(item):
        item = copy.deepcopy(item)
        text = item["metadata"].get("description")
        if isinstance(text, str):
            item["metadata"]["description"] = re.sub(r'\s+class="[^"]*"', "", text)
        return item
    return plain(one) == plain(two)


def with_link(item: dict, link: dict) -> dict:
    metadata = item["metadata"]
    return {**item, "metadata": {**metadata, "related_identifiers": [*metadata["related_identifiers"], link]}}


def attempt(operation):
    """Send one write. The read that follows it decides the outcome, so no write is repeated."""
    try:
        return operation(), None
    except zenodo.DepositError as exc:
        return {}, exc


def run_add_link(args, client=None) -> dict:
    record_id, relation = args.record_id, args.relation.lower()
    environment = "sandbox" if args.sandbox else "production"
    if type(record_id) is not int or record_id <= 0:
        raise zenodo.DepositError("record_id must be a positive integer for a specific record version")
    if args.confirm_id not in (None, record_id):
        raise zenodo.DepositError(f"This action requires --confirm-id {record_id}")
    if not zenodo.public_doi_url(args.doi) or not re.fullmatch("[a-z]+", relation):
        raise zenodo.DepositError("Give a bare DOI and one Zenodo relation, such as isObsoletedBy")
    link = {"identifier": args.doi, "scheme": "doi", "relation_type": {"id": relation}}
    if args.resource_type:
        link["resource_type"] = {"id": args.resource_type}
    if client is None:
        client = zenodo.ZenodoClient(environment, zenodo.token_for(environment))
    if args.confirm_id is None:
        return _add_link(client, record_id, environment, link, False)
    with updates.record_lock(record_id, environment):
        return _add_link(client, record_id, environment, link, True)


def _add_link(client, record_id: int, environment: str, link: dict, confirmed: bool) -> dict:
    deposit = client.get(record_id)
    updates.require_published(deposit, record_id)
    published = client.native_get(record_id)
    if str(published.get("id")) != str(record_id):
        raise zenodo.DepositError("Zenodo returned a different record; nothing was sent")
    before = content(published)
    links = before["metadata"]["related_identifiers"]
    after = with_link(before, link)
    try:  # of the public record, because the older API describes an open edit if there is one
        public_files = updates.file_snapshot({"files": list(published["files"]["entries"].values())})
    except (AttributeError, KeyError, TypeError) as exc:
        raise zenodo.DepositError("Cannot read the record's files; nothing was sent") from exc
    place = zenodo.STATE_DIR / f"link-{record_id}-{environment}.json"
    result = {"environment": environment, "id": record_id, "title": before["metadata"].get("title"),
              "doi": updates.record_doi(deposit), "record_url": zenodo.BASES[environment] + f"/records/{record_id}",
              "link": link, "existing_links": links}
    earlier = zenodo.read_json(place) if place.exists() else {}
    unconfirmed = earlier.get("phase") == "publish_requested"  # that run could not confirm what it published
    if any((str(item.get("identifier")).lower(), item.get("relation_type"))
           == (link["identifier"].lower(), link["relation_type"]) for item in links):
        if unconfirmed and earlier["link"] == link:
            if (not same(before, with_link(content(earlier["published_before"]), earlier["link"]))
                    or public_files != earlier["files"]):
                raise zenodo.DepositError("The record has this link, but an earlier run also left other changes. "
                                          f"Compare the record with its former content in {place}")
            if confirmed:
                return updates.complete(place, earlier, "published", result)
        return {**result, "state": "unchanged", "message": "The record already has this link"}
    if not confirmed:
        return {**result, "state": "preview"}
    if unconfirmed and earlier["link"] != link:
        raise zenodo.DepositError(f"The outcome of an earlier run that added {earlier['link']['identifier']} is not "
                                  f"confirmed. Run that command again first; its copy of the record is in {place}")

    session = {"id": record_id, "environment": environment, "link": link, "doi": updates.record_doi(deposit),
               "files": public_files, "published_before": published}
    updates.checkpoint(place, session, "prepared")
    opened_here = deposit["state"] == "done"
    try:
        error = attempt(lambda: client.native_edit(record_id))[1] if opened_here else None
        try:
            draft = content(client.native_get(record_id, draft=True))
        except zenodo.DepositError as exc:
            raise zenodo.DepositError(f"Cannot open an edit of the record: {error or exc}") from exc
        if not opened_here and not same(draft, before) and not same(draft, after):
            raise zenodo.DepositError("The record has an unpublished edit with other changes. Publish or "
                                      "discard that edit on Zenodo first")
        problems = None
        if not same(draft, after):
            answer, error = attempt(lambda: client.native_save(record_id, after))
            problems = answer.get("errors")
            draft = content(client.native_get(record_id, draft=True))
        if problems or not same(draft, after):
            attempt(lambda: client.native_discard(record_id))
            left = "still open; discard it on Zenodo" if client.get(record_id).get("state") != "done" else "discarded"
            raise zenodo.DepositError(f"The saved edit is not the record plus this link ({problems or error or 'content differs'}). "
                                      f"Nothing was published, and the edit is {left}")
        updates.unchanged_assets(client.get(record_id), session)
        updates.checkpoint(place, session, "publish_requested")
        error = attempt(lambda: client.native_publish(record_id))[1]
        deposit = client.get(record_id)
        updates.unchanged_assets(deposit, session)
        if deposit["state"] != "done" or not same(content(client.native_get(record_id)), after):
            raise zenodo.DepositError(f"Zenodo has not confirmed the new link ({error or 'content differs'})")
    except zenodo.DepositError as exc:
        raise zenodo.DepositError(f"{exc}. The same command can be run again: it never adds the link twice, and if "
                                  "the edit is still open and holds only this link, it continues that edit") from exc
    return updates.complete(place, session, "published", result)
