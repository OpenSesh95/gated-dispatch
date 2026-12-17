"""05 — Audit trail: three runs, three ledger rows, no raw prompts.

Runs the loop three ways against one ledger:
  1. verify passes, human approves  -> approved
  2. verify fails (missing term)    -> rejected-verification
  3. verify passes, human rejects   -> rejected-gate

Then reads the ledger back: exactly one row per run, and the raw
prompt text appears nowhere — only its SHA-256 and length.

Synthetic and offline: no API key, no network.

Run: python examples/05_audit_trail.py
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gated_dispatch import cli  # noqa: E402

PROMPT = "Summarize the change log in one sentence."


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
    with tempfile.TemporaryDirectory() as tmp:
        ledger = os.path.join(tmp, "ledger.jsonl")
        runs = [
            ("1️⃣ approve", dict(
                required_terms=("change",),
                input_fn=lambda prompt="": "y",
                transport=stub_transport("The change log lists two fixes."))),
            ("2️⃣ verify-fail", dict(
                required_terms=("quarterly",),
                input_fn=lambda prompt="": "y",
                transport=stub_transport("A short summary."))),
            ("3️⃣ gate-reject", dict(
                required_terms=("change",),
                input_fn=lambda prompt="": "n",
                transport=stub_transport("The change log lists two fixes."))),
        ]
        for label, kwargs in runs:
            row = cli.run(PROMPT, "gpt-5-mini", ledger_path=ledger,
                          auto_approve=False, **kwargs)
            print(f"{label}: {row['ticket']} status={row['status']} "
                  f"cost=${row['cost_usd']:.6f}")

        with open(ledger, encoding="utf-8") as fh:
            raw = fh.read()
        rows = [json.loads(line) for line in raw.splitlines() if line]
        print(f"🧾 Ledger rows: {len(rows)} (one per run)")
        for row in rows:
            print(f"   {row['ticket']}  {row['status']:<24} "
                  f"in={row['tokens_in']} out={row['tokens_out']} "
                  f"${row['cost_usd']:.6f} "
                  f"prompt_sha256={row['prompt_sha256'][:12]}…")
        assert [r["status"] for r in rows] == [
            "approved", "rejected-verification", "rejected-gate"], rows
        assert PROMPT not in raw, "raw prompt must never reach the ledger"
        assert all(len(r["prompt_sha256"]) == 64 for r in rows), rows
        print("🎯 Result:   full audit trail, prompts stored as hashes only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
