"""Offline checks for adding a link to a published record that has rich metadata."""

import argparse
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import add_link
import metadata_updates as updates
import zenodo

TITLES = {"title": {"en": "Shown by Zenodo"}}
DOI = "10.5281/zenodo.200"
LINK = {"identifier": DOI, "scheme": "doi", "relation_type": {"id": "isobsoletedby"},
        "resource_type": {"id": "publication-preprint"}}


def with_titles(value):
    """Zenodo answers every vocabulary entry with its title."""
    if isinstance(value, dict):
        return {"id": value["id"], **TITLES} if set(value) == {"id"} else {k: with_titles(v) for k, v in value.items()}
    return [with_titles(item) for item in value] if isinstance(value, list) else value


class NativeZenodo:
    """Record 123 with an author role, a repository link and a chosen preview file.

    As in Zenodo's source: a save replaces metadata, custom fields and the preview choice,
    reports problems in "errors" instead of failing, and refuses vocabulary titles; the
    draft is removed by publishing or discarding it. The older API (get) shows the files of
    an open edit, and the current one lists the public files with the public record.
    """

    def __init__(self):
        self.stored = {
            "metadata": {"title": "Old paper", "publisher": "Zenodo", "publication_date": "2026-07-30",
                         "description": '<p class="x">Text</p>', "resource_type": {"id": "publication-preprint"},
                         "creators": [{"person_or_org": {"type": "personal", "name": "Kriebel, Alec",
                                                         "given_name": "Alec", "family_name": "Kriebel"},
                                       "role": {"id": "researcher"}}],
                         "rights": [{"id": "cc-by-4.0"}],
                         "related_identifiers": [{"identifier": "https://example.org", "scheme": "url",
                                                  "relation_type": {"id": "isdocumentedby"}}]},
            "custom_fields": {"code:codeRepository": "https://example.org/code"},
            "access": {"record": "public", "files": "public", "embargo": {"active": False, "reason": None}},
            "pids": {"doi": {"identifier": "10.5281/zenodo.123", "provider": "datacite", "client": "datacite"}},
            "files": {"enabled": True, "default_preview": "paper.pdf", "order": []}}
        self.draft = None
        self.entries = [{"filename": "paper.pdf", "checksum": "a" * 32, "filesize": 42}]
        self.draft_entries = None  # if an open edit has other files
        self.writes, self.lost, self.errors, self.spoil = [], {}, None, None

    # reading
    def get(self, record_id):
        entries = self.draft_entries if self.draft and self.draft_entries else self.entries
        return {"id": record_id, "submitted": True, "state": "inprogress" if self.draft else "done",
                "doi": "10.5281/zenodo.123", "metadata": {"title": "Old paper"}, "files": copy.deepcopy(entries)}

    def native_get(self, record_id, draft=False):
        if draft and self.draft is None:
            raise zenodo.DepositError("Zenodo HTTP 404: no draft")
        source = copy.deepcopy(self.draft if draft else self.stored)
        if not draft and source["files"]["enabled"]:
            source["files"]["entries"] = {item["filename"]: {"key": item["filename"], "size": item["filesize"],
                                                             "checksum": "md5:" + item["checksum"]} for item in self.entries}
        return {"id": str(record_id), "status": "published", **with_titles(source),
                "access": {**source["access"], "status": "open"}}

    # writing; lost[name] is "before" or "after" the request took effect
    def write(self, name, effect):
        self.writes.append(name)
        mode = self.lost.pop(name, None)
        if mode != "before":
            answer = effect()
        if mode:
            raise zenodo.DepositError("Zenodo connection failed")
        return answer

    def native_edit(self, record_id):
        def effect():
            self.draft = self.draft or copy.deepcopy(self.stored)
            return self.native_get(record_id, draft=True)
        return self.write("edit", effect)

    def native_save(self, record_id, record):
        assert "'title': {" not in str(record), "titles are output only"
        def effect():
            self.draft = copy.deepcopy({key: record[key] for key in self.stored})
            self.draft["files"] = {"default_preview": None, "order": [], **self.draft["files"]}
            self.draft["metadata"]["description"] = self.draft["metadata"]["description"].replace(' class="x"', "")
            if self.spoil:
                self.spoil(self.draft)
            return {**self.native_get(record_id, draft=True), **({"errors": self.errors} if self.errors else {})}
        return self.write("save", effect)

    def native_publish(self, record_id):
        def effect():
            self.stored, self.draft = self.draft, None
            self.entries, self.draft_entries = self.draft_entries or self.entries, None
            return self.native_get(record_id)
        return self.write("publish", effect)

    def native_discard(self, record_id):
        def effect():
            self.draft = None
        return self.write("discard", effect)


class AddLinkTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        patcher = patch.object(zenodo, "STATE_DIR", Path(directory.name) / "state")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.client = NativeZenodo()
        self.before = copy.deepcopy(self.client.stored)

    def call(self, confirm_id=123, doi=DOI, relation="isObsoletedBy", record_id=123):
        return zenodo.run(argparse.Namespace(command="add-link", record_id=record_id, relation=relation, doi=doi,
                                             resource_type="publication-preprint", confirm_id=confirm_id,
                                             sandbox=False), self.client)

    def assert_only_link_added(self):
        expected = copy.deepcopy(self.before)
        expected["metadata"]["related_identifiers"].append(LINK)
        self.assertTrue(add_link.same(self.client.stored, expected))
        self.assertIsNone(self.client.draft)

    def assert_untouched(self):
        self.assertEqual(self.client.stored, self.before)

    def test_preview_sends_nothing(self):
        result = self.call(confirm_id=None)
        self.assertEqual((result["state"], result["link"], self.client.writes), ("preview", LINK, []))
        self.assertFalse(zenodo.STATE_DIR.exists())

    def test_adds_the_link_and_nothing_else_and_a_repeat_sends_nothing(self):
        result = self.call()
        self.assertEqual((result["state"], result["receipt_saved"]), ("published", True))
        self.assertEqual(self.client.writes, ["edit", "save", "publish"])
        self.assert_only_link_added()
        self.assertEqual(self.client.stored["files"]["default_preview"], "paper.pdf")
        receipt = zenodo.read_json(Path(result["session_file"]))
        self.assertEqual(receipt["phase"], "published")
        self.assertEqual(add_link.content(receipt["published_before"]), add_link.content(self.before))
        self.assertEqual(self.call()["state"], "unchanged")
        self.assertEqual(self.call(doi=DOI.upper())["state"], "unchanged")
        self.assertEqual(self.client.writes, ["edit", "save", "publish"])

    def test_a_lost_answer_is_settled_by_reading_or_by_running_again(self):
        for name in ("edit", "save", "publish"):
            for mode in ("before", "after"):
                with self.subTest(name=name, mode=mode):
                    self.client = NativeZenodo()
                    self.client.lost = {name: mode}
                    if mode == "after":
                        self.assertEqual(self.call()["state"], "published")
                        self.assertEqual(self.client.writes, ["edit", "save", "publish"])
                    else:
                        with self.assertRaisesRegex(zenodo.DepositError, "can be run again"):
                            self.call()
                        self.assert_untouched()
                        self.assertEqual(self.call()["state"], "published")
                    self.assert_only_link_added()

    def test_any_other_change_is_discarded_before_publication(self):
        changes = {
            "role": lambda r: r["metadata"]["creators"][0].pop("role"),
            "repository": lambda r: r["custom_fields"].clear(),
            "text": lambda r: r["metadata"].update(description="<p>Other</p>"),
            "old link": lambda r: r["metadata"]["related_identifiers"].pop(0),
            "preview": lambda r: r["files"].update(default_preview=None),
            "access": lambda r: r["access"].update(files="restricted"),
        }
        for name, spoil in changes.items():
            with self.subTest(name):
                self.client = NativeZenodo()
                self.client.spoil = spoil
                with self.assertRaisesRegex(zenodo.DepositError, "Nothing was published, and the edit is discarded"):
                    self.call()
                self.assertEqual(self.client.writes, ["edit", "save", "discard"])
                self.assertIsNone(self.client.draft)
                self.assert_untouched()

    def test_reported_problems_and_a_failed_discard_are_stated(self):
        self.client.errors = [{"field": "metadata.related_identifiers.1", "messages": ["Invalid value"]}]
        with self.assertRaisesRegex(zenodo.DepositError, "Invalid value.*edit is discarded"):
            self.call()
        self.assert_untouched()
        self.client.lost = {"discard": "before"}
        with self.assertRaisesRegex(zenodo.DepositError, "still open; discard it on Zenodo"):
            self.call()
        self.assert_untouched()

    def test_an_edit_with_other_changes_is_left_alone(self):
        self.client.draft = copy.deepcopy(self.client.stored)
        self.client.draft["metadata"]["title"] = "Being edited in the browser"
        with self.assertRaisesRegex(zenodo.DepositError, "unpublished edit with other changes"):
            self.call()
        self.assertEqual((self.client.writes, self.client.draft["metadata"]["title"]),
                         ([], "Being edited in the browser"))
        self.assert_untouched()

    def test_changed_files_stop_the_publication(self):
        original, added = self.client.entries[0], {"filename": "new.txt", "checksum": "c" * 32, "filesize": 1}
        for entries in ([{**original, "checksum": "b" * 32}], [original, added], [added]):
            with self.subTest("changed while saving", entries=entries):
                self.client = NativeZenodo()
                self.client.spoil = lambda record: setattr(self.client, "draft_entries", entries)
                with self.assertRaisesRegex(zenodo.DepositError, "files changed"):
                    self.call()
                self.assertNotIn("publish", self.client.writes)
                self.assert_untouched()
            for metadata in (self.before["metadata"], {**self.before["metadata"], "related_identifiers": [
                    *self.before["metadata"]["related_identifiers"], LINK]}):
                with self.subTest("changed in an open edit", entries=entries):
                    self.client = NativeZenodo()
                    self.client.draft = {**copy.deepcopy(self.before), "metadata": copy.deepcopy(metadata)}
                    self.client.draft_entries = entries
                    with self.assertRaisesRegex(zenodo.DepositError, "files changed"):
                        self.call()
                    self.assertNotIn("publish", self.client.writes)
                    self.assert_untouched()

    def test_a_repeat_does_not_hide_other_changes_published_by_an_unconfirmed_run(self):
        publish = self.client.native_publish
        def edited_in_the_browser(record_id):
            self.client.draft["metadata"]["title"] = "Changed at the last moment"
            return publish(record_id)
        self.client.native_publish = edited_in_the_browser
        with self.assertRaisesRegex(zenodo.DepositError, "not confirmed the new link .content differs"):
            self.call()
        for confirm_id in (123, None):
            with self.assertRaisesRegex(zenodo.DepositError, "also left other changes"):
                self.call(confirm_id=confirm_id)
        self.client.stored["metadata"]["title"] = "Old paper"
        self.client.entries[0]["filesize"] += 1
        with self.assertRaisesRegex(zenodo.DepositError, "also left other changes"):
            self.call()
        self.client.entries[0]["filesize"] -= 1
        self.assertEqual((self.call(confirm_id=None)["state"], self.call()["state"], self.call()["state"]),
                         ("unchanged", "published", "unchanged"))
        self.assertEqual(self.client.writes, ["edit", "save", "publish"])
        self.assert_only_link_added()

    def test_an_unconfirmed_run_is_settled_before_another_link_is_added(self):
        other = "10.5281/zenodo.77"
        for mode in ("before", "after"):
            with self.subTest(mode):
                self.client = NativeZenodo()
                self.client.lost = {"publish": mode}
                read = self.client.native_get
                def unreadable_after_publishing(record_id, draft=False):
                    if "publish" in self.client.writes:
                        raise zenodo.DepositError("Zenodo connection failed")
                    return read(record_id, draft)
                with patch.object(self.client, "native_get", side_effect=unreadable_after_publishing):
                    with self.assertRaisesRegex(zenodo.DepositError, "can be run again"):
                        self.call()
                place = zenodo.STATE_DIR / "link-123-production.json"
                kept, writes = place.read_text(), list(self.client.writes)
                self.assertEqual(self.call(confirm_id=None, doi=other)["state"], "preview")
                with self.assertRaisesRegex(zenodo.DepositError, "added " + DOI + " is not confirmed"):
                    self.call(doi=other)
                self.assertEqual((place.read_text(), self.client.writes), (kept, writes))
                self.assertEqual(self.call()["state"], "published")
                self.assert_only_link_added()
                self.assertEqual(self.call(doi=other)["state"], "published")
                self.assertEqual([item["identifier"] for item in self.client.stored["metadata"]["related_identifiers"]],
                                 ["https://example.org", DOI, other])
                place.unlink()

    def test_a_link_that_exists_is_not_compared_with_another_unconfirmed_run(self):
        self.call()
        place = zenodo.STATE_DIR / "link-123-production.json"
        session = zenodo.read_json(place)
        session.update(phase="publish_requested", link={**session["link"], "identifier": "10.5281/zenodo.77"})
        zenodo.save_state(place, session)
        self.assertEqual(self.call()["state"], "unchanged")
        self.assertEqual(zenodo.read_json(place)["phase"], "publish_requested")

    def test_a_refused_edit_is_reported_with_its_own_reason(self):
        with patch.object(self.client, "native_edit", side_effect=zenodo.DepositError("Zenodo HTTP 403: Permission denied")):
            with self.assertRaisesRegex(zenodo.DepositError, "Cannot open an edit of the record: Zenodo HTTP 403"):
                self.call()
        self.assert_untouched()

    def test_wrong_arguments_and_unsupported_records_send_nothing(self):
        for arguments in ({"confirm_id": 124}, {"record_id": 0, "confirm_id": None}, {"doi": "https://doi.org/" + DOI},
                          {"doi": "10.5281/a b"}, {"relation": "is-obsoleted by"}):
            with self.subTest(arguments), self.assertRaises(zenodo.DepositError):
                self.call(**arguments)
        with patch.object(self.client, "entries", [{"filename": "paper.pdf", "checksum": "?", "filesize": 42}]):
            with self.assertRaisesRegex(zenodo.DepositError, "invalid remote filename/checksum/size"):
                self.call()
        self.client.stored["files"] = {"enabled": False}
        with self.assertRaisesRegex(zenodo.DepositError, "only records with files"):
            self.call()
        self.assertEqual(self.client.writes, [])

    def test_requests_use_the_records_api(self):
        client, calls = zenodo.ZenodoClient("production", "secret"), []
        with patch.object(client, "request", side_effect=lambda *a, **k: calls.append((a, k)) or {}):
            client.native_edit(5), client.native_save(5, {"metadata": {}}), client.native_publish(5), client.native_discard(5)
        base = "https://zenodo.org/api/records/5/draft"
        self.assertEqual([call[0] for call in calls], [("POST", base), ("PUT", base, {"metadata": {}}),
                                                       ("POST", base + "/actions/publish"), ("DELETE", base)])
        self.assertTrue(all(call[1]["accept"] == zenodo.NATIVE for call in calls))
        self.assertTrue(calls[3][1]["allow_empty"])

    def test_the_older_command_points_here(self):
        with self.assertRaisesRegex(zenodo.DepositError, "add-link"):
            updates.require_legacy_coverage(self.before)


if __name__ == "__main__":
    unittest.main()
