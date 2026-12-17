# 🧪 Examples

🎯 **TL;DR** — Five synthetic, offline runs of the full loop: **input → dispatch → verify → approval gate → ledger**. No API key, no network, no secrets. A stub transport stands in for the provider and returns a fixed completion plus fixed `usage` token counts — exactly the shape a real API response carries.

## ▶️ Run

```bash
python examples/01_basic_dispatch.py
python examples/02_approval_gate_reject.py
python examples/03_cost_ledger_metering.py
python examples/04_budget_cap_stop.py
python examples/05_audit_trail.py
```

Each script prints every stage, writes its ledger to a temp file, and **asserts** the expected status — exit code 0 means the flow behaved as documented.

## 🗺️ What each one proves

| # | Scenario | Gate answer | Ledger status | Point |
|---|---|---|---|---|
| 01 | Required term present | `y` | `approved` | The happy path, end to end |
| 02 | Required term present | `n` | `rejected-gate` | A human "no" is a recorded, metered outcome |
| 03 | 120 tokens in, 45 out | `y` | `approved` | Cost math: usage fields × list price = $0.000120 |
| 04 | `health` envelope already at its $7.75 cap | — (never reached) | `blocked-envelope:*` | Budget stops dispatch *before* any provider call |
| 05 | Approved + verification-fail + gate-reject | mixed | 3 rows | One row per run; prompts stored as SHA-256 only |

## 🔌 Going live

Swap the stub `transport=` for a real endpoint (see the root README quickstart) and the same `cli.run(...)` call dispatches for real. Everything else — verification, gate, ledger — is identical.
