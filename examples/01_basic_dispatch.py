"""01 — Basic dispatch: the happy path, end to end.

Flow: input -> dispatch (stub provider) -> verify -> approval gate
(human answers "y") -> ledger row with status "approved".

Synthetic and offline: no API key, no network. The stub transport
returns the same shape a real OpenAI-compatible response carries,
including the `usage` token counts metering is computed from.

Run: python examples/01_basic_dispatch.py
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
    prompt = "Summarize the change log in one sentence."
    with tempfile.TemporaryDirectory() as tmp:
        ledger = os.path.join(tmp, "ledger.jsonl")
        print(f"📥 Input:    {prompt!r}")
        print("🚀 Dispatch: stub provider returns a fixed completion")
        print("✅ Verify:   required term 'change' must be present")
        print("🧑 Gate:     simulated human answers 'y'")
        row = cli.run(
            prompt,
            "gpt-5-mini",
            ledger_path=ledger,
            required_terms=("change",),
            auto_approve=False,
            input_fn=lambda prompt="": "y",
            transport=stub_transport("The change log lists two fixes."),
        )
        print(f"🧾 Ledger:   {json.dumps(row, sort_keys=True)}")
        assert row["status"] == "approved", row
        assert row["tokens_in"] == 120 and row["tokens_out"] == 45, row
        assert row["cost_usd"] > 0, row
        print(f"🎯 Result:   {row['ticket']} approved, "
              f"cost ${row['cost_usd']:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
