"""Proofs for the intervention-point policy model (item 15)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "security" / "policy"))
from verdict import evaluate, evaluate_files, load_policy, ERR_POLICY

POL = Path(__file__).resolve().parent.parent / "security" / "policy" / "policies"


def test_budgets_policy_enforces_the_drip_caps():
    budgets = load_policy(POL / "budgets.json")
    base = {"lane": "jarvis-drip", "month_spend_usd": 4.99, "hour_count": 3, "wake_task_count": 1}
    assert evaluate(budgets, base)["decision"] == "allow"
    assert evaluate(budgets, {**base, "month_spend_usd": 5.0})["reason_code"] == "BUDGET_MONTH_CAP"
    assert evaluate(budgets, {**base, "hour_count": 4})["reason_code"] == "BUDGET_HOUR_CAP"
    assert evaluate(budgets, {**base, "wake_task_count": 2})["reason_code"] == "BUDGET_WAKE_CAP"
    # another lane is not the drip's budget
    assert evaluate(budgets, {**base, "lane": "other", "month_spend_usd": 99})["decision"] == "allow"


def test_any_error_is_a_deny_with_the_reserved_code():
    bad_point = {"point": "sideways", "rules": []}
    v = evaluate(bad_point, {})
    assert v["decision"] == "deny" and v["reason_code"] == ERR_POLICY
    bad_rule = {"point": "input", "rules": [
        {"when": [{"field": "x", "op": "explode", "value": 1}],
         "decision": "allow", "reason_code": "X"}]}
    v = evaluate(bad_rule, {"x": 1})
    assert v["decision"] == "deny" and v["reason_code"] == ERR_POLICY
    # a malformed policy FILE denies through evaluate_files too
    import tempfile, os
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        fh.write("{not json")
        name = fh.name
    v = evaluate_files([name], {})
    assert v["decision"] == "deny" and v["reason_code"] == ERR_POLICY
    os.unlink(name)


def test_transform_never_applies_on_an_error_path():
    policy = {"point": "output", "rules": [
        {"when": [{"field": "x", "op": "explode", "value": 1}],
         "decision": "transform", "reason_code": "T", "transform": {"redact": True}}]}
    v = evaluate(policy, {"x": 1})
    assert v["decision"] == "deny" and "transform" not in v


def test_most_restrictive_verdict_wins_across_files():
    snap = {"lane": "jarvis-drip", "month_spend_usd": 1.0, "hour_count": 0,
            "wake_task_count": 1, "host_class": "mystery", "cost_usd": 50, "irreversible": False}
    v = evaluate_files([POL / "budgets.json", POL / "egress.json", POL / "approval.json"], snap)
    assert v["decision"] == "deny" and v["reason_code"] == "EGRESS_UNCLASSIFIED"
    snap["host_class"] = "tailnet"
    v = evaluate_files([POL / "budgets.json", POL / "egress.json", POL / "approval.json"], snap)
    assert v["decision"] == "escalate" and v["reason_code"] == "APPROVAL_SPEND"
