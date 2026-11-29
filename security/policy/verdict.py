"""Intervention-point policy evaluation — the ACS model
(teardown B §4 M1) as policy-as-data + one verdict function.

The model: at NAMED intervention points the host assembles
a JSON snapshot; a stateless, deterministic evaluator runs
it against policy files (data, not code) and returns a
typed verdict — allow / deny / transform / escalate.

FAIL-CLOSED BY SPEC: any error — a malformed policy, an
unknown intervention point, a snapshot the rules cannot
read — yields DENY with the reserved reason code
ERR_POLICY. A transform is never applied on an error path:
the error verdict is a plain deny, carrying no transform.

The engine itself (the upstream Rust core) is NOT taken —
the synthesis held it. This is the model: points, snapshot,
verdict, policy as reviewable data files that change by
review, not by code deploy.
"""
from __future__ import annotations

import json
from pathlib import Path

POINTS = ("input", "pre_tool_call", "post_tool_call", "pre_model_call",
          "output", "agent_startup", "agent_shutdown")
DECISIONS = ("allow", "deny", "transform", "escalate")
ERR_POLICY = "ERR_POLICY"
_OPS = ("eq", "ne", "gt", "gte", "lt", "lte", "in", "not_in", "exists")


class PolicyError(ValueError):
    pass


def _deny(reason: str) -> dict:
    return {"decision": "deny", "reason_code": ERR_POLICY, "detail": reason}


def _match(cond: dict, snapshot: dict) -> bool:
    field, op, value = cond["field"], cond["op"], cond.get("value")
    if op not in _OPS:
        raise PolicyError(f"unknown op {op!r}")
    if op == "exists":
        return field in snapshot
    if field not in snapshot:
        return False
    actual = snapshot[field]
    if op == "eq":
        return actual == value
    if op == "ne":
        return actual != value
    if op == "gt":
        return actual > value
    if op == "gte":
        return actual >= value
    if op == "lt":
        return actual < value
    if op == "lte":
        return actual <= value
    if op == "in":
        return actual in value
    if op == "not_in":
        return actual not in value
    raise PolicyError(f"unreachable op {op!r}")


def load_policy(path: str | Path) -> dict:
    policy = json.loads(Path(path).read_text())
    if policy.get("point") not in POINTS:
        raise PolicyError(f"policy point {policy.get('point')!r} is not a named intervention point")
    for rule in policy.get("rules", []):
        if rule.get("decision") not in DECISIONS:
            raise PolicyError(f"rule decision {rule.get('decision')!r} is not a verdict")
        if not rule.get("reason_code"):
            raise PolicyError("every rule carries a reason_code")
    return policy


def evaluate(policy: dict, snapshot: dict) -> dict:
    """Snapshot in, typed verdict out. First matching rule
    decides; no match is the policy's declared default; any
    error anywhere is a deny with ERR_POLICY."""
    try:
        if policy.get("point") not in POINTS:
            raise PolicyError(f"unknown intervention point {policy.get('point')!r}")
        if not isinstance(snapshot, dict):
            raise PolicyError("snapshot must be a JSON object")
        for rule in policy.get("rules", []):
            if all(_match(cond, snapshot) for cond in rule.get("when", [])):
                verdict = {"decision": rule["decision"],
                           "reason_code": rule["reason_code"],
                           "detail": rule.get("detail", "")}
                if rule["decision"] == "transform":
                    verdict["transform"] = rule.get("transform", {})
                return verdict
        default = policy.get("default", {"decision": "allow", "reason_code": "DEFAULT_ALLOW"})
        return {"decision": default["decision"],
                "reason_code": default["reason_code"],
                "detail": default.get("detail", "")}
    except Exception as e:  # fail-closed: ANY error is a deny
        return _deny(f"{type(e).__name__}: {e}")


def evaluate_files(paths: list[str | Path], snapshot: dict) -> dict:
    """Several policy files at one point: the most restrictive
    verdict wins (deny > escalate > transform > allow)."""
    order = {"allow": 0, "transform": 1, "escalate": 2, "deny": 3}
    verdicts = []
    for p in paths:
        try:
            verdicts.append(evaluate(load_policy(p), snapshot))
        except Exception as e:
            verdicts.append(_deny(f"{p}: {type(e).__name__}: {e}"))
    if not verdicts:
        return _deny("no policies supplied")
    return max(verdicts, key=lambda v: order[v["decision"]])
