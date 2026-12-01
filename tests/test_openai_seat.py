"""OpenAI flagship voice (table v0.8, his commission 2026-11-19 via
Governance docket §128): admission as a flagship voice on the panel
and commission classes, the default flagship unchanged, and the
fail-closed masking guard on the seat."""
import os
import tempfile
import unittest

from gated_dispatch import cli, routing

GPT = ("openrouter", "openai/gpt-5.5")


def _or_raw(text="voice text"):
    return {"id": "chatcmpl-test", "model": "openai/gpt-5.5",
            "choices": [{"message": {"role": "assistant",
                                     "content": text}}],
            "usage": {"prompt_tokens": 40, "completion_tokens": 12,
                      "total_tokens": 52}}


def _transport(model, prompt):
    return _or_raw()


def _manifest(sensitivity):
    return {"life_domain": "UNCLASSIFIED",
            "life_domain_candidate": "operations",
            "query_nature": "judgment",
            "data": {"source_class": "filed",
                     "provenance": "test fixture",
                     "sensitivity": sensitivity}}


class FlagshipVoiceAdmissionTest(unittest.TestCase):
    def test_panel_verdict_admits_gpt_voice(self):
        d = routing.resolve("qr-panel-verdict", *GPT)
        self.assertTrue(d.allowed)
        self.assertEqual(d.stamp["position"], "flagship-voice")

    def test_commission_ruling_admits_gpt_voice(self):
        d = routing.resolve("qr-commission-ruling", *GPT)
        self.assertTrue(d.allowed)
        self.assertEqual(d.stamp["position"], "flagship-voice")

    def test_default_flagship_unchanged(self):
        stamp = routing.job_stamp("qr-commission-ruling")
        self.assertIn("claude-opus-5-5", stamp["selected"])
        stamp = routing.job_stamp("qr-panel-verdict")
        self.assertIn("gemini-3.6-flash", stamp["selected"])

    def test_gpt_voice_not_admitted_on_unrelated_class(self):
        d = routing.resolve("qr-draft-check", *GPT)
        self.assertFalse(d.allowed)

    def test_binding_row_present(self):
        rows = [b for b in routing.bindings_for("probabilistic")
                if b.model == "openai/gpt-5.5"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].tier, "dispatchable")

    def test_codex_seats_in_coding_burst_chain(self):
        # v0.9 full integration: the codex line seats in the coding
        # class's chain, ahead of the sonnet seat it rebalances.
        d = routing.resolve("qr-coding-burst", "openrouter",
                            "openai/gpt-5.3-codex")
        self.assertTrue(d.allowed)
        self.assertEqual(d.stamp["position"], "chain-2")
        spec = routing.CLASSES["qr-coding-burst"]
        models = [m for _, m in spec.chain]
        self.assertLess(models.index("openai/gpt-5.3-codex"),
                        models.index("claude-sonnet-5-5"))

    def test_openai_lines_bound(self):
        stat = {b.model for b in routing.bindings_for("statistical")}
        self.assertIn("openai/gpt-5.4-nano", stat)
        self.assertIn("openai/gpt-5.4-mini", stat)
        reas = {b.model for b in routing.bindings_for("reasoning")}
        self.assertIn("openai/o3", reas)

    def test_flagship_pool_extension(self):
        # v0.10 (§128a): the voice is a standing pool member wherever
        # a flagship voice sits — and stays OUT of the classes his
        # constraints exclude.
        for cls in ("qr-live-wire", "qr-research", "qr-content-voice",
                    "qr-coding-burst"):
            d = routing.resolve(cls, *GPT)
            self.assertTrue(d.allowed, cls)
            self.assertEqual(d.stamp["position"], "flagship-voice", cls)
        for cls in ("qr-canon-drafting", "qr-spiritual-study",
                    "qr-draft-check"):
            d = routing.resolve(cls, *GPT)
            self.assertFalse(d.allowed, cls)


class MaskingGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = os.path.join(self.tmp.name, "t.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, **kw):
        base = dict(prompt="brief text", model="openai/gpt-5.5",
                    provider="openrouter", ledger_path=self.ledger,
                    seat_mode="named", auto_approve=True,
                    transport=_transport)
        base.update(kw)
        return cli.run(**base)

    def test_judgment_loop_unattested_refuses(self):
        t = self._run(loop_class="panel")
        self.assertEqual(t["status"], "blocked-masking:openai-seat")

    def test_judgment_loop_attested_fires(self):
        t = self._run(loop_class="panel", masking_attested=True)
        self.assertEqual(t["status"], "approved")

    def test_judgment_routing_class_unattested_refuses(self):
        t = self._run(loop_class="lower-order",
                      routing_class="qr-panel-verdict",
                      input_manifest=_manifest("internal"))
        self.assertEqual(t["status"], "blocked-masking:openai-seat")

    def test_sensitive_manifest_unattested_refuses_any_context(self):
        t = self._run(loop_class="lower-order",
                      input_manifest=_manifest("sensitive"))
        self.assertEqual(t["status"], "blocked-masking:openai-seat")

    def test_measurement_shape_unaffected(self):
        # The bake-off shape: named, lower-order, no manifest — fires.
        t = self._run(loop_class="lower-order")
        self.assertEqual(t["status"], "approved")

    def test_routed_dispatch_unattested_refuses(self):
        # v0.10 (a2): any routed dispatch to an OpenAI seat attests.
        t = self._run(loop_class="lower-order",
                      routing_class="qr-research",
                      input_manifest=_manifest("internal"))
        self.assertEqual(t["status"], "blocked-masking:openai-seat")

    def test_routed_dispatch_attested_fires(self):
        t = self._run(loop_class="lower-order",
                      routing_class="qr-research",
                      input_manifest=_manifest("internal"),
                      masking_attested=True)
        self.assertEqual(t["status"], "approved")

    def test_other_seats_unaffected(self):
        # The masking guard leaves non-OpenAI seats alone; the run
        # carries a registered matter so the dispatch-approvals
        # guard (2026-11-30) passes it on the same terms.
        from gated_dispatch import approvals
        _orig = approvals.REGISTER_PATH
        approvals.REGISTER_PATH = os.path.join(
            os.path.dirname(self.ledger), "dispatch-approvals.json")
        approvals.add_entry({
            "approval_id": "DA-TEST-SEAT", "matter": "test-other-seats",
            "classes_covered": ["opus"], "scope": "tests only",
            "standing": True, "expiry": None,
            "approval_of_record": "test fixture",
            "filed_by": "gate desk", "filed_at": "2026-11-30",
            "holder": "gate desk"})
        try:
            t = self._other_seats_run()
        finally:
            approvals.REGISTER_PATH = _orig
        self.assertEqual(t["status"], "approved")

    def _other_seats_run(self):
        return cli.run(prompt="brief", model="claude-opus-5-5",
                    provider="anthropic", ledger_path=self.ledger,
                    loop_class="panel", seat_mode="named",
                    matter="test-other-seats",
                    auto_approve=True,
                    transport=lambda m, p: {
                        "id": "msg_t", "model": "claude-opus-5-5",
                        "content": [{"type": "text", "text": "ok"}],
                        "usage": {"input_tokens": 30,
                                  "output_tokens": 5}})


if __name__ == "__main__":
    unittest.main()
