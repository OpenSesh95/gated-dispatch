# Changelog

All notable changes to gated-dispatch, in plain language. Newest first.

## Unreleased

- Documentation refresh: README rewritten with a worked metering example, five runnable end-to-end examples added under `examples/`, and architecture, deployment, and security guides added under `docs/`.
- This changelog rewritten as plain release notes.

## v0.4.50

- Approval register for high-cost model classes: designated classes now require a pre-registered, unexpired approval for the specific purpose before dispatch; a missing or unreadable register covers nothing, and refusals are recorded.
- Ledger rows now carry a material-sensitivity class copied from the run's input manifest, so every outcome records what class of material it handled.

## v0.4.49

- A designated checker model for drafting workflows: it returns quality verdicts only and never drafts, and mismatched pairings are refused.

## v0.4.48

- Draft-checking escalation moves to a stronger reasoning model; a new Gemini model is registered and priced (registration only, not added to any routing chain).

## v0.4.47

- Routing classifier guidance sharpened (planning vs drafting vs lookups); agreement on the reviewed case set rose to 91.7%. Production keeps the previous guidance until a fresh evaluation decides.

## v0.4.46

- Per-request output budgets: callers can pass an explicit output cap that threads through to the provider request. Fixes a cap defect that emptied some reasoning-model responses.

## v0.4.45

- The OpenAI flagship model joins more routing chains; routed dispatches to it now require a masking attestation.

## v0.4.44

- More OpenAI models become dispatchable routes (reasoning, code generation, bulk text), with image and audio models designated for their own seams.

## v0.4.43

- OpenAI flagship available for judgment workflows, fail-closed behind masking: sensitive-marked inputs are refused unless the caller attests the brief was masked first.

## v0.4.42

- Advisory routing classifier: a single small-model call suggests a routing class per request. The routing table still governs; classifier failure falls back to the table.

## v0.4.41

- Draft-check models move to a reasoning model that matched the previous checker on the check benchmark at lower cost. Verdicts only; substitution refused.

## v0.4.40

- An embedding model is designated and priced for the embedding seam.

## v0.4.39

- Defect fix: routing validation now judges the effective model after re-pins, so re-pinned models are admitted to their classes instead of refused everywhere. The refusal was fail-closed throughout.

## v0.4.38

- A small fast model is bound for text and triage work, with a warning that a thinking budget is required.

## v0.4.37

- Routing bindings reconciled to the capability map: local models for algorithmic work at $0, updated reasoning and drafting bindings, image and text-to-speech rows added, known gaps recorded.

## v0.4.36

- Routing taxonomy grows to five compute natures; a model-binding table registers and prices dispatchable models; routed external dispatches require a valid registered prompt stamp.

## v0.4.35

- New routing class for outward-draft compliance checks, served by a single designated checker: verdicts only, never drafts. Routed runs resolving outside their class are refused before dispatch.

## v0.4.34

- Test-suite fixes for stale expectations; promotion runs gain per-branch concurrency so a burst of pushes collapses to the newest run.

## v0.4.33

- Input manifests required for judgment-class routed runs; a masking register can be configured per run and its activity is recorded.

## v0.4.32

- A held provider lane is restored after its transport registration is fixed. The hold mechanism remains available; none are active.

## v0.4.31

- Lane-hold mechanism: a provider lane can be held by name, stopping service dispatches to it with the reason recorded while measurement stays exempt.

## v0.4.30

- Prepaid credit burns before billed spend: covered tickets book against the credit balance, tracked separately from cash budgets. A corrupt credit register stops dispatch fail-closed.

## v0.4.29

- Routing spread: coding, review, research, drafting, and content chains rebalanced across providers so no single provider is the default everywhere.

## v0.4.28

- Price-table refresh: nineteen catalog models updated to live rates by exact-id match; time-of-day-priced models keep their peak rate so they are never under-priced.

## v0.4.27

- Personal-data masking wired into dispatch: prompts masked after routing, completions re-identified before verification, counts recorded and never values. Register loading is fail-closed.

## v0.4.26

- Routing stamps gain a compute nature and work weight; work stamped deterministic is refused, since by definition it spends zero tokens.

## v0.4.25

- Feedback loop: a per-prompt outcome record (satisfied, failed, rework, exceptional) keyed to the dispatch ticket.

## v0.4.24

- Scheduled jobs and work items carry routing stamps recording how they were routed.

## v0.4.23

- Query routing table live at the gate: twelve routing classes with per-class model chains; requests resolving outside their class are refused by name; highest-sensitivity inputs fail closed to local models.

## v0.4.22

- Provider-exact cost booking: tickets book the sum of their attempts' provider-returned costs instead of re-estimating from tokens. Price steps are effective-dated.

## v0.4.21

