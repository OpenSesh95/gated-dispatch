"""03 — Cost ledger metering: tokens -> dollars, step by step.

Metering rule: token counts come from the provider API's own
`usage` fields (never estimated), priced at the published list
rates in gated_dispatch/pricing.py.

Worked example (gpt-5-mini: $0.25 / $2.00 per 1M tokens in/out):
    120 in  x $0.25 / 1,000,000 = $0.000030
     45 out x $2.00 / 1,000,000 = $0.000090
    total                        = $0.000120

Synthetic and offline: no API key, no network.

Run: python examples/03_cost_ledger_metering.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gated_dispatch import cli  # noqa: E402

TOKENS_IN, TOKENS_OUT = 120, 45
RATE_IN_PER_1M, RATE_OUT_PER_1M = 0.25, 2.00  # gpt-5-mini list price


def stub_transport(model, prompt):
    return {
        "model": model,
        "choices": [{"message": {"content": "The change log lists two fixes."}}],
        "usage": {"prompt_tokens": TOKENS_IN,
                  "completion_tokens": TOKENS_OUT},
    }


def main() -> int:
    expected = (TOKENS_IN * RATE_IN_PER_1M
                + TOKENS_OUT * RATE_OUT_PER_1M) / 1_000_000
    with tempfile.TemporaryDirectory() as tmp:
        ledger = os.path.join(tmp, "ledger.jsonl")
        print("📥 Input:    'Summarize the change log.'")
        print(f"🚀 Dispatch: stub usage = {TOKENS_IN} in / {TOKENS_OUT} out")
        print("✅ Verify:   required term 'change' present")
        print("🧑 Gate:     explicit opt-in (auto_approve=True)")
        row = cli.run(
            "Summarize the change log.",
            "gpt-5-mini",
            ledger_path=ledger,
            required_terms=("change",),
            auto_approve=True,
            transport=stub_transport,
        )
        print("🧾 Ledger metering:")
        print(f"   tokens_in   = {row['tokens_in']} "
              f"(source: {row.get('tokens_source', 'api_usage')})")
        print(f"   tokens_out  = {row['tokens_out']}")
        print(f"   cost_usd    = {TOKENS_IN} x ${RATE_IN_PER_1M}/1M"
              f" + {TOKENS_OUT} x ${RATE_OUT_PER_1M}/1M"
              f" = ${expected:.6f}")
        print(f"   ledger row  = ${row['cost_usd']:.6f} "
              f"status={row['status']} ticket={row['ticket']}")
        assert row["status"] == "approved", row
        assert row["tokens_in"] == TOKENS_IN, row
        assert row["tokens_out"] == TOKENS_OUT, row
        assert abs(row["cost_usd"] - expected) < 1e-9, row
        print("🎯 Result:   ledger cost matches usage x list price")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
