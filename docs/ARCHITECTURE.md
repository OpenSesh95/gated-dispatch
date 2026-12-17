# Architecture — gated-dispatch

🎯 **TL;DR** — One control loop wraps every model call: route, check the budget, dispatch, verify, stop for human approval, and write exactly one costed ledger row. Every failure mode ends in a record, not in silence.

## 🧭 Design principles

- **Fail closed.** An unanswered approval gate, an unpriced model, an unreadable approval register, or a failed masking step all stop the run. Nothing passes by default.
- **Verification before review.** Deterministic checks run before a human sees output, so human attention is spent only on output that already passed the mechanical bar.
- **Meter from the source.** Token counts come from the provider response's usage fields, never estimated. Where a provider returns its own exact cost, that figure is booked.
- **Hashes, not prompts.** The ledger records a prompt's SHA-256 and length. It can be published as an operating receipt without leaking content.
- **Standard library only.** No third-party dependencies; the whole loop is auditable in one sitting.

## 🔁 The loop

```text
prompt + model / routing class
        │
        ▼
┌──────────────┐   outside class    ┌─────────────────┐
│   routing    ├───────────────────►│  ledger row:    │
│              │                    │  blocked-router │
└──────┬───────┘                    └─────────────────┘
       ▼
┌──────────────┐   envelope full /  ┌─────────────────┐
│   budget     │   unpriced model   │  ledger row:    │
│  preflight   ├───────────────────►│  blocked-*      │
└──────┬───────┘                    └─────────────────┘
       ▼
┌──────────────┐   provider error   ┌─────────────────┐
│   dispatch   ├───────────────────►│  ledger row:    │
│  (throttled, │                    │  error          │
│   retried)   │                    └─────────────────┘
└──────┬───────┘
       ▼
┌──────────────┐   checks fail      ┌─────────────────┐
│   verify     ├───────────────────►│  ledger row:    │
│              │                    │  rejected-      │
└──────┬───────┘                    │  verification   │
       ▼                            └─────────────────┘
┌──────────────┐   human says no /  ┌─────────────────┐
│  approval    │   no answer        │  ledger row:    │
│    gate      ├───────────────────►│  rejected-gate  │
└──────┬───────┘                    └─────────────────┘
       ▼ human says yes (or recorded opt-in)
┌─────────────────┐
│  ledger row:    │
│  approved       │
└─────────────────┘
```

## 🧩 Components

| Piece | File | Job |
|---|---|---|
| Pipeline wiring + CLI | `gated_dispatch/cli.py` | Runs the loop end to end; one ledger row on every path |
| Routing | `gated_dispatch/routing.py` | Class table: which provider/model pairs each kind of work may use, cheapest capable first; requests outside their class stop by name |
| Budget envelopes | `gated_dispatch/envelopes.py` | Month-to-date spend per envelope and lane; hold at 90% of a ceiling, hard stop at 100%, checked before dispatch |
| Pricing | `gated_dispatch/pricing.py` | Published list rates per model; a model with no price stops the run unmetered |
| Throttle | `gated_dispatch/throttle.py` | Per-model concurrency, minimum intervals, error budgets, cooldowns, retries with backoff |
| Provider transports | `gated_dispatch/lanes.py`, `provider.py` | OpenAI-compatible HTTP plus provider-specific adapters; injectable stub for offline tests |
| Verification | `gated_dispatch/verify.py` | Non-empty, size bounds, required terms (anchored for verdict-shaped output), optional JSON validity |
| Approval gate | `gated_dispatch/gate.py` | Explicit human yes, or a recorded explicit opt-in; anything else is a rejection |
| Approval register | `gated_dispatch/approvals.py`, `dispatch-approvals.json` | High-cost model classes require a pre-registered, unexpired approval for the purpose at hand; a missing register covers nothing |
| Masking | `gated_dispatch/masking.py` | Optional personal-data masking before dispatch and re-identification after; counts recorded, never values; fail-closed |
| Ledger | `gated_dispatch/ledger.py` | Append-only JSONL; ticket id, model requested vs served, usage tokens, cost and its source, budget snapshot, status, checks |
| Dispatch log | `gated_dispatch/dispatch_log.py` | One record per attempt: latency, tokens, per-attempt cost, outcome |

## 🧾 The ledger row

Each run appends one JSON object. The fields that matter most:

- `ticket` — sequential id (`GD-YYYYMMDD-NNNN`).
- `model` / `model_served` / `model_match` — what was asked for, what actually served, and whether they differ. Drift is flagged, never silently accepted.
- `tokens_in` / `tokens_out` / `tokens_source` — from the provider's usage fields.
- `cost_usd` / `cost_source` — the booked cost and whether it came from list prices, the provider's own figure, prepaid credit, a free tier, or a local model at $0.
- `envelope` / `lane` with month-to-date snapshots — which budget the run drew from.
- `status` — `approved`, `rejected-verification`, `rejected-gate`, `blocked-*`, or `error`.
- `prompt_sha256` / `prompt_chars` — the prompt's fingerprint, never its text.

## 🗄️ Runtime data

The registries under `docs/` (prompt registry, model quarantine registry, judge calibrations, success rates) are data the dispatcher reads at run time — hashes and measurements, never prompt text. They live in the repo because this repo is the dispatcher's working copy.

## 📐 Decision records

The reasoning behind the load-bearing choices is recorded as short decision records in this folder (`adr-001` … `adr-006`): standard-library-only, verification before review, ledger hashes instead of prompts, the fail-closed gate, unmetered-means-stopped, and tickets built from usage fields. Diagrams: [diagrams.md](diagrams.md).
