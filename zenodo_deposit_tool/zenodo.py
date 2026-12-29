#!/usr/bin/env python3
"""Dependency-free Zenodo upload and existing-record metadata client."""

from __future__ import annotations

import argparse
import hashlib
import html
import http.client
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / ".zenodo-state"
SECRETS = ROOT / ".secrets" / "zenodo.env"
BASES = {"production": "https://zenodo.org", "sandbox": "https://sandbox.zenodo.org"}
MAX_FILES = 100
MAX_BYTES = 50 * 1024**3
CHUNK = 1024 * 1024
USER_AGENT = "Math-Zenodo-Deposit-Tool/1.0"
MAX_RESPONSE_BYTES = 1024 * 1024
NATIVE = "application/vnd.inveniordm.v1+json"


class DepositError(Exception):
    pass


def response_error(status: int, result, body: bytes, token: str) -> str:
    """Describe failures without printing untrusted HTML or authentication secrets."""
    if isinstance(result, dict):
        detail = str(result.get("message", "Request failed"))
        if result.get("errors"):
            detail += "; " + str(result["errors"])
        detail = detail.replace(token, "[redacted]")[:2000]
        if status == 401:
            detail += "; check the token and selected production/sandbox environment"
        elif status == 403:
            detail += "; check record ownership and token scopes (deposit:write; deposit:actions for publishing)"
    elif status == 403 and b"unusual traffic" in body.lower():
        detail = ("Zenodo's HTML traffic filter rejected the request; this is not a JSON "
                  "credential error. The client sends an identifying User-Agent. "
                  "Do not create another deposit to work around this response")
    else:
        detail = "non-JSON response; the API operation could not be confirmed"
    if status == 429:
        detail += "; rate limited: wait before another request; no automatic retry was made"
    return f"Zenodo HTTP {status}: {detail}"


