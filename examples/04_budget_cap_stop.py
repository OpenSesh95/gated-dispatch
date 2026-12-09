"""04 — Budget cap stop: exhausted envelope, zero dispatch.

The ledger is seeded with a synthetic current-month row that puts
the `health` envelope at its $7.75 cap. The next dispatch against
that envelope is refused in preflight — before any provider call —
and the refusal itself is ledgered as `blocked-envelope:*`.

Synthetic and offline: no API key, no network. The stub transport
raises if it is ever called, proving dispatch never happens.

Run: python examples/04_budget_cap_stop.py
"""

import json
import os
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gated_dispatch import cli  # noqa: E402

HEALTH_CAP_USD = 7.75  # gated_dispatch/envelopes.py ENVELOPES_USD


def exploding_transport(model, prompt):
    raise AssertionError("dispatch must not happen past the budget cap")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        ledger = os.path.join(tmp, "ledger.jsonl")
        seed = {
            "ticket": "GD-SEED-0001",
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "envelope": "health",
            "lane": "openai",
            "cost_usd": HEALTH_CAP_USD,
            "status": "approved",
        }
        with open(ledger, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(seed, sort_keys=True) + "\n")

        print(f"📥 Input:    dispatch against envelope 'health' "
              f"(seeded at its ${HEALTH_CAP_USD:.2f} cap)")
        print("💰 Preflight: envelope exhausted -> hard stop")
        print("🚀 Dispatch: never happens (transport would raise)")
        print("🧑 Gate:     never reached")
        row = cli.run(
            "Summarize the change log.",
            "gpt-5-mini",
            ledger_path=ledger,
            envelope="health",
            required_terms=("change",),
            auto_approve=True,
            transport=exploding_transport,
        )
        print(f"🧾 Ledger:   {json.dumps(row, sort_keys=True)}")
        assert row["status"].startswith("blocked-envelope"), row
        assert row["tokens_in"] == 0 and row["tokens_out"] == 0, row
        assert row["cost_usd"] == 0.0, row
        print(f"🎯 Result:   {row['ticket']} {row['status']} — "
              "refused before dispatch, refusal ledgered")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
