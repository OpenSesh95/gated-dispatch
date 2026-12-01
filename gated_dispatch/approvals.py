"""Dispatch-approvals register — pre-registered approvals of record
for Fable-class and Opus-class frontier dispatches.

Born of Privacy Audit #2's fix, approved with his strengthening
(2026-11-30): batten down the hatches for FABLE & OPUS calls — an
unapproved Fable or Opus call is a MAJOR BREACH. The standing
dispatch-edge rule: no Fable-class or Opus-class frontier dispatch
fires without a pre-registered approval of record; the gate refuses
unregistered dispatches of those classes at the dispatch edge
(``blocked-approval:unregistered-frontier`` in cli.run).

The register lives in ``dispatch-approvals.json`` at the gate tree
root (the lane-state register's pattern). Entries are matter-scoped:
each names the matter it covers, the classes covered, and the
approval of record it cites (EA logs the approval; this register is
the gate's machine-readable mirror). Entries are written by the gate
on notice of an approval — a dispatching desk never registers its
own cover (add_entry is the gate's surface, not a dispatcher's).

FAIL-CLOSED, deliberately unlike the lane-state register: there are
no default entries. A missing or corrupt register yields NO entries,
so every fable/opus dispatch refuses until the register reads clean.
"""

import json
import os
import sys
from datetime import date

REGISTER_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dispatch-approvals.json")

GUARDED_CLASSES = ("fable", "opus")


def model_class(model):
    """The guarded class a model id belongs to, or None.

    Substring on the model id, provider-agnostic (his strengthening,
    2026-11-30): "fable" / "opus" anywhere in the id — anthropic
    direct, openrouter-prefixed, and :batch forms all match.
    """
    mid = (model or "").lower()
    for cls in GUARDED_CLASSES:
        if cls in mid:
            return cls
    return None


def load_entries():
    """The register's entries, or [] when the register is missing or
    unreadable (fail-closed: no entries, no cover)."""
    try:
        with open(REGISTER_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as exc:
        print(f"approvals: register unreadable ({exc}); no entries "
              "stand — fable/opus dispatches refuse", file=sys.stderr)
        return []
    if isinstance(data, dict):
        entries = data.get("entries")
        if isinstance(entries, list):
            return [e for e in entries if isinstance(e, dict)]
    return []


def _unexpired(entry, today=None):
    expiry = entry.get("expiry")
    if not expiry:
        return True
    today = today or date.today().isoformat()
    return str(expiry) >= today


def covering_entry(cls, matter):
    """The register entry covering a dispatch of class `cls` under
    `matter`, or None. Cover requires: the class is in the entry's
    classes_covered, the entry's matter matches the run's matter
    exactly, and the entry is unexpired. A run with no matter is
    covered by nothing."""
    if cls is None or not matter:
        return None
    for entry in load_entries():
        if entry.get("matter") != matter:
            continue
        if cls not in (entry.get("classes_covered") or []):
            continue
        if not _unexpired(entry):
            continue
        return entry
    return None


def add_entry(entry):
    """Append one entry to the register (the gate's write surface,
    on notice of an approval of record). Returns the register."""
    try:
        with open(REGISTER_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            data = {"entries": []}
    except (OSError, ValueError):
        data = {"entries": []}
    data.setdefault("entries", []).append(entry)
    tmp = REGISTER_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, REGISTER_PATH)
    return data
