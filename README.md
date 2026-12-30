# gated-dispatch

**A safety-and-receipts layer for calling AI models: every call is checked, a human approves it, and the cost is written down — including when the answer is no.**

🎯 **TL;DR** — Most tools demo the happy path: send a prompt, get an answer. Real operation is messier — outputs fail checks, reviewers reject them, providers error, budgets run out. gated-dispatch is the control loop around the model call that handles all of that in the open: **route → dispatch → verify → approval gate → ledger**, with exactly one costed record per run, whatever happened. Python standard library only, no dependencies.

## 🧭 What it does, and why

Think of it as a mailroom with a strict clerk.

📥 A request arrives naming a model (or a routing class that picks one).

🚦 Before anything is sent, the clerk checks the budget envelope for that class of work and confirms the model has a known price. No price, no dispatch — an unmetered call never fires.

📤 The prompt goes to the provider. Token counts come back in the provider's own response, and those — never estimates — are what get priced.

✅ The reply is checked by plain deterministic rules (non-empty, size bounds, required terms, optional JSON validity) before a human ever sees it. A failed check is rejected automatically.

🧑 A human then approves or rejects the verified output. The gate fails closed: no answer, no terminal, no explicit opt-in means rejected, never silently approved.

🧾 Every outcome — approved, rejected at verification, rejected at the gate, blocked by budget, provider error — writes exactly one row to a JSONL cost ledger. The row stores the prompt's SHA-256 hash and length, never the prompt itself, so the ledger can be shared as an operating receipt.

## 🏗️ Architecture

A request enters `cli.run()`, passes routing and the fail-closed admission guards, is priced and budget-checked before any provider call, then goes through deterministic verification and the human gate. Every path, refused or approved, ends in exactly one ledger row.

```mermaid
flowchart LR
    IN["prompt + model or routing class<br/>gated-dispatch CLI / cli.run()"] --> R["routing.resolve()<br/>class → model"]
    R --> G{"admission guards<br/>inputs · lane_state · masking<br/>approvals · promotion · throttle"}
    G -->|refused| L
    G --> E{"envelopes.preflight()<br/>pricing.price_info()"}
    E -->|"blocked / unmetered / hold-90"| L
    E --> D["lanes.dispatch()<br/>retries + backoff"]
    D <-->|"prompt / usage tokens"| P["model provider API<br/>provider.http_transport()"]
    D -->|one record per attempt| DL[("ledger.dispatch.jsonl<br/>dispatch_log")]
    D -->|provider error| L
    D --> V["verify.verify()<br/>deterministic checks"]
    V -->|rejected-verification| L
    V --> A{"gate.approve()<br/>human yes / no"}
    A -->|"approved / rejected-gate"| L[("ledger.jsonl<br/>ledger.append_row()")]
    D -.->|optional| B["buswire.emit_outcome()<br/>coordination-bus, if installed"]
```

- Entry point and orchestration: `gated_dispatch/cli.py` (`run`, `main`)
- Routing and guards: `gated_dispatch/routing.py`, `inputs.py`, `lane_state.py`, `masking.py`, `approvals.py`, `promotion.py`, `throttle.py`
- Budget and price: `gated_dispatch/envelopes.py`, `gated_dispatch/pricing.py`
- Provider call: `gated_dispatch/lanes.py`, `gated_dispatch/provider.py`
- Checks and gate: `gated_dispatch/verify.py`, `gated_dispatch/gate.py`
- Records: `gated_dispatch/ledger.py` (cost ledger), `gated_dispatch/dispatch_log.py` (per-attempt log)

### Plain-text view

```text
                 ┌──────────────────────────────────────────────┐
                 │                gated-dispatch                │
  prompt +       │                                              │
  model/class ──►│  routing ──► budget preflight ──► dispatch ──┼──► model provider API
                 │     │              │                  │      │    (or local model)
                 │     │              │                  ▼      │
                 │     │              │               verify    │
                 │     │              │                  │      │
                 │     │              │                  ▼      │
                 │     │              │            approval gate│◄── human: yes / no
                 │     ▼              ▼                  ▼      │
                 │  blocked row   blocked row      ledger row  │
                 └──────────────────────────────────────────────┘
                                    │
                                    ▼
                        cost ledger (JSONL, one row per run)
```

Every path ends in the ledger. There is no outcome that leaves no record.

## 🔧 How it is implemented

