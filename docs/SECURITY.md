# Security — gated-dispatch

🎯 **TL;DR** — The tool is built to stop rather than guess: unapproved, unpriced, unmasked, or unverifiable work does not dispatch. Secrets stay in the environment, prompts stay out of the ledger, and every refusal is recorded.

## 🛡️ Trust assumptions

- The operator running the tool is trusted; the model provider is not assumed to return well-formed, correctly-sized, or correctly-attributed output.
- The ledger is meant to be shareable. Anything written to it must be safe to publish.
- Budget ceilings are a safety control, not just accounting: they bound the blast radius of a runaway loop or a misrouted request.

## 🔒 Controls

- **Fail-closed approval gate.** Output is approved only on an explicit human yes or a recorded explicit opt-in (`--yes` / `auto_approve=True`). No terminal, end of input, or silence all record `rejected-gate`.
- **Verification before review.** Deterministic checks (non-empty, size, required terms, JSON validity) reject bad output before it can reach a human or a downstream consumer.
- **Unmetered means stopped.** A model with no published price is refused before dispatch. There is no path that spends unmeasured money.
- **Budget preflight.** Envelope and lane ceilings are checked against month-to-date ledger spend before dispatch: hold at 90%, hard stop at 100%. A blocked run still writes its ledger row.
- **Approval register for high-cost classes.** Designated model classes require a pre-registered, unexpired approval for the specific purpose (`dispatch-approvals.json`). A missing or unreadable register covers nothing — the check fails closed.
- **Routing containment.** A request that resolves outside its routing class is refused by name. Inputs marked with the highest sensitivity class are confined to local models; there is no degrade-to-cloud path.
- **Personal-data masking (optional seam).** When a masking register is configured, prompts are masked after routing and completions re-identified before verification. The ledger records masking counts, never values. A register that fails to load blocks dispatch.
- **Prompt privacy.** Ledger rows store the prompt's SHA-256 and length only. The prompt registry is likewise hash-only.
- **Served-model drift flagging.** If the provider serves a different model than requested, the row records both and sets `model_match` to false instead of silently accepting the substitution.
- **Secrets handling.** API keys are read from environment variables at call time and never written anywhere by the tool. `.env` is git-ignored; `.env.example` carries variable names only.
- **No third-party dependencies.** The package is Python standard library only, which keeps the supply-chain surface at zero.

## ⚠️ Known limits

- The ledger is a plain append-only file. It provides an audit trail, not tamper-proofing; anyone with write access to the file can edit history. Treat file permissions as part of the control.
- Masking is a seam with a register you supply; its coverage is only as good as that register and the detectors behind it. It reduces exposure, it does not guarantee none.
- Cost figures from list prices are estimates of spend, reconciled against provider billing outside this tool. Provider-returned exact costs are booked when available.
- The approval gate proves a human (or a recorded opt-in) said yes. It cannot prove the human read carefully.

## 📬 Reporting

Found a problem? Open an issue on the repository. Please do not include real prompts, ledger rows with sensitive hashes you care about, or API keys in reports.
