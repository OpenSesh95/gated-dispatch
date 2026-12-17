# ADR 0001 — Approval gate lives outside the model

## Status
Accepted (showcase slice).

## Context
Prompt-level instructions ("ask before sending") are advisory: a model
can forget, misread, or be talked out of them by injected content.

## Decision
Irreversibility is a typed field on the task, and approval is a separate
boolean a human sets. The planner — plain deterministic code — refuses
to schedule an unapproved irreversible task and everything downstream
of it. The model can propose; it cannot approve its own proposal.

## Consequences
Safety does not depend on model compliance. The cost is friction: every
irreversible step needs an explicit approval surface upstream, which is
the intended trade.