- **Language/runtime:** Python ≥ 3.11, standard library only — no third-party dependencies to audit or break.
- **Entry points:** the `gated-dispatch` command (after `pip install -e .`), `python -m gated_dispatch.cli`, or `gated_dispatch.cli.run(...)` from your own code with an injected transport for testing.
- **Providers:** OpenAI-compatible HTTP endpoints, plus provider-specific adapters; a stub transport makes the full loop testable offline with no API key.
- **Metering:** token counts from the provider response's usage fields, priced from a published list-price table (`gated_dispatch/pricing.py`); where a provider returns its own exact cost, that figure is booked instead. Budget envelopes hold at 90% of a ceiling and hard-stop at 100%, before dispatch.
- **Where it runs:** anywhere Python runs — a laptop, a server, or CI. The ledger, dispatch log, and throttle state are plain files beside each other; there is no database and no hosted service.

Deeper reading: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) · [docs/SECURITY.md](docs/SECURITY.md) · [docs/diagrams.md](docs/diagrams.md)

## 🧪 Worked example (synthetic, offline)

Five runnable examples live in [`examples/`](examples/) — no API key, no network, a stub provider returning fixed usage counts. Each prints every stage and asserts its outcome:

| # | Scenario | Ledger status | What it proves |
|---|---|---|---|
| 01 | Required term present, human says yes | `approved` | The happy path, end to end |
| 02 | Required term present, human says no | `rejected-gate` | A human "no" is still a metered, recorded outcome |
| 03 | 120 tokens in, 45 out | `approved` | The cost math (below) |
| 04 | Budget envelope already at its cap | `blocked-envelope:*` | Budget stops dispatch *before* any provider call |
| 05 | Approve + verification-fail + gate-reject | 3 rows | One row per run; prompts stored as hashes only |

The metering arithmetic in example 03, at the published list price for the example model ($0.25 per million input tokens, $2.00 per million output tokens):

```text
120 input tokens  × $0.25 / 1,000,000 = $0.000030
 45 output tokens × $2.00 / 1,000,000 = $0.000090
                                       ──────────
total cost booked on the ledger row  = $0.000120
```

A ledger row looks like this (trimmed):

```json
{"ticket": "GD-20261110-0001", "model": "gpt-5-mini", "prompt_sha256": "…", "prompt_chars": 41, "tokens_in": 120, "tokens_out": 45, "cost_usd": 0.00012, "status": "approved", "checks": {"non_empty": true, "within_max_chars": true, "contains:change": true}}
```

## 🗂️ Folder map

```text
gated-dispatch/
├── gated_dispatch/     the package: routing, dispatch, verification,
│                       approval gate, ledger, pricing, masking
├── tests/              offline test suite (stub transport, no API key)
├── examples/           five runnable end-to-end examples (above)
├── docs/               architecture, deployment, security, diagrams,
│                       decision records, and runtime registries the
│                       dispatcher reads (hashes only, never prompt text)
├── security/           policy, binding, and scanner components with tests
├── .github/workflows/  promotion pipeline: dev → test → cert → main
├── dispatch-approvals.json   approval register read by the gate
├── pyproject.toml      package metadata; console entry point
└── CHANGELOG.md        plain-language release history
```

## ▶️ Run and test

```bash
# offline: full test suite, stub transport, no API key needed
python -m unittest discover -s tests -v

# offline: the five worked examples
python examples/01_basic_dispatch.py
python examples/03_cost_ledger_metering.py

# live: point at any OpenAI-compatible endpoint
pip install -e .
export GATED_DISPATCH_BASE_URL="https://api.openai.com/v1"
export GATED_DISPATCH_API_KEY="..."   # your key, from your environment only
gated-dispatch "Summarize this week's change log in two sentences." \
  --model gpt-5-mini --require-term "change" --ledger ledger.jsonl
```

Without `--yes`, the command stops at the approval gate and waits for your answer. `--yes` is the explicit opt-in for automation that carries its own approval; it is recorded on the ledger row.

## 📜 Version history (summary)

Full detail in [CHANGELOG.md](CHANGELOG.md). The short version:

- **v0.1** — the core loop: dispatch → verify → approval gate → ledger.
- **v0.2** — metered tickets: usage-field token counts, published-rate pricing, budget envelopes with holds and hard stops.
- **v0.3** — throttling and instrumentation: per-model limits, retries with backoff, one record per attempt.
- **v0.4** — routing by work class, prompt provenance, personal-data masking, an approval register for high-cost models, and provider-exact cost booking.

## 📄 License

MIT — see [LICENSE](LICENSE).
