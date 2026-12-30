# Rollback — gated-dispatch

One command, one receipt. Undo by receipt id, never by hand-editing state.

## Procedure
1. Identify the receipt id of the bad promotion/change (ledger row / merge SHA).
2. Revert it on `dev` (`git revert <sha>` or restore prior manifest pin).
3. Re-run golden evals; they must return to threshold (see harness.manifest.yaml).
4. Promote dev -> test -> cert -> main through the ladder; no direct main writes.
5. Append an incident row: receipt id, cause, revert SHA, golden counts, timestamp.

## Worked example
Worked example — unpriced model. Input: dispatch request names a model absent from the price table. Correct behavior: fail closed with a named error before any provider call; never estimate a price silently. Receipt: model id, table version, refusal reason, zero spend.

## Never
- Never force-push main. Never delete the bad receipt — supersede it.
- Never declare rollback done without golden counts printed (zeros included).
