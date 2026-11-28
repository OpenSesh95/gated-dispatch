"""Lane state register — the gate's record of lane availability.

Born of the 2026-11-28 forensic audit (GCP Ollama lane): the lane
table held the gcp lane live while its node had been TERMINATED for
seven days, and two construction dispatches hung ~39 s each against
an absent tailnet device. The audit's requirement: lane-table state
and node state must not be able to diverge silently again. A dispatch
against a parked lane now refuses at the table
(``blocked-lane:parked`` in cli.run), never at a transport hang.

State lives in ``lane-state.json`` at the gate tree root (the grant
register's pattern). DEFAULT_STATE below is the audited truth at
this module's landing; the JSON register overrides it when present.
The wake proof (FinOps, T2.1) sets and clears states through
set_state() or the module CLI:

    python3 -m gated_dispatch.lane_state show
    python3 -m gated_dispatch.lane_state set gcp live --by finops-wake --reason "wake proof GD-..."
    python3 -m gated_dispatch.lane_state set gcp parked --by finops --reason "node terminated"

A missing register is inert (defaults stand). A CORRUPT register
fails toward the defaults and prints to stderr — for a lane whose
default is parked, the audited truth stands until the wake proof
writes a clean register.
"""

import json
import os
import sys
from datetime import datetime, timezone

REGISTER_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "lane-state.json")

# The audited truth at landing (forensic audit, 2026-11-28): the
# gcp-ollama home-zone node has been TERMINATED since 2026-11-21 and
# its zone refuses starts on stockout. FinOps' zone-flexible wake
# proof clears this state on the first successful wake.
DEFAULT_STATE = {
    "gcp": {
        "state": "parked",
        "since": "2026-11-21",
        "reason": ("gcp-ollama home-zone node TERMINATED 2026-11-21; "
                   "zone refuses starts on stockout (forensic audit "
                   "2026-11-28)"),
        "set_by": "forensic-audit-2026-11-28",
    },
}

STATES = ("live", "parked")


def _now():
    return datetime.now(timezone.utc).isoformat()


def load_state():
    """The effective lane-state map: register rows override defaults.

    Returns {lane: {"state", "since", "reason", "set_by"}}.
    """
    state = {lane: dict(row) for lane, row in DEFAULT_STATE.items()}
    try:
        with open(REGISTER_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            for lane, row in data.items():
                if isinstance(row, dict) and row.get("state") in STATES:
                    state[lane] = row
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as exc:
        print(f"lane_state: register unreadable ({exc}); audited "
              "defaults stand", file=sys.stderr)
    return state


def lane_parked(provider):
    """(True, row) when the provider's lane is parked, else
    (False, row-or-None)."""
    row = load_state().get(provider)
    if row and row.get("state") == "parked":
        return True, row
    return False, row


def set_state(lane, state, by, reason):
    """Write one lane's state to the register (the wake proof's
    surface). Returns the row written."""
    if state not in STATES:
        raise ValueError(f"state must be one of {STATES}")
    try:
        with open(REGISTER_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError):
        data = {}
    row = {"state": state, "since": _now(), "reason": reason,
           "set_by": by}
    data[lane] = row
    tmp = REGISTER_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, REGISTER_PATH)
    return row


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] == "show":
        print(json.dumps(load_state(), indent=1))
        return 0
    if argv[0] == "set" and len(argv) >= 3:
        lane, state = argv[1], argv[2]
        by = reason = ""
        rest = argv[3:]
        for i, tok in enumerate(rest):
            if tok == "--by" and i + 1 < len(rest):
                by = rest[i + 1]
            if tok == "--reason" and i + 1 < len(rest):
                reason = rest[i + 1]
        row = set_state(lane, state, by or "cli", reason)
        print(json.dumps({lane: row}, indent=1))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