- Assembly-pattern guard: multi-model patterns must be registered with evaluation evidence beating their class baseline before use.

## v0.4.20

- Input descriptor standard: controlled vocabulary for input manifests, with validation; benchmark summaries record reproducibility stamps.

## v0.4.19

- Defect fix: verification treats a provider response with no content as empty text instead of crashing.

## v0.4.18

- External calibration store: benchmark records validated for provenance, stored append-only, weighted so local measurements take over as they accumulate.

## v0.4.17

- Live-cost routing: fallback chains rank models by expected cost per successful run from live prices and measured success rates, with a static fallback marked stale if live pricing fails.

## v0.4.16

- Judge calibration: verdict-mode verification (anchored terms plus verdict structure); summaries name the judge's calibration state.

## v0.4.15

- Prompt stamps (id, version, content hash, temperature class) ride every dispatch record. Prompt texts never leave the registry.

## v0.4.14

- Hash-only prompt registry: supersede, never overwrite. A changed prompt invalidates its prior benchmark pairing.

## v0.4.13

- Quarantined model catalog: 475 catalog models registered and priced, fireable only in named measurement mode, in no routing chain.

## v0.4.12

- OpenRouter lane wired with a serve map of verified free-form models; models with no free form are refused by name rather than silently spending paid rates.

## v0.4.11

- Model roster completion: seventeen more registry rows with license and data-policy class. Registered is not the same as wired or routed.

## v0.4.10

- Output caps sized by contract class (standard, long-form, reasoning) instead of a flat cap that emptied reasoning responses.

## v0.4.9

- Free-weights census: hosted free and local candidate models registered at $0.00 with license and data-policy class.

## v0.4.8

- Reasoning cap class declared for open-weight reasoning models, whose reasoning stream consumes the output cap before content arrives.

## v0.4.7

- Verification machinery: routing-change conflict lint, mutation scoring of the form gate, and a transport security battery (injection, role-escape, exfiltration).

## v0.4.6

- Output contracts per model, finish-reason scoring end to end, and certification checks for role-named legs.

## v0.4.5

- Served-model canary: periodic minimal probes per routed model, filing drift findings when the served model differs from the requested one.

## v0.4.4

- Environment tags on every attempt record; benchmark summaries with timing, value fields, and value-per-dollar.

## v0.4.3

- Cloud GPU lane: an Ollama node on cloud GPU joins dispatch, billed against prepaid credit at $0.00 cash.

## v0.4.2

- Quarantine scope clarified: the guard binds service dispatch only; named measurement is exempt.

## v0.4.1

- Preflight contract for scored runs: each leg declares its mode, dry-resolves to its expected model, and passes one gated proof dispatch before the run fires.

## v0.4.0

- Class-priority throttle queue with aging, so lower-priority batches cannot starve; stale queue registrations prune automatically.

## v0.3.9

- Cold-lane warm-up before the acquire clock; lane-scoped acquire budgets; queue-wait time joins the dispatch record.

## v0.3.8

- Named-model measurement mode: fires the requested model as itself, outside the fallback chain, for measurement only, fail-closed on breach.

## v0.3.7

- New model registrations and pricing; commodity requests pin the current fast model as chain head.

## v0.3.6

- Cost-source label correction: the Google lane reads list price, since the tier is paid. Historical records keep their original label.

## v0.3.5

- Multi-agent model transport via the provider's Responses endpoint, metered from exact cost figures; null-error handling fixed.

## v0.3.4

- Operator-study instrumentation: caller-passed confidence and contribution scores, verifier overhead, per-model stability view.

## v0.3.3

- Small-model registrations and pricing.

## v0.3.2

- Served-model pricing fallback: an unpriced served id no longer raises a raw error; the run falls back to the requested model's rate and stops with a named error.

## v0.3.1

- Hedged commodity requests (two models in parallel, first completion wins; deliberative classes never hedge) and stall-cause capture on stopped runs.

## v0.3.0

- Throttle table and dispatch instrumentation: per-model allowlist with error budgets and cooldowns, concurrency limits, retries with backoff, one record per attempt. High-stakes classes fail closed; commodity classes degrade down a fallback chain.

## v0.2.2

- Pricing correction: reasoning tokens priced into output where the provider bills them at the output rate.

## v0.2.1

- Local lane: models on your own hardware via an OpenAI-compatible endpoint, priced at exactly $0.00 with exact token counts.

## v0.2.0

- Metered dispatch: provider adapters parse token counts from usage fields; tickets record provider, requested vs served model with drift flagging, and budget snapshots. Budget envelopes carry sub-ceilings, a 90% hold, and hard stops; unmetered models stop before dispatch.

## v0.1.0

- First slice: the core loop — dispatch, verify, approval gate, ledger — standard library only.
