# Deployment — gated-dispatch

🎯 **TL;DR** — There is no hosted service to deploy. gated-dispatch is a Python package you run where you work: install it, set two environment variables for live calls, and point it at a ledger file. Tests and examples run fully offline.

## 📦 Install

Requires Python ≥ 3.11. No third-party dependencies.

```bash
git clone https://github.com/OpenSesh95/gated-dispatch.git
cd gated-dispatch
pip install -e .
```

That provides the `gated-dispatch` command. Without installing, `python -m gated_dispatch.cli` works from the repo root, and `gated_dispatch.cli.run(...)` can be called from your own code.

## 🔑 Configuration

Live calls to an OpenAI-compatible endpoint read two environment variables at call time. Keys are never written to disk by the tool.

```bash
export GATED_DISPATCH_BASE_URL="https://api.openai.com/v1"
export GATED_DISPATCH_API_KEY="..."   # your key
```

[`.env.example`](../.env.example) lists the same variables as a template. Copy it to `.env` for local tooling that reads one; never commit a filled `.env` (it is git-ignored).

## ▶️ Run

```bash
# interactive: stops at the approval gate for your yes/no
gated-dispatch "Summarize this week's change log in two sentences." \
  --model gpt-5-mini --require-term "change" --ledger ledger.jsonl

# automation that carries its own approval: explicit, recorded opt-in
gated-dispatch "..." --model gpt-5-mini --ledger ledger.jsonl --yes
```

Each run prints its ticket id, status, and booked cost, and appends one row to the ledger. The dispatch log (one record per attempt) and throttle state are written beside the ledger unless `--dispatch-log` / `--throttle-state` say otherwise. Exit code is 0 only when the run was approved.

Useful flags: `--provider` (which provider lane), `--envelope` (which budget envelope the run draws from), `--expect-json`, `--acknowledge-hold` (proceed past a 90% budget hold, recorded on the ticket). `gated-dispatch --help` lists them all.

## 🧪 Verify an install

```bash
python -m unittest discover -s tests -v   # offline suite, stub transport
python examples/01_basic_dispatch.py      # one synthetic end-to-end run
```

Both need no API key and no network.

## 🚦 Promotion pipeline

Changes promote through branch stages — `dev` → `test` → `cert` → `main` — and each stage branch runs the full offline test suite in GitHub Actions (`.github/workflows/promote.yml`), bound to its GitHub Environment so every promotion is a logged deployment event. `main` is protected: changes land by pull request with a review.

## 🐳 Docker

The image installs the package and runs it as an unprivileged user, with `gated-dispatch` as the entry point.

```bash
docker build -t gated-dispatch .
docker run --rm gated-dispatch --help
```

Pass arguments after the image name exactly as you would to `gated-dispatch`. `docker-compose.yml` builds the same image and reads `.env`.
