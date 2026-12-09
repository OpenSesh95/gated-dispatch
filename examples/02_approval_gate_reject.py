"""02 — Approval gate reject: a human "no" is a recorded outcome.

Flow: input -> dispatch (stub provider) -> verify (passes) ->
approval gate (human answers "n") -> ledger row "rejected-gate".
The call still happened, so its tokens and cost are still metered.

Synthetic and offline: no API key, no network.

Run: python examples/02_approval_gate_reject.py
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gated_dispatch import cli  # noqa: E402


def stub_transport(text, tokens_in=120, tokens_out=45):
    def _transport(model, prompt):
        return {
            "model": model,
            "choices": [{"message": {"content": text}}],
            "usage": {"prompt_tokens": tokens_in,
                      "completion_tokens": tokens_out},
        }

    return _transport


def main() -> int:
    prompt = "Draft a one-line summary of the change log."
    with tempfile.TemporaryDirectory() as tmp:
        ledger = os.path.join(tmp, "ledger.jsonl")
        print(f"📥 Input:    {prompt!r}")
        print("🚀 Dispatch: stub provider returns a fixed completion")
        print("✅ Verify:   required term 'change' must be present")
        print("🧑 Gate:     simulated human answers 'n'")
        row = cli.run(
            prompt,
            "gpt-5-mini",
            ledger_path=ledger,
            required_terms=("change",),
            auto_approve=False,
            input_fn=lambda prompt="": "n",
            transport=stub_transport("The change log lists two fixes."),
        )
        print(f"🧾 Ledger:   {json.dumps(row, sort_keys=True)}")
        assert row["status"] == "rejected-gate", row
        # Rejected at the gate != free: the dispatch was metered.
        assert row["cost_usd"] > 0, row
        print(f"🎯 Result:   {row['ticket']} rejected-gate, "
              f"still metered at ${row['cost_usd']:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