class PublicDOIRedirects(HTTPRedirectHandler):
    max_redirections = 3

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != "https" or target.username or target.password:
            raise HTTPError(req.full_url, code, "Unsafe DOI redirect", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def public_doi_url(doi) -> str | None:
    if not isinstance(doi, str) or not doi.startswith("10.") or "/" not in doi or any(c.isspace() for c in doi):
        return None
    try:
        return "https://doi.org/" + quote(doi, safe="/")
    except UnicodeError:
        return None


def doi_status(doi: str | None) -> dict:
    """Check public resolution separately, without sending the Zenodo API token."""
    if not doi:
        return {"status": "not_assigned"}
    url = public_doi_url(doi)
    if not url:
        return {"status": "unavailable", "message": "Invalid DOI in the API response"}
    request = Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with build_opener(PublicDOIRedirects()).open(request, timeout=10) as response:
            return {"status": "resolved" if 200 <= response.status < 300 else "unavailable",
                    "http_status": response.status,
                    "url": url, "resolved_url": response.url}
    except HTTPError as exc:
        exc.close()
        return {"status": "not_resolved" if exc.code == 404 else "unavailable",
                "http_status": exc.code, "url": url}
    except (OSError, URLError, http.client.HTTPException, ValueError, UnicodeError):
        return {"status": "unavailable", "url": url,
                "message": "Resolver check failed; publication status is unchanged"}


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DepositError(f"Cannot read JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise DepositError(f"Expected a JSON object in {path}")
    return value


def digest(path: Path, algorithm: str) -> str:
    h = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def load_manifest(path: Path) -> tuple[dict, list[dict]]:
    manifest = read_json(path)
    if set(manifest) != {"metadata", "files"}:
        raise DepositError("Manifest must contain exactly 'metadata' and 'files'")
    metadata = manifest["metadata"]
    if not isinstance(metadata, dict):
        raise DepositError("metadata must be an object")
    required = ("title", "description", "upload_type", "creators")
    for key in required:
        if not metadata.get(key):
            raise DepositError(f"Missing metadata.{key}")
    if metadata["upload_type"] == "publication" and not metadata.get("publication_type"):
        raise DepositError("Publication metadata needs publication_type")
    if not isinstance(metadata["creators"], list) or any(
        not isinstance(c, dict) or not c.get("name") for c in metadata["creators"]
    ):
        raise DepositError("creators must be a nonempty list of named people")
    files = manifest["files"]
    if not isinstance(files, list) or not files or len(files) > MAX_FILES:
        raise DepositError(f"files must contain 1 to {MAX_FILES} entries")
    prepared = []
    names = set()
    for item in files:
        if not isinstance(item, dict) or set(item) - {"path", "name"} or not item.get("path"):
            raise DepositError("Each file needs path and optional name only")
        local = (path.parent / item["path"]).resolve()
        name = item.get("name", local.name)
        if not isinstance(name, str) or not name or name in {".", ".."} or "/" in name or "\\" in name:
            raise DepositError(f"Invalid Zenodo filename: {name!r}")
        if name in names:
            raise DepositError(f"Duplicate Zenodo filename: {name}")
        if not local.is_file():
            raise DepositError(f"Missing file: {local}")
        size = local.stat().st_size
        if size > MAX_BYTES:
            raise DepositError(f"File exceeds Zenodo's documented 50 GB limit: {local}")
        names.add(name)
        prepared.append({"path": local, "name": name, "size": size,
                         "md5": digest(local, "md5"), "sha256": digest(local, "sha256")})
    if sum(f["size"] for f in prepared) > MAX_BYTES:
        raise DepositError("Files exceed Zenodo's documented 50 GB record limit")
    return metadata, prepared


def state_path(manifest: Path, environment: str) -> Path:
    key = hashlib.sha256(str(manifest).encode()).hexdigest()[:24]
    return STATE_DIR / f"{key}-{environment}.json"


def save_state(path: Path, value: dict) -> None:
    path.parent.mkdir(mode=0o700, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".zenodo-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2)
            stream.write("\n")
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def token_for(environment: str) -> str:
    variable = "ZENODO_SANDBOX_TOKEN" if environment == "sandbox" else "ZENODO_TOKEN"
    token = os.environ.get(variable, "").strip()
    if token:
        if "\n" in token or "\r" in token:
            raise DepositError("Invalid token")
        return token
    if SECRETS.exists():
        if SECRETS.stat().st_mode & 0o077:
            raise DepositError(f"Private key file must have mode 600: {SECRETS}")
        for line in SECRETS.read_text(encoding="utf-8").splitlines():
            if line.startswith(variable + "="):
                token = line.partition("=")[2].strip().strip('"').strip("'")
                break
    if not token:
        raise DepositError(f"Set {variable} in the environment or {SECRETS}")
    if "\n" in token or "\r" in token:
        raise DepositError("Invalid token")
    return token


class ZenodoClient:
    def __init__(self, environment: str, token: str):
        self.base = BASES[environment]
        self.host = urlsplit(self.base).hostname
        self.token = token

    def request(self, method: str, url: str, payload: dict | None = None,
                file: Path | None = None, accept: str = "application/json",
                allow_empty: bool = False) -> dict:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname != self.host or parsed.port not in (None, 443) or parsed.username:
            raise DepositError("Refusing an API URL outside the selected Zenodo environment")
        target = parsed.path + (("?" + parsed.query) if parsed.query else "")
        headers = {"Authorization": f"Bearer {self.token}", "Accept": accept,
                   "User-Agent": USER_AGENT}
        data = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(data))
        elif file is not None:
            headers["Content-Type"] = "application/octet-stream"
            headers["Content-Length"] = str(file.stat().st_size)
        conn = http.client.HTTPSConnection(self.host, timeout=120)
        try:
            conn.putrequest(method, target)
            for key, value in headers.items():
                conn.putheader(key, value)
            conn.endheaders()
            if data is not None:
                conn.send(data)
            elif file is not None:
                with file.open("rb") as stream:
                    for block in iter(lambda: stream.read(CHUNK), b""):
                        conn.send(block)
            response = conn.getresponse()
            body = response.read(MAX_RESPONSE_BYTES + 1)
            status = response.status
        except (OSError, http.client.HTTPException) as exc:
            raise DepositError(f"Zenodo connection failed: {str(exc).replace(self.token, '[redacted]')}") from exc
        finally:
            conn.close()
        try:
            result = json.loads(body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            result = None
        if not 200 <= status < 300:
            raise DepositError(response_error(status, result, body, self.token))
        if allow_empty and not body:
            return {}
        if len(body) > MAX_RESPONSE_BYTES or not isinstance(result, dict) or not result:
            raise DepositError("Unexpected or incomplete Zenodo JSON response; operation outcome "
                               "is unconfirmed. Inspect the saved draft/account before retrying")
        return result

    def create(self, metadata: dict) -> dict:
        return self.request("POST", self.base + "/api/deposit/depositions", {"metadata": metadata})

    def get(self, deposit_id: int) -> dict:
        return self.request("GET", self.base + f"/api/deposit/depositions/{deposit_id}")

    def native_get(self, deposit_id: int, draft: bool = False) -> dict:
        suffix = "/draft" if draft else ""
        return self.request("GET", self.base + f"/api/records/{deposit_id}{suffix}", accept=NATIVE)

    def native_edit(self, record_id: int) -> dict:
        return self.request("POST", self.base + f"/api/records/{record_id}/draft", accept=NATIVE)

    def native_save(self, record_id: int, record: dict) -> dict:
        return self.request("PUT", self.base + f"/api/records/{record_id}/draft", record, accept=NATIVE)

    def native_publish(self, record_id: int) -> dict:
        return self.request("POST", self.base + f"/api/records/{record_id}/draft/actions/publish", accept=NATIVE)

    def native_discard(self, record_id: int) -> None:
        self.request("DELETE", self.base + f"/api/records/{record_id}/draft", accept=NATIVE, allow_empty=True)

    def update(self, deposit_id: int, metadata: dict) -> dict:
        return self.request("PUT", self.base + f"/api/deposit/depositions/{deposit_id}", {"metadata": metadata})

    def upload(self, bucket: str, entry: dict) -> dict:
        return self.request("PUT", bucket.rstrip("/") + "/" + quote(entry["name"]), file=entry["path"])

    def publish(self, deposit_id: int) -> dict:
        return self.request("POST", self.base + f"/api/deposit/depositions/{deposit_id}/actions/publish")

    def new_version(self, record_id: int) -> dict:
        return self.request("POST", self.base + f"/api/deposit/depositions/{record_id}/actions/newversion")

    def delete_file(self, deposit_id: int, file_id: str) -> None:
        self.request("DELETE", self.base + f"/api/deposit/depositions/{deposit_id}/files/{quote(file_id, safe='')}",
                     allow_empty=True)

    def edit(self, deposit_id: int) -> dict:
        return self.request("POST", self.base + f"/api/deposit/depositions/{deposit_id}/actions/edit")

    def discard(self, deposit_id: int) -> dict:
        return self.request("POST", self.base + f"/api/deposit/depositions/{deposit_id}/actions/discard")


def server_files(deposit: dict) -> dict:
    result = {}
    files = deposit.get("files")
    if not isinstance(files, list):
        raise DepositError("Zenodo returned an invalid file list")
    for item in files:
        if not isinstance(item, dict):
            raise DepositError("Zenodo returned an invalid file entry")
        name = item.get("filename") or item.get("key") or item.get("name")
        if not isinstance(name, str) or not name or name in result:
            raise DepositError("Zenodo returned an invalid file list")
        result[name] = item
    return result


def matching_file(remote: dict, local: dict) -> bool:
    checksum = str(remote.get("checksum", "")).lower().removeprefix("md5:")
    size = remote.get("filesize", remote.get("size"))
    return checksum == local["md5"] and str(size) == str(local["size"])


def validate_record(deposit: dict, expected_id: int) -> None:
    if type(deposit.get("id")) is not int or deposit["id"] != expected_id:
        raise DepositError("Zenodo returned a different deposition ID")
    if type(deposit.get("submitted")) is not bool:
        raise DepositError("Zenodo returned an invalid publication state")


def verify(deposit: dict, metadata: dict, files: list[dict]) -> list[dict]:
    normalizations = []
    remote_metadata = deposit.get("metadata", {})
    if not isinstance(remote_metadata, dict):
        raise DepositError("Zenodo returned invalid metadata")
    for key, value in metadata.items():
        remote_value = remote_metadata.get(key)
        # Zenodo stores plain-text descriptions in an HTML field. Accept only
        # its exact entity escaping, without hiding edits or lost HTML markup.
        escaped_plain_text = (
            key == "description" and isinstance(value, str)
            and not re.search(r"<(?:/?[A-Za-z]|[!?])[^>]*>", value)
            and html.unescape(value) == value
            and remote_value == html.escape(value, quote=False)
        )
        # Observed on simple paragraph descriptions: Zenodo changes U+2019
        # apostrophes to ASCII. Do not generalize this to tags, attributes,
        # other punctuation, or any other metadata field.
        paragraph_apostrophes = (
            key == "description" and isinstance(value, str) and "\u2019" in value
            and re.fullmatch(r"(?:<p>[^<>]*</p>)+", value) is not None
            and remote_value == value.replace("\u2019", "'")
        )
        # The deposition API adds null for an omitted creator affiliation.
        # Preserve supplied fields and order; accept only that exact addition.
        creator_null_affiliation = (
            key == "creators" and isinstance(value, list)
            and isinstance(remote_value, list) and len(remote_value) == len(value)
            and all(isinstance(wanted, dict) and isinstance(actual, dict)
                    and (actual == wanted or
                         ("affiliation" not in wanted
                          and actual == {**wanted, "affiliation": None}))
                    for wanted, actual in zip(value, remote_value))
        )
        # The legacy API omits an explicitly empty related-identifiers list.
        # Accept absence only, never null, lost nonempty links, or other fields.
        empty_related_identifiers_omitted = (
            key == "related_identifiers" and type(value) is list and not value
            and key not in remote_metadata
        )
        if remote_value != value and not (escaped_plain_text or paragraph_apostrophes
                                         or creator_null_affiliation
                                         or empty_related_identifiers_omitted):
            raise DepositError(f"Remote metadata differs at '{key}'; inspect the draft")
        if remote_value != value:
            normalizations.append({"field": key, "kind": (
                "plain_text_html_entities" if escaped_plain_text
                else "paragraph_apostrophes_u2019_to_ascii" if paragraph_apostrophes
                else "omitted_creator_affiliation_to_null" if creator_null_affiliation
                else "empty_related_identifiers_omitted")})
    remote_files = server_files(deposit)
    expected = {f["name"] for f in files}
    if set(remote_files) != expected:
        raise DepositError(f"Remote file list differs; expected {sorted(expected)}, found {sorted(remote_files)}")
    for entry in files:
        if not matching_file(remote_files[entry["name"]], entry):
            raise DepositError(f"Remote checksum/size differs for {entry['name']}")
    return normalizations


def unlisted(deposit: dict, metadata: dict) -> dict:
    """Fields of the deposit that the manifest does not set, except values that Zenodo fills in itself."""
    own_doi = re.compile(rf"10\.(?:5281|5072)/zenodo\.{deposit['id']}")
    automatic = {"prereserve_doi": lambda value: True, "imprint_publisher": lambda value: value == "Zenodo",
                 "doi": lambda value: not value or own_doi.fullmatch(str(value))}
    return {key: value for key, value in deposit["metadata"].items()
            if key not in metadata and not (key in automatic and automatic[key](value))}


def check_remote(summary: dict, deposit: dict, metadata: dict, files: list[dict]) -> None:
    """Compare Zenodo's copy with the manifest, and list fields that the manifest does not set."""
    summary["metadata_normalizations"] = verify(deposit, metadata, files)
    extra = unlisted(deposit, metadata)
    if "doi" in extra and not deposit["submitted"]:  # Zenodo keeps it when the metadata is replaced
        raise DepositError(f"The draft has the DOI {extra['doi']}, which the manifest does not set. "
                           "Staging again does not remove it: remove it from the draft on Zenodo")
    summary["metadata_not_in_manifest"] = sorted(extra)


def local_state(path: Path, environment: str) -> tuple[Path, dict | None]:
    place = state_path(path, environment)
    state = read_json(place) if place.exists() else None
    if state and (state.get("manifest") != str(path) or state.get("environment") != environment
                  or not isinstance(state.get("id"), int)):
        raise DepositError(f"Invalid local draft state: {place}")
    return place, state


def concept_id(deposit: dict) -> str:
    value = str(deposit.get("conceptrecid") or "")
    if not value.isdigit():
        raise DepositError("Zenodo did not return the record's version family (conceptrecid)")
    return value


def start_new_version(client: ZenodoClient, record_id: int, summary: dict) -> tuple[dict, dict]:
    """Open the unpublished next version of a published record; return its state and deposit.

    Zenodo answers this action with the draft, which holds copies of the published
    files. While such a draft exists it refuses the same request with HTTP 400, so a
    lost response cannot be recovered by repeating it.
    """
    parent = client.get(record_id)
    validate_record(parent, record_id)
    if not parent["submitted"]:
        raise DepositError(f"Record {record_id} is not published; a new version needs a published record")
    family = concept_id(parent)
    link = str(client.new_version(record_id).get("links", {}).get("latest_draft") or "")
    match = re.fullmatch(r"https://[^/]+/api/(?:deposit/depositions|records)/(\d+)(?:/draft)?", link)
    if not match or int(match.group(1)) == record_id:
        raise DepositError(f"Zenodo did not return a new draft for record {record_id}; use its latest version")
    draft_id = int(match.group(1))
    draft = client.get(draft_id)
    validate_record(draft, draft_id)
    if draft["submitted"] or concept_id(draft) != family:
        raise DepositError(f"Draft {draft_id} is not an unpublished version of record {record_id}")
    summary["new_version_of"] = record_id
    # Only these copies of already published files may be removed from the draft.
    inherited = {name: str(item.get("checksum", "")).lower().removeprefix("md5:")
                 for name, item in server_files(parent).items()}
    return {"id": draft_id, "new_version_of": record_id, "conceptrecid": family,
            "inherited_md5": inherited}, draft


def remove_inherited_files(client: ZenodoClient, state: dict, deposit: dict, files: list[dict]) -> dict:
    """Drop the previous version's files from a new-version draft unless the manifest repeats them."""
    wanted = {f["name"]: f for f in files}
    removed = False
    for name, item in server_files(deposit).items():
        if name in wanted and matching_file(item, wanted[name]):
            continue
        checksum = str(item.get("checksum", "")).lower().removeprefix("md5:")
        if not checksum or state["inherited_md5"].get(name) != checksum:
            continue  # Not from the published version: the usual conflict checks report it.
        if not isinstance(item.get("id"), str) or not item["id"]:
            raise DepositError(f"Zenodo returned no file ID for {name}")
        client.delete_file(state["id"], item["id"])
        removed = True
    return client.get(state["id"]) if removed else deposit


def published_summary(summary: dict, deposit: dict, state: dict, place: Path,
                      environment: str, check_doi: bool) -> dict:
    raw_doi = deposit.get("doi") or deposit.get("metadata", {}).get("doi")
    doi_url = public_doi_url(raw_doi)
    doi = raw_doi if doi_url else None
    record_url = BASES[environment] + f"/records/{state['id']}"
    initial_doi_status = "not_checked" if doi_url else "unavailable" if raw_doi else "not_assigned"
    summary.update({"id": state["id"], "state": "published", "doi": doi,
                    "doi_url": doi_url, "record_url": record_url,
                    "url": doi_url or record_url,
                    "verified_utc": datetime.now(timezone.utc).isoformat(),
                    "doi_resolution": {"status": initial_doi_status}})
    if raw_doi and not doi_url:
        summary["doi_warning"] = "Invalid DOI in the API response; publication is confirmed"
    # Preserve confirmed publication before a separate network check can fail.
    def persist():
        summary["receipt_saved"] = True
        summary.pop("receipt_warning", None)
        try:
            save_state(place, {**state, "publication": summary})
        except OSError:
            summary["receipt_saved"] = False
            summary["receipt_warning"] = ("Publication is confirmed, but its local receipt could not "
                                          "be saved. Retain this output; use inspect to recover it")

    persist()
    if check_doi:
        summary["doi_resolution"] = doi_status(raw_doi)
        persist()
    return summary


def run(args: argparse.Namespace, client: ZenodoClient | None = None) -> dict:
    if args.command in {"metadata", "update-metadata", "publish-metadata", "discard-metadata"}:
        from metadata_updates import run_metadata
        return run_metadata(args, client)
    if args.command == "add-link":
        from add_link import run_add_link
        return run_add_link(args, client)
    path = args.manifest.resolve()
    metadata, files = load_manifest(path)
    environment = "sandbox" if args.sandbox else "production"
    summary = {"environment": environment, "title": metadata["title"],
               "files": [{"name": f["name"], "size": f["size"], "sha256": f["sha256"]} for f in files]}
    if args.command == "check":
        return summary
    place, state = local_state(path, environment)
    if client is None:
        client = ZenodoClient(environment, token_for(environment))
    if args.command == "stage":
        parent_id = getattr(args, "new_version_of", None)
        if state and parent_id != state.get("new_version_of"):
            raise DepositError("The saved draft was started with a different --new-version-of value")
        if state:
            deposit = client.get(state["id"])
            validate_record(deposit, state["id"])
            if deposit.get("submitted"):
                raise DepositError("Local draft is already published")
        elif parent_id is not None:
            try:
                started, deposit = start_new_version(client, parent_id, summary)
                state = {"manifest": str(path), "environment": environment, **started}
                save_state(place, state)
            except (DepositError, OSError) as exc:
                raise DepositError(f"{exc}. No draft ID was saved. Zenodo refuses a new version while an "
                                   "unpublished one holds files: if your uploads page shows such a draft "
                                   "of this record, delete it there before staging again") from exc
        else:
            try:
                deposit = client.create(metadata)
            except DepositError as exc:
                raise DepositError(f"{exc}. No draft ID was saved; reconcile your Zenodo account "
                                   "before restaging if the request may have reached the server") from exc
            deposit_id = deposit.get("id")
            if type(deposit_id) is not int or deposit_id <= 0:
                raise DepositError("Zenodo did not return a deposition ID; inspect your account before retrying")
            state = {"manifest": str(path), "environment": environment, "id": deposit_id}
            try:
                save_state(place, state)
            except OSError as exc:
                raise DepositError(f"Draft {deposit_id} was created but its local state could not be saved. "
                                   "Retain this ID and reconcile it before restaging") from exc
            validate_record(deposit, deposit_id)
        deposit_id = state["id"]
        if "new_version_of" in state:
            if concept_id(deposit) != state["conceptrecid"]:
                raise DepositError("The draft no longer belongs to the intended record")
            deposit = remove_inherited_files(client, state, deposit, files)
        remote_files = server_files(deposit)
        expected = {f["name"] for f in files}
        extra = set(remote_files) - expected
        if extra:
            raise DepositError(f"Draft contains files absent from manifest: {sorted(extra)}")
        for entry in files:
            existing = remote_files.get(entry["name"])
            if existing:
                if not matching_file(existing, entry):
                    raise DepositError(f"Draft file differs: {entry['name']}. Remove that file from the draft on Zenodo, then stage again.")
                continue
            bucket = deposit.get("links", {}).get("bucket")
            if not bucket:
                raise DepositError("Zenodo did not return a file bucket URL")
            client.upload(bucket, entry)
        client.update(deposit_id, metadata)
        deposit = client.get(deposit_id)
        validate_record(deposit, deposit_id)
        check_remote(summary, deposit, metadata, files)
        try:
            save_state(place, {**state, "not_in_manifest": unlisted(deposit, metadata)})
        except OSError as exc:
            raise DepositError(f"Draft {deposit_id} is staged but its local state could not be saved; stage again") from exc
        summary.update({"id": deposit_id, "draft_url": deposit.get("links", {}).get("html"), "state": "ready_to_publish"})
        return summary
    if not state:
        raise DepositError("No saved draft for this manifest/environment; run stage first")
    deposit = client.get(state["id"])
    validate_record(deposit, state["id"])
    if "new_version_of" in state:
        if concept_id(deposit) != state["conceptrecid"]:
            raise DepositError("The saved draft does not belong to the intended record")
        summary.update({"new_version_of": state["new_version_of"],
                        "all_versions_doi": f"10.5281/zenodo.{state['conceptrecid']}"})
    if args.command == "inspect":
        check_remote(summary, deposit, metadata, files)
        if deposit.get("submitted"):
            return published_summary(summary, deposit, state, place, environment,
                                     getattr(args, "check_doi", False))
        summary.update({"id": state["id"], "state": "ready_to_publish",
                        "url": deposit.get("links", {}).get("html")})
        return summary
    if args.confirm_id != state["id"]:
        raise DepositError(f"Publishing requires --confirm-id {state['id']}")
    check_remote(summary, deposit, metadata, files)
    if deposit.get("submitted"):
        summary["already_published"] = True
        return published_summary(summary, deposit, state, place, environment, True)
    shown = state.get("not_in_manifest", {})  # by the last stage
    changed = sorted(key for key, value in unlisted(deposit, metadata).items() if key not in shown or shown[key] != value)
    if changed:
        raise DepositError(f"The draft has fields that the last stage did not show: {changed}. Add them to the "
                           "manifest, or run stage again to replace the draft's metadata")
    publish_error = None
    try:
        client.publish(state["id"])
    except DepositError as exc:
        publish_error = exc
    # A POST may succeed remotely even if its response is lost. Never POST twice.
    try:
        published = client.get(state["id"])
    except DepositError as exc:
        detail = f"{publish_error}; " if publish_error else ""
        raise DepositError(f"{detail}Publication outcome is unconfirmed: {exc}. "
                           "Run inspect on this saved draft before any further publication action") from exc
    validate_record(published, state["id"])
    if not published["submitted"]:
        detail = f"{publish_error}; " if publish_error else ""
        raise DepositError(f"{detail}Zenodo has not confirmed publication. "
                           "Run inspect on this saved draft; no publication retry was made")
    try:
        check_remote(summary, published, metadata, files)
    except DepositError as exc:
        raise DepositError(f"Zenodo reports publication, but verification failed: {exc}. "
                           "Inspect this record; do not create a replacement deposit") from exc
    if publish_error:
        summary["recovered_after_publish_error"] = True
    return published_summary(summary, published, state, place, environment, True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    for command in ("check", "stage", "inspect", "publish"):
        sub = subcommands.add_parser(command)
        sub.add_argument("manifest", type=Path)
        sub.add_argument("--sandbox", action="store_true", help="Use sandbox.zenodo.org and its separate token")
        if command == "inspect":
            sub.add_argument("--check-doi", action="store_true", help="Also check public DOI resolution")
        if command == "stage":
            sub.add_argument("--new-version-of", type=int, metavar="ID",
                             help="Stage a new version of this published record instead of a new record")
        if command == "publish":
            sub.add_argument("--confirm-id", type=int, required=True)
    for command in ("metadata", "update-metadata", "publish-metadata", "discard-metadata"):
        sub = subcommands.add_parser(command)
        sub.add_argument("record_id", type=int, help="ID of this specific record version")
        sub.add_argument("--sandbox", action="store_true", help="Use the separate sandbox environment")
        if command == "update-metadata":
            sub.add_argument("patch", type=Path, help="JSON object containing a partial metadata object")
            mode = sub.add_mutually_exclusive_group()
            mode.add_argument("--dry-run", action="store_true", help="Preview only (the default)")
            mode.add_argument("--confirm-id", type=int, help="Stage edits to this exact record; does not publish")
        elif command != "metadata":
            sub.add_argument("--confirm-id", type=int, required=True)
    sub = subcommands.add_parser("add-link", help="Add one related work to a published record")
    sub.add_argument("record_id", type=int, help="ID of this specific record version")
    sub.add_argument("--relation", required=True, help="Zenodo relation, for example isObsoletedBy")
    sub.add_argument("--doi", required=True, help="DOI of the related work")
    sub.add_argument("--resource-type", help="Type of the related work, for example publication-preprint")
    sub.add_argument("--confirm-id", type=int, help="Publish the change to this exact record; otherwise preview only")
    sub.add_argument("--sandbox", action="store_true", help="Use the separate sandbox environment")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), indent=2))
    except DepositError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # The metadata module uses the same client/state globals when invoked as a script.
    sys.modules["zenodo"] = sys.modules[__name__]
    raise SystemExit(main())
