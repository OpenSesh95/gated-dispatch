# 🤖 Agentic Systems

🎯 **TL;DR — The model proposes a plan; deterministic code decides what may run.**

---

## 🧩 What / Why

Agent frameworks often let the same model that proposed an action also authorize it.

This slice separates proposal from permission: tasks form a DAG, irreversible tasks (send / purchase / delete / post) require explicit per-task human approval, a token budget defers overflow, and anything downstream of a blocked or deferred task waits with it.

---

## 🏗️ Architecture

- `Task` — id, dependencies, token cost, `irreversible`, `approved`.
- `plan()` — Kahn topological sort with an alphabetical ready-set, so identical input yields identical output.
- Gate propagation: blocked/deferred status poisons dependents; nothing runs on a missing prerequisite.
- Cycles, duplicates, and unknown dependencies are rejected, never guessed around.

```mermaid
flowchart LR
    A[Agent proposes DAG] --> B{plan: topo-sort}
    B --> C[Executable]
    B --> D[Blocked: needs approval]
    B --> E[Deferred: over budget]
```

---

## ▶️ Quickstart / example

Synthetic data only (`data/example.json`). No network, no credentials, Python 3.10+ standard library only.

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

---

## 📊 Results — seen, not claimed

Expected demo output (abridged):

```text
order: ['gather', 'draft', 'send', 'archive']
executable: ['gather', 'draft']
blocked: ['send', 'archive']
```

Verified 2026-12-09: demo runs clean · 5 tests pass · synthetic data only.

---

## ✅ Status — honest

- **Showcase slice, not a production system.** One small, real, runnable algorithm extracted and sanitized for public reading; the wider system it illustrates is not included and is not claimed here.
- Known limit: static costs; no retries, parallelism, or runtime re-planning.
- All example data is synthetic. No secrets, hostnames, or private records.

---

## 🔗 Architecture / ADR

- 📐 Diagram above (Mermaid, renders on GitHub)
- 🧾 Decision record: [docs/adr/0001-approval-gate-outside-the-model.md](docs/adr/0001-approval-gate-outside-the-model.md)

## 🏷️ Topics

ai-agents · approval-workflow · human-in-the-loop · python
