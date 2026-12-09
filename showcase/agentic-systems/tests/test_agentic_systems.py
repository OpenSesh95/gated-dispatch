import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agentic_systems import Task, plan

class TestPlan(unittest.TestCase):
    def test_topological_order_is_deterministic(self):
        r = plan([Task("c", ("b",)), Task("b", ("a",)), Task("a")], 100)
        self.assertEqual(r["order"], ["a", "b", "c"])
        self.assertEqual(r["executable"], ["a", "b", "c"])

    def test_unapproved_irreversible_blocks_dependents(self):
        r = plan([Task("send", irreversible=True), Task("report", ("send",))], 100)
        self.assertEqual(r["blocked"], ["send", "report"])
        self.assertEqual(r["executable"], [])

    def test_approved_irreversible_runs(self):
        r = plan([Task("send", irreversible=True, approved=True)], 100)
        self.assertEqual(r["executable"], ["send"])

    def test_budget_defers_and_poisons_dependents(self):
        r = plan([Task("a", cost_tokens=60), Task("b", cost_tokens=60),
                  Task("c", ("b",), cost_tokens=1)], 100)
        self.assertEqual(r["executable"], ["a"])
        self.assertEqual(r["deferred"], ["b", "c"])
        self.assertEqual(r["tokens_planned"], 60)

    def test_cycle_duplicate_unknown_rejected(self):
        with self.assertRaises(ValueError):
            plan([Task("a", ("b",)), Task("b", ("a",))], 10)
        with self.assertRaises(ValueError):
            plan([Task("a"), Task("a")], 10)
        with self.assertRaises(ValueError):
            plan([Task("a", ("ghost",))], 10)

if __name__ == "__main__":
    unittest.main()
