# Material-class field — schema of record (gate desk, filed 2026-11-30)

Privacy Audit #2 fix, leg (2): every dispatch record carries the class of
material it dispatched. I&A's A3 audit leg reads this field's presence from
the records as they land; a missing field reads UNVERIFIED, never passed.

## Field

- **Name:** `material_class`
- **Carrier:** the dispatch ledger rows written by `ledger.append_row`
  (the gate tree's `*.jsonl` dispatch records — the same rows that carry
  the ticket id, seat, and cost).
- **Type:** string, one of the value set below. Always present on rows
  written after the enforcement ladder lands; never null.

## Value set

| Value | Meaning |
|---|---|
| `public` | manifest data.sensitivity = public |
| `internal` | manifest data.sensitivity = internal |
| `sensitive` | manifest data.sensitivity = sensitive |
| `compartmented` | manifest data.sensitivity = compartmented |
| `unmanifested` | the run carried no C-047 manifest (unrouted / ad-hoc traffic) — a stated fact, not a default fill |

## Derivation

`material_class` is copied from the run's C-047 input manifest
(`data.sensitivity`, inputs.py vocabulary 1.0) at the ledger finish sites —
the same seam discipline as the env tag: the value is the manifest's, never
inferred from the seat, the class, or the content. Legacy ledgers are never
backfilled; rows written before the ladder lands carry no field and read
UNVERIFIED to the audit, as designed.

## Status

Schema declared 2026-11-30 ahead of the build so the audit can read it.
The field lands in records with the dispatch-edge enforcement ladder
(register + guard + this field); the register of record is
`dispatch-approvals.json` beside this file.
