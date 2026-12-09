"""A deterministic task planner with approval gates and a token budget.

The point of the slice: an agent proposes a DAG; this code — not the
model — decides what may run, in what order, and what waits for a human.
"""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Task:
    id: str
    depends_on: tuple[str, ...] = ()
    cost_tokens: int = 0
    irreversible: bool = False   # sends, purchases, deletes, posts...
    approved: bool = False       # human approval, per task

def plan(tasks: list[Task], budget_tokens: int) -> dict:
    if budget_tokens < 0:
        raise ValueError("negative budget")
    by_id: dict[str, Task] = {}
    for t in tasks:
        if t.id in by_id:
            raise ValueError(f"duplicate task id {t.id!r}")
        if t.cost_tokens < 0:
            raise ValueError(f"negative cost for {t.id!r}")
        by_id[t.id] = t
    for t in tasks:
        unknown = [d for d in t.depends_on if d not in by_id]
        if unknown:
            raise ValueError(f"{t.id!r} depends on unknown {unknown}")

    # Kahn topological sort; alphabetical ready-set keeps output stable.
    indegree = {t.id: len(t.depends_on) for t in tasks}
    dependents: dict[str, list[str]] = {t.id: [] for t in tasks}
    for t in tasks:
        for d in t.depends_on:
            dependents[d].append(t.id)
    ready = sorted(i for i, n in indegree.items() if n == 0)
    order: list[str] = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for nxt in dependents[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                ready.append(nxt)
        ready.sort()
    if len(order) != len(tasks):
        raise ValueError("dependency cycle detected")

    blocked: list[str] = []      # irreversible without approval, + dependents
    deferred: list[str] = []     # would exceed the token budget
    executable: list[str] = []
    spent = 0
    poisoned: set[str] = set()   # blocked or deferred; poisons dependents
    for tid in order:
        t = by_id[tid]
        if any(d in poisoned for d in t.depends_on):
            (blocked if any(d in blocked for d in t.depends_on) else deferred).append(tid)
            poisoned.add(tid)
        elif t.irreversible and not t.approved:
            blocked.append(tid); poisoned.add(tid)
        elif spent + t.cost_tokens > budget_tokens:
            deferred.append(tid); poisoned.add(tid)
        else:
            executable.append(tid); spent += t.cost_tokens
    return {"order": order, "executable": executable, "blocked": blocked,
            "deferred": deferred, "tokens_planned": spent,
            "budget_tokens": budget_tokens}
