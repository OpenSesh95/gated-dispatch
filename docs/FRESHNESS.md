# Freshness — gated-dispatch

Liveness expires. A claim without a dated reading is UNMEASURED, not true.

| Surface | TTL | Stale behavior |
|---|---|---|
| Live signal (urgent/action-changing) | 5 min | label UNVERIFIED/STALE + last-read time; do not alarm |
| Provider/account liveness | 24 h | re-read or label UNMEASURED |
| Price/config tables | 7 d | flag drift; verify exact ids, exclude tail matches |
| Prompt pins | per change | manifest pin mismatch fails bootstrap |

## Worked example
Worked example — unpriced model. Input: dispatch request names a model absent from the price table. Correct behavior: fail closed with a named error before any provider call; never estimate a price silently. Receipt: model id, table version, refusal reason, zero spend.

Rule of record: a handoff, monitor note, memory entry, or earlier estimate is
never sufficient evidence for an urgent alert. Fresh source + timestamp, printed.
