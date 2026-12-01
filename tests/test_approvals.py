"""Dispatch-approvals register + the fable/opus guard + the
material-class field (Privacy Audit #2 fix, 2026-11-30)."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gated_dispatch import approvals, cli

ENTRY = {
    "approval_id": "DA-TEST-001",
    "matter": "test matter",
    "classes_covered": ["fable", "opus"],
    "scope": "tests only",
    "standing": True,
    "expiry": None,
    "approval_of_record": "test fixture",
    "filed_by": "gate desk",
    "filed_at": "2026-11-30",
    "holder": "gate desk",
}


def _transport(model, prompt):
    return {"id": "msg_t", "model": model,
            "content": [{"type": "text", "text": "ok"}],
            "usage": {"input_tokens": 10, "output_tokens": 2}}


class ModelClassTests(unittest.TestCase):
    def test_guarded_classes(self):
        self.assertEqual(approvals.model_class("claude-opus-5-5"), "opus")
        self.assertEqual(approvals.model_class("claude-fable-5-2"), "fable")
        self.assertEqual(
            approvals.model_class("anthropic/claude-opus-4.5:batch"),
            "opus")
        self.assertEqual(
            approvals.model_class("anthropic/claude-opus-4.1"), "opus")

    def test_unguarded_models(self):
        self.assertIsNone(approvals.model_class("claude-sonnet-5-5"))
        self.assertIsNone(approvals.model_class("gemini-3.6-flash"))
        self.assertIsNone(approvals.model_class(""))


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._orig = approvals.REGISTER_PATH
        approvals.REGISTER_PATH = os.path.join(
            self._tmp.name, "dispatch-approvals.json")

    def tearDown(self):
        approvals.REGISTER_PATH = self._orig
        self._tmp.cleanup()

    def test_missing_register_covers_nothing(self):
        self.assertIsNone(approvals.covering_entry("opus", "test matter"))

    def test_corrupt_register_covers_nothing(self):
        with open(approvals.REGISTER_PATH, "w") as fh:
            fh.write("{not json")
        self.assertIsNone(approvals.covering_entry("opus", "test matter"))

    def test_cover_requires_class_matter_and_currency(self):
        approvals.add_entry(dict(ENTRY))
        self.assertIsNotNone(approvals.covering_entry("opus", "test matter"))
        self.assertIsNotNone(approvals.covering_entry("fable", "test matter"))
        self.assertIsNone(approvals.covering_entry("opus", "other matter"))
        self.assertIsNone(approvals.covering_entry("opus", None))
        approvals.add_entry(dict(ENTRY, approval_id="DA-TEST-002",
                                 matter="expired matter",
                                 expiry="2020-01-01"))
        self.assertIsNone(approvals.covering_entry("opus", "expired matter"))


class ApprovalGuardTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ledger = os.path.join(self._tmp.name, "t.jsonl")
        self._orig = approvals.REGISTER_PATH
        approvals.REGISTER_PATH = os.path.join(
            self._tmp.name, "dispatch-approvals.json")

    def tearDown(self):
        approvals.REGISTER_PATH = self._orig
        self._tmp.cleanup()

    def _run(self, model, **kw):
        kw.setdefault("provider", "anthropic")
        kw.setdefault("ledger_path", self.ledger)
        kw.setdefault("seat_mode", "named")
        kw.setdefault("auto_approve", True)
        kw.setdefault("transport", _transport)
        return cli.run(prompt="probe", model=model, **kw)

    def test_unregistered_opus_refuses(self):
        out = self._run("claude-opus-5-5")
        self.assertEqual(out["status"],
                         "blocked-approval:unregistered-frontier")
        self.assertEqual(out["material_class"], "unmanifested")

    def test_unregistered_fable_refuses(self):
        out = self._run("claude-fable-5-2")
        self.assertEqual(out["status"],
                         "blocked-approval:unregistered-frontier")

    def test_registered_matter_passes_the_guard(self):
        approvals.add_entry(dict(ENTRY))
        out = self._run("claude-opus-5-5", matter="test matter")
        self.assertEqual(out["status"], "approved")

    def test_wrong_matter_still_refuses(self):
        approvals.add_entry(dict(ENTRY))
        out = self._run("claude-opus-5-5", matter="unregistered matter")
        self.assertEqual(out["status"],
                         "blocked-approval:unregistered-frontier")

    def test_unguarded_model_unaffected(self):
        out = self._run("claude-sonnet-5-5")
        self.assertEqual(out["status"], "approved")


class MaterialClassTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ledger = os.path.join(self._tmp.name, "t.jsonl")
        self._orig = approvals.REGISTER_PATH
        approvals.REGISTER_PATH = os.path.join(
            self._tmp.name, "dispatch-approvals.json")

    def tearDown(self):
        approvals.REGISTER_PATH = self._orig
        self._tmp.cleanup()

    def test_manifest_sensitivity_rides_the_row(self):
        # A parked-lane refusal keeps the run transport-free while
        # still finishing through a ledger row.
        manifest = {"life_domain": "operations",
                    "query_nature": "lookup",
                    "data": {"source_class": "filed",
                             "provenance": "test",
                             "sensitivity": "internal"}}
        out = cli.run(prompt="probe", model="llama3.1:8b",
                      provider="gcp", ledger_path=self.ledger,
                      seat_mode="named", auto_approve=True,
                      input_manifest=manifest)
        self.assertEqual(out["status"], "blocked-lane:parked")
        self.assertEqual(out["material_class"], "internal")
        with open(self.ledger, encoding="utf-8") as fh:
            row = json.loads(fh.readline())
        self.assertEqual(row["material_class"], "internal")

    def test_no_manifest_prints_unmanifested(self):
        out = cli.run(prompt="probe", model="llama3.1:8b",
                      provider="gcp", ledger_path=self.ledger,
                      seat_mode="named", auto_approve=True)
        self.assertEqual(out["material_class"], "unmanifested")


if __name__ == "__main__":
    unittest.main()
