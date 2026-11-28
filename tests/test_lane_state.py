"""Lane-state register + the parked guard (2026-11-28 audit fix)."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gated_dispatch import cli, lane_state


class LaneStateRegisterTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._orig = lane_state.REGISTER_PATH
        lane_state.REGISTER_PATH = os.path.join(
            self._tmp.name, "lane-state.json")

    def tearDown(self):
        lane_state.REGISTER_PATH = self._orig
        self._tmp.cleanup()

    def test_default_gcp_parked(self):
        parked, row = lane_state.lane_parked("gcp")
        self.assertTrue(parked)
        self.assertEqual(row["since"], "2026-11-21")

    def test_other_lanes_live_by_default(self):
        parked, _ = lane_state.lane_parked("anthropic")
        self.assertFalse(parked)

    def test_wake_clears_and_repark_restores(self):
        lane_state.set_state("gcp", "live", "finops-wake", "proof")
        parked, _ = lane_state.lane_parked("gcp")
        self.assertFalse(parked)
        lane_state.set_state("gcp", "parked", "finops", "terminated")
        parked, row = lane_state.lane_parked("gcp")
        self.assertTrue(parked)
        self.assertEqual(row["set_by"], "finops")

    def test_corrupt_register_falls_back_to_defaults(self):
        with open(lane_state.REGISTER_PATH, "w") as fh:
            fh.write("{not json")
        parked, _ = lane_state.lane_parked("gcp")
        self.assertTrue(parked)


class ParkedGuardTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ledger = os.path.join(self._tmp.name, "t.jsonl")
        self._orig = lane_state.REGISTER_PATH
        lane_state.REGISTER_PATH = os.path.join(
            self._tmp.name, "lane-state.json")

    def tearDown(self):
        lane_state.REGISTER_PATH = self._orig
        self._tmp.cleanup()

    def test_gcp_dispatch_refuses_parked(self):
        out = cli.run(
            prompt="probe", model="llama3.1:8b", provider="gcp",
            ledger_path=self.ledger, seat_mode="named",
            auto_approve=True)
        self.assertEqual(out["status"], "blocked-lane:parked")

    def test_cleared_lane_passes_the_guard(self):
        # After the wake clears the state, the same dispatch must get
        # PAST the parked guard (it will fail later, at transport —
        # what matters is the guard's verdict changes).
        lane_state.set_state("gcp", "live", "finops-wake", "proof")
        out = cli.run(
            prompt="probe", model="llama3.1:8b", provider="gcp",
            ledger_path=self.ledger, seat_mode="named",
            auto_approve=True, max_tokens=16)
        self.assertNotEqual(out["status"], "blocked-lane:parked")


if __name__ == "__main__":
    unittest.main()
