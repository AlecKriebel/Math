"""Offline checks for the local Zenodo deposit flow."""

import argparse
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError
from urllib.request import Request

import zenodo


class FakeZenodo:
    def __init__(self):
        self.records = {}
        self.creates = 0
        self.uploads = 0
        self.publishes = 0

    def create(self, metadata):
        self.creates += 1
        record = {"id": 123, "metadata": copy.deepcopy(metadata), "files": [],
                  "submitted": False, "links": {"bucket": "https://zenodo.org/api/files/test",
                                                 "html": "https://zenodo.org/deposit/123"}}
        self.records[123] = record
        return copy.deepcopy(record)

    def get(self, deposit_id):
        return copy.deepcopy(self.records[deposit_id])

    def upload(self, bucket, entry):
        self.uploads += 1
        self.records[123]["files"].append({"filename": entry["name"],
                                            "checksum": "md5:" + entry["md5"],
                                            "filesize": entry["size"]})
        return {}

    def update(self, deposit_id, metadata):
        self.records[deposit_id]["metadata"] = copy.deepcopy(metadata)
        return self.get(deposit_id)

    def publish(self, deposit_id):
        self.publishes += 1
        self.records[deposit_id]["submitted"] = True
        self.records[deposit_id]["doi"] = "10.5281/zenodo.123"
        return self.get(deposit_id)


class FakeVersionedZenodo(FakeZenodo):
    """Published record 100 (family 99) whose next draft, 123, inherits its files."""

    def __init__(self):
        super().__init__()
        self.new_versions = 0
        self.deleted = []
        self.draft_id = 123
        self.lose_response = False
        self.ignore_existing_draft = False
        self.records[100] = {"id": 100, "conceptrecid": "99", "submitted": True, "links": {},
                             "metadata": {"title": "Old title"}, "doi": "10.5281/zenodo.100",
                             "files": [self.file("old.pdf", b"old paper"), self.file("notes.txt", b"kept notes")]}

    @staticmethod
    def file(name, content):
        return {"id": "id-" + name, "filename": name, "filesize": len(content),
                "checksum": hashlib.md5(content).hexdigest()}

    def new_version(self, record_id):
        self.new_versions += 1
        link = f"https://zenodo.org/api/deposit/depositions/{self.draft_id}"
        if self.draft_id not in self.records:
            draft = copy.deepcopy(self.records[record_id])
            del draft["doi"]
            draft.update({"id": self.draft_id, "submitted": False,
                          "links": {"bucket": "https://zenodo.org/api/files/test", "latest_draft": link,
                                    "html": "https://zenodo.org/deposit/123"}})
            self.records[self.draft_id] = draft
        elif not self.ignore_existing_draft:  # as Zenodo does while the draft holds files
            raise zenodo.DepositError("Zenodo HTTP 400: Please remove all files first.")
        if self.lose_response:
            self.lose_response = False
            raise zenodo.DepositError("connection lost")
        return {**self.get(self.draft_id), "links": {"latest_draft": link}}

    def delete_file(self, deposit_id, file_id):
        self.deleted.append((deposit_id, file_id))
        record = self.records[deposit_id]
        record["files"] = [item for item in record["files"] if item.get("id") != file_id]


class NewVersionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        patcher = patch.object(zenodo, "STATE_DIR", root / "state")
        patcher.start()
        self.addCleanup(patcher.stop)
        (root / "paper.pdf").write_bytes(b"new paper")
        (root / "notes.txt").write_bytes(b"kept notes")
        self.manifest = root / "deposit.json"
        self.metadata = {"title": "New title", "description": "Abstract", "upload_type": "publication",
                         "publication_type": "preprint", "creators": [{"name": "Kriebel, Alec"}]}
        self.manifest.write_text(json.dumps({"metadata": self.metadata,
                                            "files": [{"path": "paper.pdf"}, {"path": "notes.txt"}]}))
        self.client = FakeVersionedZenodo()
        patcher = patch.object(zenodo, "doi_status", return_value={"status": "not_resolved", "http_status": 404})
        patcher.start()
        self.addCleanup(patcher.stop)

    def call(self, command, **options):
        args = argparse.Namespace(command=command, manifest=self.manifest, sandbox=False,
                                  confirm_id=options.pop("confirm_id", None), check_doi=False, **options)
        return zenodo.run(args, self.client)

    def names(self, record_id):
        return sorted(item["filename"] for item in self.client.records[record_id]["files"])

    def test_replaces_inherited_files_resumes_and_leaves_the_old_version_alone(self):
        before = copy.deepcopy(self.client.records[100])
        staged = self.call("stage", new_version_of=100)
        self.assertEqual((staged["id"], staged["new_version_of"]), (123, 100))
        self.assertEqual(self.client.deleted, [(123, "id-old.pdf")])
        self.assertEqual(self.names(123), ["notes.txt", "paper.pdf"])
        self.assertEqual(self.client.records[123]["metadata"], self.metadata)
        self.call("stage", new_version_of=100)
        self.assertEqual((self.client.new_versions, self.client.uploads, self.client.creates), (1, 1, 0))
        self.assertEqual(self.call("inspect")["all_versions_doi"], "10.5281/zenodo.99")
        with self.assertRaisesRegex(zenodo.DepositError, "confirm-id"):
            self.call("publish", confirm_id=100)
        self.assertEqual(self.client.publishes, 0)
        published = self.call("publish", confirm_id=123)
        self.assertEqual(published["doi"], "10.5281/zenodo.123")
        self.assertEqual(self.client.records[100], before)

    def test_resume_needs_the_same_record(self):
        self.call("stage", new_version_of=100)
        for other in (None, 101):
            with self.assertRaisesRegex(zenodo.DepositError, "different --new-version-of"):
                self.call("stage", new_version_of=other)

    def test_an_ordinary_draft_cannot_become_a_new_version(self):
        self.manifest.write_text(json.dumps({"metadata": self.metadata, "files": [{"path": "paper.pdf"}]}))
        self.call("stage")
        with self.assertRaisesRegex(zenodo.DepositError, "different --new-version-of"):
            self.call("stage", new_version_of=100)
        self.assertEqual(self.client.new_versions, 0)

    def test_after_a_lost_response_the_user_is_told_to_delete_the_draft(self):
        self.client.lose_response = True
        for reason in ("connection lost", "remove all files first"):
            with self.assertRaisesRegex(zenodo.DepositError, f"{reason}.*delete it there before staging again"):
                self.call("stage", new_version_of=100)
        del self.client.records[123]
        self.assertEqual(self.call("stage", new_version_of=100)["id"], 123)

    def test_unsaved_draft_id_is_reported(self):
        with patch.object(zenodo, "save_state", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(zenodo.DepositError, "disk full.*delete it there before staging again"):
                self.call("stage", new_version_of=100)

    def test_unpublished_parent_and_wrong_drafts_are_rejected_before_any_change(self):
        self.client.records[100]["submitted"] = False
        with self.assertRaisesRegex(zenodo.DepositError, "not published"):
            self.call("stage", new_version_of=100)
        self.assertEqual(self.client.new_versions, 0)
        self.client.records[100]["submitted"] = True
        self.client.ignore_existing_draft = True
        self.client.draft_id = 100
        with self.assertRaisesRegex(zenodo.DepositError, "did not return a new draft"):
            self.call("stage", new_version_of=100)
        for change in ({"conceptrecid": "55"}, {"submitted": True}):
            self.client.draft_id = 123
            self.client.records[123] = {**copy.deepcopy(self.client.records[100]), "id": 123,
                                        "submitted": False, **change}
            with self.assertRaisesRegex(zenodo.DepositError, "not an unpublished version"):
                self.call("stage", new_version_of=100)
        self.assertEqual((self.client.deleted, self.client.uploads), ([], 0))

    def test_files_added_elsewhere_are_never_deleted(self):
        self.client.ignore_existing_draft = True
        self.client.new_version(100)
        for name, content, message in (("extra.txt", b"mine", "absent from manifest"),
                                       ("paper.pdf", b"another paper", "Draft file differs")):
            self.client.records[123]["files"].append(self.client.file(name, content))
            with self.assertRaisesRegex(zenodo.DepositError, message):
                self.call("stage", new_version_of=100)
            self.assertIn(name, self.names(123))
            self.client.records[123]["files"].pop()

    def test_publish_stops_if_the_draft_left_the_record_family(self):
        self.call("stage", new_version_of=100)
        self.client.records[123]["conceptrecid"] = "55"
        for command, options in (("stage", {"new_version_of": 100}), ("inspect", {}), ("publish", {"confirm_id": 123})):
            with self.assertRaisesRegex(zenodo.DepositError, "intended record"):
                self.call(command, **options)
        self.assertEqual(self.client.publishes, 0)

    def test_only_file_deletion_accepts_an_empty_reply(self):
        connection = MagicMock()
        connection.getresponse.return_value = SimpleNamespace(status=204, read=lambda maximum: b"")
        client = zenodo.ZenodoClient("production", "private-token")
        with patch.object(zenodo.http.client, "HTTPSConnection", return_value=connection):
            client.delete_file(123, "a/b")
            connection.putrequest.assert_called_once_with("DELETE", "/api/deposit/depositions/123/files/a%2Fb")
            with self.assertRaises(zenodo.DepositError):
                client.new_version(100)


class DepositFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.state_patch = patch.object(zenodo, "STATE_DIR", root / "state")
        self.state_patch.start()
        self.addCleanup(self.state_patch.stop)
        (root / "paper.pdf").write_bytes(b"paper content")
        self.manifest = root / "deposit.json"
        self.metadata = {"title": "Test paper", "description": "Abstract", "upload_type": "publication",
                         "publication_type": "preprint", "creators": [{"name": "Kriebel, Alec"}]}
        self.write_manifest()
        self.client = FakeZenodo()
        self.doi_patch = patch.object(zenodo, "doi_status", return_value={"status": "not_resolved", "http_status": 404})
        self.doi_check = self.doi_patch.start()
        self.addCleanup(self.doi_patch.stop)

    def write_manifest(self, files=None):
        self.manifest.write_text(json.dumps({"metadata": self.metadata,
                                            "files": files or [{"path": "paper.pdf"}]}))

    def call(self, command, confirm_id=None, check_doi=False):
        args = argparse.Namespace(command=command, manifest=self.manifest, sandbox=False,
                                  confirm_id=confirm_id, check_doi=check_doi)
        return zenodo.run(args, self.client)

    def test_stage_resumes_and_publish_requires_exact_id(self):
        checked = self.call("check")
        self.assertEqual(checked["files"][0]["sha256"], hashlib.sha256(b"paper content").hexdigest())
        first = self.call("stage")
        self.assertEqual(first["id"], 123)
        self.call("stage")
        self.assertEqual((self.client.creates, self.client.uploads), (1, 1))
        self.assertEqual(self.call("inspect")["state"], "ready_to_publish")
        with self.assertRaisesRegex(zenodo.DepositError, "confirm-id"):
            self.call("publish", 999)
        self.assertEqual(self.client.publishes, 0)
        result = self.call("publish", 123)
        self.assertEqual(result["doi"], "10.5281/zenodo.123")
        with self.assertRaisesRegex(zenodo.DepositError, "already published"):
            self.call("stage")

    def test_omitted_creator_affiliation_null_preserves_manifest(self):
        self.metadata['creators'][0]['orcid'] = '0009-0001-9320-500X'
        self.write_manifest()
        original = self.manifest.read_bytes()
        self.call('stage')
        self.client.records[123]['metadata']['creators'][0]['affiliation'] = None
        expected = [{'field': 'creators', 'kind': 'omitted_creator_affiliation_to_null'}]
        self.assertEqual(self.call('inspect')['metadata_normalizations'], expected)
        self.assertEqual(self.call('publish', 123)['metadata_normalizations'], expected)
        self.assertEqual(self.manifest.read_bytes(), original)
        self.assertEqual(self.client.publishes, 1)

    def test_creator_affiliation_exception_rejects_substantive_or_extra_changes(self):
        creator = {'name': 'Kriebel, Alec', 'orcid': '0009-0001-9320-500X'}
        self.metadata['creators'] = [creator]
        self.write_manifest()
        self.call('stage')
        cases = [
            [{**creator, 'affiliation': ''}],
            [{**creator, 'affiliation': 'Changed institution'}],
            [{**creator, 'affiliation': None, 'name': 'Changed author'}],
            [{**creator, 'affiliation': None, 'orcid': 'Changed identifier'}],
            [{**creator, 'affiliation': None, 'unrequested': None}],
            [{'name': creator['name'], 'affiliation': None}],
            [], [creator, creator], None,
        ]
        for actual in cases:
            with self.subTest(actual=actual):
                self.client.records[123]['metadata']['creators'] = actual
                with self.assertRaisesRegex(zenodo.DepositError, 'metadata differs'):
                    self.call('publish', 123)
                self.assertEqual(self.client.publishes, 0)
        self.metadata['creators'] = [{**creator, 'affiliation': None}]
        self.write_manifest()
        self.client.records[123]['metadata']['creators'] = [creator]
        with self.assertRaisesRegex(zenodo.DepositError, 'metadata differs'):
            self.call('publish', 123)
        self.metadata['creators'] = [creator, {'name': 'Second author'}]
        self.write_manifest()
        self.client.records[123]['metadata']['creators'] = list(reversed(self.metadata['creators']))
        with self.assertRaisesRegex(zenodo.DepositError, 'metadata differs'):
            self.call('publish', 123)
        self.assertEqual(self.client.publishes, 0)

    def test_plain_description_entity_encoding_preserves_metadata_and_publication(self):
        self.metadata["description"] = "For 1 <= p < infinity & p > 0, the author's claim holds."
        self.write_manifest()
        original_manifest = self.manifest.read_bytes()
        self.call("stage")
        self.client.records[123]["metadata"]["description"] = (
            "For 1 &lt;= p &lt; infinity &amp; p &gt; 0, the author's claim holds."
        )
        self.assertEqual(self.call("inspect")["state"], "ready_to_publish")
        self.assertEqual(self.call("publish", 123)["state"], "published")
        self.assertEqual(self.client.publishes, 1)
        self.assertEqual(self.manifest.read_bytes(), original_manifest)

    def test_encoding_does_not_accept_changed_text_html_or_other_fields(self):
        cases = [
            ("description", "For 1 <= p < infinity", "For 2 &lt;= p &lt; infinity"),
            ("description", "<b>Claim</b>", "&lt;b&gt;Claim&lt;/b&gt;"),
            ("description", '<a href="https://example.org">Claim</a>', "Claim"),
            ("description", "1 < p", "<p>1 &lt; p</p>"),
            ("description", "A &amp; B", "A &amp;amp; B"),
            ("description", "A &#38; B", "A &amp;#38; B"),
            ("description", "A &#x26; B", "A &amp;#x26; B"),
            ("title", "1 < p", "1 &lt; p"),
        ]
        self.call("stage")
        for field, expected, actual in cases:
            with self.subTest(field=field, expected=expected):
                self.metadata[field] = expected
                self.write_manifest()
                self.client.records[123]["metadata"] = copy.deepcopy(self.metadata)
                self.client.records[123]["metadata"][field] = actual
                with self.assertRaisesRegex(zenodo.DepositError, "metadata differs"):
                    self.call("publish", 123)
                self.assertEqual(self.client.publishes, 0)

    def test_exact_preencoded_description_remains_valid(self):
        self.metadata["description"] = "A &amp; B and 1 &lt; p"
        self.write_manifest()
        self.assertEqual(self.call("stage")["state"], "ready_to_publish")
        self.assertEqual(self.call("publish", 123)["state"], "published")

    def test_paragraph_apostrophe_normalization_is_reported_without_editing_manifest(self):
        self.metadata["description"] = "<p>Yang’s inequality.</p><p>The report’s question.</p>"
        self.write_manifest()
        original = self.manifest.read_bytes()
        self.call("stage")
        self.client.records[123]["metadata"]["description"] = self.metadata["description"].replace("’", "'")
        inspected = self.call("inspect")
        expected = [{"field": "description", "kind": "paragraph_apostrophes_u2019_to_ascii"}]
        self.assertEqual(inspected["metadata_normalizations"], expected)
        self.assertEqual(self.call("publish", 123)["metadata_normalizations"], expected)
        self.assertEqual(self.manifest.read_bytes(), original)
        self.assertEqual(self.client.publishes, 1)

    def test_apostrophe_exception_rejects_other_changes_and_attributes(self):
        cases = [
            ("description", "<p>Yang’s bound: 4.</p>", "<p>Yang's bound: 5.</p>"),
            ("description", "<p>Yang’s bound.</p>", "Yang's bound."),
            ("description", '<p title="Yang’s">Bound.</p>', '<p title="Yang\'s">Bound.</p>'),
            ("description", '<p><a href="https://example.org/Yang’s">Claim</a></p>', '<p><a href="https://example.org/Yang\'s">Claim</a></p>'),
            ("description", "<p>Yang’s bound—strict.</p>", "<p>Yang's bound-strict.</p>"),
            ("description", "<p>Yang’s and report’s.</p>", "<p>Yang's and report’s.</p>"),
            ("title", "Yang’s bound", "Yang's bound"),
        ]
        self.call("stage")
        for field, expected, actual in cases:
            with self.subTest(field=field, expected=expected):
                self.metadata[field] = expected
                self.write_manifest()
                self.client.records[123]["metadata"] = copy.deepcopy(self.metadata)
                self.client.records[123]["metadata"][field] = actual
                with self.assertRaisesRegex(zenodo.DepositError, "metadata differs"):
                    self.call("publish", 123)
                self.assertEqual(self.client.publishes, 0)

    def test_empty_related_identifiers_omission_preserves_manifest_and_one_publish(self):
        self.metadata["related_identifiers"] = []
        self.write_manifest()
        original = self.manifest.read_bytes()
        original_get = self.client.get

        def server_omits_empty_list(deposit_id):
            record = original_get(deposit_id)
            if record["metadata"].get("related_identifiers") == []:
                record["metadata"].pop("related_identifiers")
            return record

        expected = [{"field": "related_identifiers",
                     "kind": "empty_related_identifiers_omitted"}]
        with patch.object(self.client, "get", side_effect=server_omits_empty_list):
            self.assertEqual(self.call("stage")["metadata_normalizations"], expected)
            self.assertEqual(self.call("inspect")["metadata_normalizations"], expected)
            self.assertEqual(self.call("publish", 123)["metadata_normalizations"], expected)
            self.call("publish", 123)
        self.assertEqual((self.client.creates, self.client.uploads,
                          self.client.publishes), (1, 1, 1))
        self.assertEqual(self.manifest.read_bytes(), original)

    def test_empty_related_omission_exception_rejects_loss_null_and_other_types(self):
        cases = [
            ([], None), ([], ""), ([], {}), ([], False), ([], 0),
            ([], [{"identifier": "https://example.org/code", "relation": "cites"}]),
        ]
        for wanted, actual in cases:
            with self.subTest(wanted=wanted, actual=actual):
                with self.assertRaises(zenodo.DepositError):
                    zenodo.verify({"metadata": {"related_identifiers": actual},
                                   "files": []},
                                  {"related_identifiers": wanted}, [])
        for wanted in (None, "", {}, False, 0, (),
                       [{"identifier": "https://example.org/code", "relation": "cites"}]):
            with self.subTest(missing_for=wanted):
                if wanted is None:
                    # Exact None equality is preexisting behavior, not this exception.
                    continue
                with self.assertRaises(zenodo.DepositError):
                    zenodo.verify({"metadata": {}, "files": []},
                                  {"related_identifiers": wanted}, [])

    def test_empty_related_exception_keeps_other_metadata_and_assets_strict(self):
        for key in ("keywords", "references", "creators", "title", "description"):
            with self.subTest(missing_other_field=key):
                with self.assertRaises(zenodo.DepositError):
                    zenodo.verify({"metadata": {}, "files": []}, {key: []}, [])
        with self.assertRaisesRegex(zenodo.DepositError, "file list"):
            zenodo.verify({"metadata": {}, "files": []},
                          {"related_identifiers": []},
                          [{"name": "paper.pdf", "size": 1, "md5": "a" * 32}])

    def test_published_retry_is_read_only_but_still_checks_id_and_manifest(self):
        self.call("stage")
        first = self.call("publish", 123)
        self.assertEqual(first["state"], "published")
        self.assertEqual(first["doi_resolution"]["status"], "not_resolved")
        self.assertEqual(first["record_url"], "https://zenodo.org/records/123")
        retry = self.call("publish", 123)
        self.assertTrue(retry["already_published"])
        self.assertEqual(self.client.publishes, 1)
        with self.assertRaisesRegex(zenodo.DepositError, "confirm-id"):
            self.call("publish", 124)
        self.metadata["title"] = "Changed title"
        self.write_manifest()
        with self.assertRaisesRegex(zenodo.DepositError, "metadata differs"):
            self.call("publish", 123)
        self.assertEqual(self.client.publishes, 1)

    def test_publish_timeout_recovers_saved_record_without_second_post(self):
        self.call("stage")
        publish = self.client.publish

        def committed_but_response_lost(deposit_id):
            publish(deposit_id)
            raise zenodo.DepositError("connection timed out")

        def check_after_saved(doi):
            state = zenodo.read_json(zenodo.state_path(self.manifest.resolve(), "production"))
            self.assertEqual(state["publication"]["state"], "published")
            self.assertEqual(state["publication"]["doi_resolution"]["status"], "not_checked")
            return {"status": "unavailable"}

        self.doi_check.side_effect = check_after_saved
        with patch.object(self.client, "publish", side_effect=committed_but_response_lost):
            result = self.call("publish", 123)
        self.assertTrue(result["recovered_after_publish_error"])
        self.assertEqual(result["state"], "published")
        self.assertEqual(result["doi_resolution"]["status"], "unavailable")
        self.assertEqual(self.client.publishes, 1)
        self.assertTrue(result["receipt_saved"])

    def test_unconfirmed_post_does_not_claim_publication_or_retry(self):
        self.call("stage")
        for response in (None, zenodo.DepositError("request rejected")):
            with self.subTest(response=response):
                with patch.object(self.client, "publish", side_effect=response, return_value={}) as publish:
                    with self.assertRaisesRegex(zenodo.DepositError, "not confirmed publication"):
                        self.call("publish", 123)
                    publish.assert_called_once_with(123)
        self.doi_check.assert_not_called()

    def test_unavailable_post_confirmation_reports_uncertainty(self):
        self.call("stage")
        original = self.client.get(123)
        with patch.object(self.client, "get", side_effect=[original, zenodo.DepositError("offline")]):
            with patch.object(self.client, "publish", return_value={}) as publish:
                with self.assertRaisesRegex(zenodo.DepositError, "outcome is unconfirmed.*Run inspect"):
                    self.call("publish", 123)
                publish.assert_called_once_with(123)

    def test_identity_and_boolean_state_are_required_before_publication(self):
        self.call("stage")
        for key, value, pattern in [("id", 999, "different deposition"),
                                    ("submitted", "false", "invalid publication state")]:
            with self.subTest(key=key):
                original = self.client.records[123][key]
                self.client.records[123][key] = value
                with self.assertRaisesRegex(zenodo.DepositError, pattern):
                    self.call("publish", 123)
                self.client.records[123][key] = original
        self.assertEqual(self.client.publishes, 0)

    def test_receipt_disk_failure_preserves_confirmed_publication_result(self):
        self.call("stage")
        with patch.object(zenodo, "save_state", side_effect=OSError("disk full")):
            result = self.call("publish", 123)
        self.assertEqual(result["state"], "published")
        self.assertFalse(result["receipt_saved"])
        self.assertIn("Publication is confirmed", result["receipt_warning"])

    def test_malformed_doi_cannot_prevent_saved_publication(self):
        self.call("stage")
        publish = self.client.publish

        def malformed_doi(deposit_id):
            record = publish(deposit_id)
            self.client.records[deposit_id]["doi"] = 123
            return record

        self.doi_check.return_value = {"status": "unavailable"}
        with patch.object(self.client, "publish", side_effect=malformed_doi):
            result = self.call("publish", 123)
        self.assertEqual(result["state"], "published")
        self.assertIsNone(result["doi"])
        self.assertTrue(result["receipt_saved"])
        self.assertIn("publication is confirmed", result["doi_warning"])
        self.assertEqual(result["doi_resolution"]["status"], "unavailable")
        saved = zenodo.read_json(zenodo.state_path(self.manifest.resolve(), "production"))
        self.assertEqual(saved["publication"]["state"], "published")

    def test_missing_doi_does_not_negate_publication(self):
        self.call("stage")
        self.client.records[123]["submitted"] = True
        result = self.call("inspect")
        self.assertEqual(result["state"], "published")
        self.assertEqual(result["doi_resolution"]["status"], "not_assigned")
        self.assertEqual(result["url"], "https://zenodo.org/records/123")

    def test_post_publish_mismatch_explicitly_reports_published_but_unverified(self):
        self.call("stage")
        publish = self.client.publish

        def corrupt_metadata(deposit_id):
            publish(deposit_id)
            self.client.records[deposit_id]["metadata"]["title"] = "Other title"
            return {}

        with patch.object(self.client, "publish", side_effect=corrupt_metadata):
            with self.assertRaisesRegex(zenodo.DepositError, "reports publication, but verification failed"):
                self.call("publish", 123)
        self.doi_check.assert_not_called()

    def test_inspect_doi_check_is_opt_in_and_recovers_existing_receipt(self):
        self.call("stage")
        self.client.publish(123)
        result = self.call("inspect")
        self.assertEqual(result["doi_resolution"]["status"], "not_checked")
        self.doi_check.assert_not_called()
        self.assertEqual(self.call("inspect", check_doi=True)["doi_resolution"]["status"], "not_resolved")
        self.doi_check.assert_called_once_with("10.5281/zenodo.123")

    def test_fields_that_stage_did_not_show_block_publication(self):
        self.assertEqual(self.call("stage")["metadata_not_in_manifest"], [])
        remote = self.client.records[123]["metadata"]
        remote.update(notes="Added elsewhere", prereserve_doi={"recid": 123})
        self.assertEqual(self.call("inspect")["metadata_not_in_manifest"], ["notes"])
        with self.assertRaisesRegex(zenodo.DepositError, r"last stage did not show: \['notes'\]"):
            self.call("publish", confirm_id=123)
        # A field that Zenodo itself sets is shown by stage. It may stay, but not change.
        update = self.client.update
        with patch.object(self.client, "update", side_effect=lambda *a: (update(*a), self.client.records[123]["metadata"].update(notes="Set by Zenodo"))):
            self.assertEqual(self.call("stage")["metadata_not_in_manifest"], ["notes"])
        self.client.records[123]["metadata"]["notes"] = "Edited"
        with self.assertRaisesRegex(zenodo.DepositError, "last stage did not show"):
            self.call("publish", confirm_id=123)
        self.assertEqual(self.client.publishes, 0)
        self.client.records[123]["metadata"]["notes"] = "Set by Zenodo"
        result = self.call("publish", confirm_id=123)
        self.assertEqual((result["state"], result["metadata_not_in_manifest"]), ("published", ["notes"]))

    def test_a_foreign_doi_or_publisher_blocks_publication(self):
        self.call("stage")
        remote = self.client.records[123]["metadata"]
        remote.update(doi="10.5281/zenodo.123", imprint_publisher="Zenodo")
        self.assertEqual(self.call("inspect")["metadata_not_in_manifest"], [])
        remote["imprint_publisher"] = "Another publisher"
        self.assertEqual(self.call("inspect")["metadata_not_in_manifest"], ["imprint_publisher"])
        with self.assertRaisesRegex(zenodo.DepositError, r"last stage did not show: \['imprint_publisher'\]"):
            self.call("publish", confirm_id=123)
        # Zenodo keeps the DOI of a draft when the metadata is replaced.
        update = self.client.update
        for doi in ("10.1234/other.work", "10.1234/zenodo.123", "10.5281/zenodo.1234"):
            keep = lambda *a: (update(*a), self.client.records[123]["metadata"].update(doi=doi))
            with self.subTest(doi), patch.object(self.client, "update", side_effect=keep):
                for command, options in (("stage", {}), ("inspect", {}), ("publish", {"confirm_id": 123})):
                    with self.assertRaisesRegex(zenodo.DepositError, "remove it from the draft on Zenodo"):
                        self.call(command, **options)
        self.assertEqual(self.client.publishes, 0)
        self.assertEqual(self.call("stage")["metadata_not_in_manifest"], [])
        self.client.records[123]["metadata"].update(doi="10.5281/zenodo.123", imprint_publisher="Zenodo")
        self.assertEqual(self.call("publish", confirm_id=123)["state"], "published")

    def test_a_doi_in_the_manifest_is_compared_and_may_be_foreign(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["metadata"]["doi"] = "10.1234/journal"
        self.manifest.write_text(json.dumps(manifest))
        self.assertEqual(self.call("stage")["metadata_not_in_manifest"], [])
        self.client.records[123]["metadata"]["doi"] = "10.1234/other.work"
        with self.assertRaisesRegex(zenodo.DepositError, "differs at 'doi'"):
            self.call("publish", confirm_id=123)
        self.assertEqual(self.client.publishes, 0)

    def test_state_saved_by_an_older_version_of_the_tool(self):
        self.call("stage")
        place = zenodo.state_path(self.manifest.resolve(), "production")
        state = zenodo.read_json(place)
        del state["not_in_manifest"]
        zenodo.save_state(place, state)
        self.client.records[123]["metadata"]["notes"] = "Added elsewhere"
        with self.assertRaisesRegex(zenodo.DepositError, "run stage again"):
            self.call("publish", confirm_id=123)
        del self.client.records[123]["metadata"]["notes"]
        self.assertEqual(self.call("publish", confirm_id=123)["state"], "published")

    def test_an_unsaved_stage_is_not_reported_as_ready(self):
        self.call("stage")
        with patch.object(zenodo, "save_state", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(zenodo.DepositError, "could not be saved; stage again"):
                self.call("stage")
        self.assertEqual(self.call("stage")["state"], "ready_to_publish")

    def test_ambiguous_creation_demands_account_reconciliation(self):
        with patch.object(self.client, "create", side_effect=zenodo.DepositError("connection lost")):
            with self.assertRaisesRegex(zenodo.DepositError, "reconcile your Zenodo account"):
                self.call("stage")

    def test_malformed_metadata_and_file_lists_are_controlled_errors(self):
        self.call("stage")
        for key, value in [("metadata", None), ("files", None), ("files", [None])]:
            with self.subTest(key=key, value=value):
                original = self.client.records[123][key]
                self.client.records[123][key] = value
                with self.assertRaises(zenodo.DepositError):
                    self.call("inspect")
                self.client.records[123][key] = original

    def test_changed_file_and_unlisted_file_block_publication(self):
        self.call("stage")
        (self.manifest.parent / "paper.pdf").write_bytes(b"changed")
        with self.assertRaisesRegex(zenodo.DepositError, "checksum/size differs"):
            self.call("publish", 123)
        self.assertEqual(self.client.publishes, 0)
        (self.manifest.parent / "paper.pdf").write_bytes(b"paper content")
        self.client.records[123]["files"].append({"filename": "extra.txt", "checksum": "md5:0", "filesize": 1})
        with self.assertRaisesRegex(zenodo.DepositError, "file list differs"):
            self.call("publish", 123)

    def test_duplicate_names_rejected_before_network(self):
        self.write_manifest([{"path": "paper.pdf"}, {"path": "paper.pdf"}])
        with self.assertRaisesRegex(zenodo.DepositError, "Duplicate"):
            self.call("stage")
        self.assertEqual(self.client.creates, 0)

    def test_token_file_permissions_and_environment_separation(self):
        secrets = self.manifest.parent / "zenodo.env"
        secrets.write_text("ZENODO_TOKEN=production\nZENODO_SANDBOX_TOKEN=sandbox\n")
        with patch.object(zenodo, "SECRETS", secrets), patch.dict("os.environ", {}, clear=True):
            secrets.chmod(0o644)
            with self.assertRaisesRegex(zenodo.DepositError, "mode 600"):
                zenodo.token_for("production")
            secrets.chmod(0o600)
            self.assertEqual(zenodo.token_for("production"), "production")
            self.assertEqual(zenodo.token_for("sandbox"), "sandbox")

    def test_api_request_uses_bearer_header_and_rejects_other_hosts(self):
        class Response:
            status = 201

            def read(self, maximum):
                return b'{"id": 123}'

        class Connection:
            def __init__(self, host, timeout):
                self.host = host
                self.headers = {}
                self.body = b""

            def putrequest(self, method, target):
                self.method, self.target = method, target

            def putheader(self, key, value):
                self.headers[key] = value

            def endheaders(self):
                pass

            def send(self, data):
                self.body += data

            def getresponse(self):
                return Response()

            def close(self):
                pass

        connections = []

        def connect(host, timeout):
            connection = Connection(host, timeout)
            connections.append(connection)
            return connection

        client = zenodo.ZenodoClient("production", "private-token")
        with patch.object(zenodo.http.client, "HTTPSConnection", side_effect=connect):
            self.assertEqual(client.create(self.metadata)["id"], 123)
            with self.assertRaisesRegex(zenodo.DepositError, "outside"):
                client.request("PUT", "https://other.example/api/files/steal")
        self.assertEqual(len(connections), 1)
        self.assertEqual(connections[0].headers["Authorization"], "Bearer private-token")
        self.assertEqual(connections[0].headers["User-Agent"], "Math-Zenodo-Deposit-Tool/1.0")
        self.assertNotIn("private-token", connections[0].target)
        self.assertEqual(json.loads(connections[0].body), {"metadata": self.metadata})


class ResponseAndResolverTests(unittest.TestCase):
    def api_reply(self, status, body):
        response = SimpleNamespace(status=status, read=lambda maximum: body[:maximum])
        connection = MagicMock()
        connection.getresponse.return_value = response
        with patch.object(zenodo.http.client, "HTTPSConnection", return_value=connection):
            return zenodo.ZenodoClient("production", "private-token").get(123)

    def test_html_traffic_filter_is_distinguished_without_echoing_body(self):
        body = b"<html>restricted due to unusual traffic private-token <script>secret</script></html>"
        with self.assertRaises(zenodo.DepositError) as caught:
            self.api_reply(403, body)
        self.assertIn("HTML traffic filter", str(caught.exception))
        self.assertNotIn("private-token", str(caught.exception))
        self.assertNotIn("secret", str(caught.exception))

    def test_api_auth_errors_and_validation_details_are_redacted(self):
        for status, hint in [(401, "environment"), (403, "token scopes"), (429, "rate limited")]:
            with self.subTest(status=status):
                body = json.dumps({"message": "bad private-token", "errors": ["private-token"]}).encode()
                with self.assertRaises(zenodo.DepositError) as caught:
                    self.api_reply(status, body)
                self.assertIn(hint, str(caught.exception))
                self.assertNotIn("private-token", str(caught.exception))
                self.assertIn("[redacted]", str(caught.exception))

    def test_malformed_success_responses_are_never_treated_as_success(self):
        for body in [b"", b"{}", b"[]", b"<html>proxy error</html>", b"\xff",
                     b'{"data":"' + b"x" * zenodo.MAX_RESPONSE_BYTES + b'"}']:
            with self.subTest(prefix=body[:30]):
                with self.assertRaisesRegex(zenodo.DepositError, "unconfirmed"):
                    self.api_reply(200, body)

    def test_doi_check_reports_http_and_network_results_without_auth(self):
        for outcome, expected in [(404, "not_resolved"), (503, "unavailable"),
                                  (URLError("offline"), "unavailable"),
                                  (ValueError("Invalid IPv6 URL"), "unavailable"), (200, "resolved")]:
            with self.subTest(outcome=outcome):
                opener = MagicMock()
                if isinstance(outcome, int) and outcome != 200:
                    opener.open.side_effect = HTTPError("https://doi.org/test", outcome, "error", {}, None)
                elif isinstance(outcome, Exception):
                    opener.open.side_effect = outcome
                else:
                    opener.open.return_value.__enter__.return_value = SimpleNamespace(
                        status=200, url="https://zenodo.org/records/123")
                with patch.object(zenodo, "build_opener", return_value=opener):
                    result = zenodo.doi_status("10.5281/zenodo.123")
                self.assertEqual(result["status"], expected)
                request = opener.open.call_args.args[0]
                self.assertEqual(request.full_url, "https://doi.org/10.5281/zenodo.123")
                self.assertIsNone(request.get_header("Authorization"))
                self.assertEqual(request.get_header("User-agent"), zenodo.USER_AGENT)
        self.assertEqual(zenodo.doi_status(None)["status"], "not_assigned")
        for invalid in [123, {"doi": "wrong type"}, "10.5281/\ud800"]:
            self.assertEqual(zenodo.doi_status(invalid)["status"], "unavailable")

    def test_doi_redirects_reject_http_and_credentials(self):
        handler = zenodo.PublicDOIRedirects()
        request = Request("https://doi.org/10.5281/zenodo.123", headers={"User-Agent": zenodo.USER_AGENT})
        for url in ["http://zenodo.org/records/123", "https://user:password@zenodo.org/records/123"]:
            with self.assertRaises(HTTPError) as caught:
                handler.redirect_request(request, None, 302, "Found", {}, url)
            caught.exception.close()
        redirected = handler.redirect_request(request, None, 302, "Found", {}, "https://zenodo.org/records/123")
        self.assertIsNone(redirected.get_header("Authorization"))
        self.assertEqual(handler.max_redirections, 3)


if __name__ == "__main__":
    unittest.main()
