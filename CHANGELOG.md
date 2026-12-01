**v0.4.50** — Dispatch-edge enforcement (Privacy Audit #2 fix, approved with his strengthening 2026-11-30: an unapproved Fable or Opus call is a MAJOR BREACH). Three parts. (1) THE REGISTER — new module gated_dispatch/approvals.py + dispatch-approvals.json at the gate tree root: matter-scoped entries citing the approval of record (EA logs it; the register is the gate's machine-readable mirror), written by the gate on notice of an approval — a dispatching desk never registers its own cover. First entry DA-2026-11-30-001: the Sunday canary probe's standing pre-registration (canary.py passes matter=CANARY_MATTER). (2) THE GUARD — cli.run refuses blocked-approval:unregistered-frontier when the fire seat's model id carries a guarded class (substring "fable"/"opus", provider-agnostic, :batch and openrouter-prefixed forms included) and no unexpired entry covers that class for the run's matter (new kwarg matter=). Placement: beside the masking guard, before metering and transport. Fail-closed: a missing or unreadable register covers nothing (deliberately unlike lane-state's defaults — approvals have no defaults). The routing table's standing authority is NOT a pre-registered approval: routed opus flagship fires refuse until a matter-scoped entry exists (his confirmation 2026-11-30; the gate does not infer a standing entry). (3) MATERIAL CLASS — ledger rows gain material_class, copied at the run's head from the C-047 manifest's data.sensitivity and threaded through `base` so every finish site writes it ("unmanifested" where no valid manifest steered the run; schema of record in material-class-schema.md). Rows written before this version carry no field and read UNVERIFIED to the weekly audit, as designed; legacy ledgers are never backfilled. Tests: test_approvals (class test · register cover/expiry/fail-closed · guard refuse/pass/wrong-matter · material class on refusal + success rows) + test_openai_seat's other-seats test now carries a registered matter.

# Changelog

All notable changes to gated-dispatch. Entries describe product
changes only.

**v0.4.49** — Designated checker for canon drafting
- Canon drafting workflows gain a designated checker seat (grok-4.20 reasoning) that returns QA verdicts only and never drafts.
- The checker fires only inside the canon-QA loop, and that loop serves only the checker seat; any other pairing is refused.
- The checker binding adds no OpenAI seat; the class's existing exclusions are unchanged.

**v0.4.48** — Draft-check flagship moves to Claude Opus; Gemini 3.1 Pro registered
- Draft checking's escalation seat moves from Grok reasoning to claude-opus; the checker chain seat is unchanged.
- gemini-3.1-pro is registered on the Google lane and priced at $2.00/$12.00 per million tokens (≤200k context tier). Registration only; it is not added to any routing chain.

**v0.4.47** — Router-brain priming v3 (development only)
- Sharper classification boundaries: planning a sequence is not drafting, running a tool is not authoring code, and single-fact status checks are lookups.
- A missing class definition (live-wire updates) is added so the classifier can return it.
- Agreement on the reviewed case set rose to 91.7%; production keeps the previous priming until a fresh shadow evaluation decides the cutover.

**v0.4.46** — Per-request output budgets
- Fixed a cap defect that emptied OpenAI reasoning responses: gpt-5.5 and o3 move to the reasoning cap class (4,096 tokens) and gpt-5.3-codex to the long-form class.
- Callers can now pass an explicit output budget (max_tokens) that threads through dispatch into the provider request.

**v0.4.45** — OpenAI flagship voice available to more request types
- gpt-5.5 joins the flagship voice pool for live-wire updates, research, content voice, and coding tasks, in addition to panel verdicts and commissions.
- Any routed dispatch to an OpenAI seat now requires a masking attestation; unrouted named/measurement work is unchanged.
- Canon drafting, spiritual study, and draft checking remain excluded from the OpenAI pool.

**v0.4.44** — OpenAI models integrated as first-class routes
- o3 (reasoning), gpt-5.3-codex (code generation), gpt-5.4-nano (bulk text), and gpt-5.4-mini (bulk text/summary) are dispatchable; gpt-5-image and gpt-audio are designated for their non-text seams.
- Coding chains gain the codex seat ahead of claude-sonnet; the drafting seat and judgment flagship are unchanged.
- Canon drafting and spiritual study gain no OpenAI seat, and automated commodity routing carries no OpenAI seat (it cannot attest masking).

**v0.4.43** — OpenAI flagship voice with fail-closed masking
- gpt-5.5 is dispatchable and can serve as a named flagship voice for panel verdicts and commissions; default flagships are unchanged.
- Dispatches to the OpenAI seat in judgment contexts, or with sensitive-marked inputs, are refused unless the caller attests the brief was masked first.

**v0.4.42** — Router brain, stage 1
- New classifier module: a single named-mode call to mistral-large (via OpenRouter) suggests a routing class for each request.
- The routing table governs: deterministic classes never dispatch to the brain, judgment classes cannot be downgraded, and any classifier failure falls back to the table's answer.
- Stage 1 is advisory machinery only; no dispatch paths change.

**v0.4.41** — Draft-check seats move to Grok reasoning
- Draft checking's checker chain and flagship seat move from claude-opus to grok-4.20 reasoning, which matched Opus on the check benchmark at lower cost.
- The checker contract is unchanged: verdicts only, the checker never drafts, and seat substitution is refused.

**v0.4.40** — Embedding seat bound
- gemini-embedding-001 is designated as the embedding seat (3072-dimension vectors via the provider's embedding endpoint; not served through the text seam).

**v0.4.39** — Defect fix: re-pinned seats refused by routing
- Routing validation now judges the effective seat after model re-pins are applied, so a re-pinned model (e.g. gemini-3.5-flash serving as gemini-3.6-flash) is admitted to its classes instead of refused everywhere.
- The refusal was fail-closed throughout: nothing was misrouted, requests simply stopped at no cost.

**v0.4.38** — Gemini 3.1 Flash Lite bound for text/triage
- gemini-3.1-flash-lite is dispatchable for statistical text/triage work as a seeded exception; its binding carries a warning that a thinking budget is required.

**v0.4.37** — Routing bindings reconciled to the capability map
- Local models qwen3:14b, deepseek-r1:14b, and llama3.1:8b bind for algorithmic work at $0.
- Reasoning bindings: deepseek-v4.1-flash (primary), tencent/hy4-flash, grok-4.20 non-reasoning (workhorse), gemini-3.5-flash (drafting).
- Image generation binds grok-imagine-image (primary) and gemini-3.1-flash-lite-image (alternate); gemini-3.5-flash also binds as vision alternate, and a text-to-speech row is added.
- Known gaps recorded: video binds nothing, text-to-speech is single-source, and the embeddings seat is empty.

**v0.4.36** — Five-lane router and prompt-stamp enforcement
- The routing taxonomy grows from three compute natures to five, adding statistical and reasoning.
- A model-binding table lands: dispatchable models are registered and priced; audio/image models are designated for seams the text path does not serve.
- Routed dispatches on external lanes now require a valid registered prompt stamp — missing, unregistered, or hash-mismatched stamps are refused before transport. Named/measurement work is exempt.

**v0.4.35** — Draft-check class and routed-class containment
- New routing class for outward-draft compliance checks, served by a single designated checker seat (claude-opus): verdicts only (PASS / RETURN with per-rule failures); the checker never drafts.
- Routed-class containment: a routed run whose resolved seat lands outside its class's admitted set is now refused before transport.
- A fail-closed draft-check loop class serves the designated seat or stops — never the commodity degrade chain.

**v0.4.34** — Full-green test fix wave
- Four stale tests that encoded superseded behavior were corrected at their roots; no product code defects were involved.
- CI promotion runs gain per-branch concurrency, so a burst of pushes collapses to the newest head's run instead of one notification per push.

**v0.4.33** — Input manifests for judgment classes; masking register per run
- Routed runs in judgment classes (commissions and panel verdicts) must carry a valid input manifest; missing or invalid manifests are refused before any provider call.
- A masking register can be configured per run; the masking seam evaluates on every run and records whether it was active.

**v0.4.32** — xAI lane restored
- The xAI lane hold is lifted: the gate's xAI transport now points at the working provider registration, and Grok seats dispatch again.
- Lane holds remain available as a mechanism; none are active.

**v0.4.31** — Lane hold mechanism (xAI held)
- A lane can be held by name: service dispatches to held seats stop with the reason recorded, routing walks skip held candidates, and named-mode measurement stays exempt so the lane can still be probed.
- The xAI lane is held in this version (invalid stored credential); the hold lifts in v0.4.32.

**v0.4.30** — Grant-first cost booking
- Prepaid Anthropic credit now burns before billed spend: covered tickets book against the credit balance, and month-to-date totals track grant draw separately from cash envelopes.
- A corrupt credit register stops dispatch fail-closed; with no register configured, the feature is inert.

**v0.4.29** — Routing spread: Claude no longer the default
- Coding chains now head with north-mini-code, and panel verdicts and research gain nemotron-3-ultra as a free first alternate.
- Canon drafting and content voice chains head with gemini-3.6-flash, keeping the Opus flagship at the judgment point.
- Commodity degrade ranking now prices the free OpenRouter seats first instead of defaulting to Haiku.

**v0.4.28** — Price table refresh (2026-11-17)
- Nineteen quarantined catalog models refreshed to live OpenRouter rates (exact-id match); five reported deltas were rejected as false matches against different catalog ids.
- A model with time-of-day pricing keeps its peak rate in the table so it is never under-priced.

**v0.4.27** — PII masking wired into dispatch
- When a masking register is configured, prompts are masked after routing and completions re-identified before verification; masking counts (never values) are recorded per dispatch.
- Register loading is fail-closed: a bad register blocks the dispatch. With no register configured the seam is inert.
- Detection keeps protected terms intact: spans that swallow keep-listed terms are split so only the sensitive fragments mask. Retention verification reached 100% on the pinned set.

**v0.4.26** — Compute-nature stamps on routing
- Routing stamps gain a compute nature (deterministic, algorithmic, or probabilistic) plus work weight (impact and deliverables).
- Dispatches stamped deterministic are refused — by definition they spend zero tokens.

**v0.4.25** — Emoji feedback loop
- A per-prompt feedback record: a fixed emoji lexicon (satisfied, failed, rework, exceptional) appends an outcome row keyed to the dispatch ticket, prompt, routing class, and lane.
- Unknown emoji are rejected with no write; no reaction writes no row.

**v0.4.24** — Job and decomposition stamps
- Scheduled jobs carry a routing stamp on their definition (class, table version, lane, selected seat), and work items carry a decomposition stamp recording how they were routed.

**v0.4.23** — Query routing table live at the dispatch gate
- Twelve routing classes with per-class chains (cheapest capable first) and flagship seats now govern dispatch; requests resolving outside their class are refused by name.
- Compartmented-sensitivity inputs fail closed to local lanes on routed and unrouted runs alike, and the ad-hoc bypass class stops frontier requests that skip routing.
- The routing stamp rides every dispatch record.

**v0.4.22** — Provider-exact cost booking; effective-dated price steps
- Tickets now book the sum of their attempts' provider-returned costs exactly (OpenRouter usage cost; xAI cost ticks) instead of re-estimating from tokens at list prices.
- Price steps are effective-dated: gemini-4-carbon and gemini-4-argon step to $4/$20 on 2026-12-01.

**v0.4.21** — Assembly-pattern promotion guard
- Swarm/assembly patterns must be registered with evaluation evidence beating their class baseline before use; the registry opens empty, and unregistered patterns are refused.

**v0.4.20** — Input descriptor standard
- Input manifests gain a controlled vocabulary for life domain and query nature, with validation (unclassified inputs must name a candidate).
- Bench summaries record the input manifest and whether the run is reproducible (both stamps complete).

**v0.4.19** — Defect fix: empty completions in verification
- Verification now treats a provider response with no content as empty text instead of crashing.

**v0.4.18** — External calibration store
- Calibration records from external benchmarks are validated for full provenance (incomplete records refused), stored append-only, and weighted by a shrinkage function: an external prior's influence decays as local measurements grow.

**v0.4.17** — Live-cost routing
- Degradable routing walks now rank seats by expected cost per successful loop, computed at resolve time from live prices and each seat's measured success rate; unmeasured seats are priced and labeled as estimates.
- If live pricing fails, routing falls back to the static mapping and marks the stamp stale.

**v0.4.16** — Judge calibration
- Verification gains a verdict mode (anchored terms plus verdict structure); bench summaries name the judge's calibration state and print UNCALIBRATED when no current record exists.
- A stood-down judge's scores void to provisional on summaries.

**v0.4.15** — Prompt stamps ride the dispatch feed
- Every dispatch record (final and stopped) now carries its prompt stamp: prompt id, version, content hash, and temperature class. Prompt texts never leave the registry.

**v0.4.14** — Prompt provenance registry
- A hash-only prompt registry (supersede, never overwrite) tracks production prompts; bench runs without a complete stamp read as UNMEASURED, and a changed prompt invalidates its prior benchmark pairing.

**v0.4.13** — Quarantined model catalog
- 475 mined OpenRouter catalog models are registered as quarantined rows, priced from the catalog.
- Quarantine is mechanical: these ids fire only in named measurement mode, stop in any other mode, and enter no routing chain.

**v0.4.12** — OpenRouter lane wired
- The OpenRouter provider joins dispatch with a serve map of five verified free-form models (nemotron-3-ultra, gemma-4-26b, gemma-4-31b, flint-v1.0, north-mini-code).
- Registered models with no free form in the current catalog are refused by name rather than silently spending paid rates; OpenRouter rows refuse ruling and commission loop classes.

**v0.4.11** — Model roster completion
- Seventeen more registry rows (Kimi, Mistral, DeepSeek, Nemotron, Qwen, Llama 4, GLM lines), each with license and data-policy class. Hosted-free routes are priced $0.00; direct-API rows carry no price until sourced. Registered is not wired is not seated.

**v0.4.10** — Output caps sized by contract class
- Output caps are now set by cap class (standard 1,024 · long-form 4,096 · reasoning 4,096) instead of a flat 1,024 that emptied frontier reasoning responses.

**v0.4.9** — Free-weights census registered
- Thirteen hosted free model ids (Groq, OpenRouter free tier, SambaNova) plus three local rotation candidates are registered and priced $0.00, with license and data-policy class per row.
- Registration alone does not wire or seat a model; resolution refuses them until proven.

**v0.4.8** — Reasoning cap class for open-weight models
- qwen3:14b, deepseek-r1:14b, and grok-4.20 reasoning declare the reasoning cap class, since their reasoning stream consumes the output cap before content arrives.

**v0.4.7** — Verification machinery: conflict lint, mutation scoring, security battery
- A conflict lint dry-runs proposed routing changes against the active rule set and files collisions (advisory only).
- A standing mutant set scores the form gate by kill rate; bench results gain rate claims with confidence intervals (INDETERMINATE when the interval spans the bar).
- A transport-seam security battery (injection, role-escape, exfiltration) scores lanes before they serve.

**v0.4.6** — Output contracts and leg certification
- finish_reason is scored end-to-end (normalized to STOP / MAX_TOKENS / OTHER), and bench summaries flag truncated results.
- Every model declares an output contract (transport, modality, billing basis, cap class); verified returns assert against it and the outcome rides the dispatch record.
- Legs naming a role must hold a current certification when a cert store is supplied; drift and attributed failures expire certs.

**v0.4.5** — Served-model canary
- A canary probes every seated model id with one minimal named-mode dispatch per cycle and files drift findings when the served model differs from the requested one; it never edits a routing map.

**v0.4.4** — Bench summaries and environment tags
- Every attempt record carries an environment tag (dev, test, cert, prod); unknown values stop loudly.
- New bench summary per loop: wall, service, and queue time, value fields with the judge always named, and value-per-dollar by cost-source rule.

**v0.4.3** — Cloud GPU lane (GCP Ollama)
- A cloud provider joins dispatch: an Ollama node on cloud GPU, billed against prepaid credit (grant-offset) at $0.00 cash for the open-weight trio.
- The lane is cold-start (warm-up call plus a 240-second acquire budget), and the serving seat is recorded on each ticket.

**v0.4.2** — Quarantine scope clarified
- The quarantine guard binds service dispatch only; named-mode measurement is exempt by rule, and measurement errors never set a quarantine.

**v0.4.1** — Preflight contract for scored runs
- Before a scored run fires, each leg must declare its mode, dry-resolve to its expected seat, and pass one gated proof dispatch whose served model matches. A failing leg blocks the run and fires no proof.

**v0.4.0** — Class-priority throttle queue
- Contended throttle slots are granted in class-priority order with aging instead of poll order: effective rank improves the longer a waiter waits, so lower-priority batches cannot starve.
- Stale queue registrations prune automatically.

**v0.3.9** — Cold-lane warm-up and queue-wait timing
- Cold lanes warm up before the acquire clock runs, and acquire budgets are lane-scoped (240 s for local/cloud GPU, 120 s elsewhere), so a slow cold start can no longer time out a deliberative request.
- Queue wait time joins the dispatch record.

**v0.3.8** — Named-seat measurement mode
- A named seat mode fires the requested seat as itself, outside the commodity degrade chain, for measurement only; throttle discipline stays whole and a breach stops fail-closed with no degrade.
- Records carry the seat mode so measurement loops split from production loops in accounting.

**v0.3.7** — Gemini registrations and commodity pin
- New priced registrations: gemini-4-carbon ($2/$10, stepping to $4/$20 on Dec 1), gemini-4-hydrogen, gemini-3.1-pro-preview-customtools, gemini-3.5-transcribe, the gemma-4 pair at $0, and gemini-robotics-er-2-preview.
- Commodity requests pin gemini-3.6-flash as the chain head (a request naming gemini-3.5-flash re-pins to it); gemini-3.7-flash is quarantined and gemini-3.8-flash sits on bench probation — one error-budget breach quarantines it persistently.

**v0.3.6** — Cost-source label correction
- The Google lane's cost source now reads list (the tier is paid); it previously read free-tier. Historical records keep their original label.

**v0.3.5** — Multi-agent model transport
- grok-4.20-multi-agent serves on the provider's Responses endpoint (it refuses chat completions); the xAI lane routes this id there with a dedicated parser, metered from the provider's exact cost ticks.
- Fixed an error-shape check that treated a null error field as a failure.

**v0.3.4** — Operator-study instrumentation
- Dispatch records gain caller-passed seat confidence and seat contribution scores (stored, never computed by the gate), plus verifier overhead time and cost.
- The reference summarizer gains a per-model stability view (attempts, success/fail/superseded shares, mean latency).

**v0.3.3** — Small-model census registrations
- Price table adds grok-build-0.1 ($1.00/$2.00) and gemini-3.1-flash-lite-preview ($0.25/$1.50, priced at the served model's published rate), with throttle rules for both.

**v0.3.2** — Served-model pricing fallback
- Price table adds gemini-3.6-flash and gemini-3.7-flash ($0.75/$3.75 introductory through 2026-12-31).
- Fixed a defect where an unpriced served model id raised a raw error that looked like a provider failure; the run now falls back to the requested model's rate and stops with a named unmetered-served-model error.

**v0.3.1** — Hedged commodity requests; stall-cause capture
- Commodity-class requests can hedge: the resolved model and the next chain model fire in parallel and the first completion wins; deliberative classes never hedge.
- Every stopped loop's record carries its stall cause, and a caller-passed hop count rides the record.
- Price table adds the gemini-3.5/3.1 flash family rates.

**v0.3.0** — Throttle table and dispatch instrumentation
- Per-model allowlist with error budgets and cooldowns, per-lane concurrency and minimum intervals, and exponential-backoff retries. High-stakes classes fail closed; commodity classes degrade down a fallback chain instead of stalling.
- One record per attempt: latency, token counts, per-attempt cost with its source, form-gate result, and question fingerprints for repeat-question measurement.
- Provider error bodies normalize at the lane layer so transient failures retry and feed the error budget.

**v0.2.2** — xAI pricing correction
- Grok reasoning tokens are now priced into output (the provider bills them at the output rate on top of completion tokens); the base grok-4.20 id is priced explicitly.

**v0.2.1** — Local lane (Ollama)
- A local provider joins dispatch: models on the user's own hardware via an OpenAI-compatible endpoint, priced at exactly $0.00 so dispatches run with exact token counts.

**v0.2.0** — Metered dispatch (STD-0)
- Lane adapters for Anthropic, Gemini, and xAI parse token counts from each API's usage fields; tickets record provider, requested/served model with drift flagging, and budget snapshots.
- Budget envelopes carry lane sub-ceilings, a 90% hold, and hard stops; unmetered models stop before dispatch.

**v0.1.0** — First slice
- The core loop: dispatch → verify → approval gate → ledger, standard library only.
