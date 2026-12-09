# gated-dispatch

🎯 **TL;DR** — Every LLM call runs one loop: **dispatch → verify → human approval gate → cost ledger**. Failures are ledgered too. Nothing passes by default, and nothing dispatches unmetered.

Extracted from a private working system as a clean, runnable slice. Python standard library only — no dependencies.

## 🔁 The flow

```mermaid
flowchart LR
    A["📥 Prompt"] --> B{"💰 Priced +<br/>within budget?"}
    B -- "no" --> L["🧾 Ledger row<br/>(blocked-*)"]
    B -- "yes" --> C["🚀 Dispatch<br/>(provider call)"]
    C -- "error" --> L2["🧾 Ledger row<br/>(error:*)"]
    C --> D{"✅ Verify<br/>deterministic checks"}
    D -- "fail" --> L3["🧾 Ledger row<br/>(rejected-verification)"]
    D -- "pass" --> E{"🧑 Approval gate<br/>explicit human yes"}
    E -- "no / no input" --> L4["🧾 Ledger row<br/>(rejected-gate)"]
    E -- "yes" --> F["🧾 Ledger row<br/>(approved)"]
```

**The one rule that explains the rest:** exactly **one ledger row per run**, whatever happens.

## 🧪 Examples — start here

Synthetic, offline, no API key. Each prints **input → gate → dispatch → ledger** and asserts its outcome.

| # | Example | Shows | Expected status |
|---|---|---|---|
| 01 | [`examples/01_basic_dispatch.py`](examples/01_basic_dispatch.py) | Happy path end to end | `approved` |
| 02 | [`examples/02_approval_gate_reject.py`](examples/02_approval_gate_reject.py) | Human says no; cost still ledgered | `rejected-gate` |
| 03 | [`examples/03_cost_ledger_metering.py`](examples/03_cost_ledger_metering.py) | Token counts → dollars, step by step | `approved` |
| 04 | [`examples/04_budget_cap_stop.py`](examples/04_budget_cap_stop.py) | Budget exhausted → no dispatch at all | `blocked-envelope:*` |
| 05 | [`examples/05_audit_trail.py`](examples/05_audit_trail.py) | 3 runs, 3 rows, no raw prompts stored | mixed |

```bash
python examples/01_basic_dispatch.py
python examples/03_cost_ledger_metering.py
```

Index + reading guide: [`examples/README.md`](examples/README.md).

## 🚀 Quickstart

```bash
# offline: test suite (stub transport, no API key needed)
python -m unittest discover -s tests -v

# live: any OpenAI-compatible endpoint
export GATED_DISPATCH_BASE_URL="https://api.openai.com/v1"
export GATED_DISPATCH_API_KEY="..."   # environment only; never stored
gated-dispatch "Summarize this week's change log in two sentences." \
  --model gpt-5-mini --require-term "change" --ledger ledger.jsonl
```

No console entry point? `python -m gated_dispatch.cli "…"` after `pip install -e .`, or call `gated_dispatch.cli.run(...)` with an injected transport (that's what the examples do).

## 🛡️ Why it's built this way

- ✅ **Verification before review** — deterministic checks (non-empty, size bounds, required terms, optional JSON validity) run before a human sees anything. A failed check never reaches the gate.
- 🧑 **A gate that stays closed** — non-interactive runs must opt in explicitly (`auto_approve=True`); silence records a rejection, not a pass.
- 🧾 **A ledger that keeps the failures** — approved, verification-rejected, gate-rejected, blocked, or provider error: one row each, with token counts and cost.
- 🔒 **Privacy by construction** — rows store the prompt's SHA-256 and length, never the raw prompt. The ledger is safe to share as an operating receipt.

## 💰 Metering, in one table

Token counts come from the provider API's own `usage` fields — **never estimated**. Cost = tokens × published list price (`gated_dispatch/pricing.py`).

| Question | Answer |
|---|---|
| Where do token counts come from? | The API response's `usage` fields (`tokens_source: "api_usage"`) |
| How is cost computed? | `tokens_in × input_rate + tokens_out × output_rate` (rates per 1M tokens) |
| Worked example | 120 in × $0.25/1M + 45 out × $2.00/1M = **$0.000120** (`gpt-5-mini`) — see example 03 |
| Model has no published price? | **Run stops before dispatch** (`blocked-unmetered`). Unmetered ≠ free |
| Budget envelopes (monthly) | frontier $121.33 · sweeps $10.92 · open-weight $15.00 · health $7.75 · ci-local $0 (metered, uncapped) |
| Lane sub-ceilings | Claude $75 · Gemini $35 · Grok $30 · Open $15 · aggregate backstop $155 |
| At 90% of a ceiling | ⏸️ Hold — proceeds only on the owner's acknowledged word |
| At 100% of a ceiling | ⛔ Hard stop for that envelope/lane; the refusal is still ledgered |
| Human gate time | Metered on the same ticket (shown → decision, clamped) at an interim $2.00/owner-minute |

Full standard: `docs/std-0.md` · live proof: `docs/std-0-proof.md`, reproducible via `python examples/std0_live_proof.py <ledger-path>`.

## 🧾 Ledger format

One JSON object per line:

```json
{"ticket": "GD-20261110-0001", "ts": "2026-11-10T20:14:03+00:00", "model": "gpt-5-mini", "prompt_sha256": "…", "prompt_chars": 41, "tokens_in": 120, "tokens_out": 45, "cost_usd": 0.00012, "status": "approved", "checks": {"non_empty": true, "within_max_chars": true, "contains:change": true}}
```

## 🗂️ Layout

| Path | What |
|---|---|
| `gated_dispatch/provider.py` | One chat completion over an OpenAI-compatible API; injectable transport |
| `gated_dispatch/verify.py` | Deterministic check set |
| `gated_dispatch/gate.py` | Human approval gate |
| `gated_dispatch/ledger.py` | JSONL ledger, ticket ids, cost metering |
| `gated_dispatch/cli.py` | Pipeline wiring + CLI entry point |
| `examples/` | Synthetic end-to-end examples (above) |
| `tests/test_slice.py` | Full loop offline: approval, both rejections, provider error |

## 📌 Status

v0.2.0 — STD-0 metering live on three lanes (Anthropic, Gemini, xAI); offline tests green. ADRs and diagrams live under `docs/`; operating receipts are published from real runs, not staged for the README.

## 🗄️ Runtime data

The registries under `docs/` (`quarantine-registry.jsonl`, `prompt-registry.jsonl` — hashes only, never prompt text — `judge-calibrations.jsonl`, `success-rates.json`, `promotion-registry.jsonl`) are the gate's runtime data, read by the dispatcher on every run. This repo is the gate's working copy, so its operational registries live here by design; they are data the code consumes, not a separate records archive. (Footprint audit, 2026-11-23.)
