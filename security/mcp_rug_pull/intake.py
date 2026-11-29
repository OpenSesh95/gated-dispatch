"""MCP intake check for the landing gate — vendored rug-pull scanner.

Wraps scanner/ (microsoft/agent-governance-toolkit at the pin in
VENDORED.json) with the gate's intake discipline:

- FINGERPRINT AT INTAKE AND PER SESSION: every MCP tool definition
  an incoming server presents is scanned, and compared against the
  fingerprint store (the definitions as first registered).
- A definition that CHANGED since registration is a rug pull
  (CRITICAL) → BLOCK. Re-registration is a deliberate, reviewed
  act (`--register`), never an automatic consequence of a scan.
- Heuristic hits below CRITICAL route to the REVIEW QUEUE (a JSON
  report on stdout); they never auto-pass and never silently block.

Usage:
  python3 intake.py --store fingerprints.json --tools tools.json [--config mcp-security.yaml]
  python3 intake.py --store fingerprints.json --tools tools.json --register

tools.json: [{"name": ..., "description": ..., "schema": {...}, "server": ...}, ...]
Exit codes: 0 PASS · 3 BLOCK · 4 REVIEW.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scanner.mcp_security import MCPSecurityScanner, MCPSeverity, load_mcp_security_config  # noqa: E402


def load_store(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text())
    return {}


def save_store(path: Path, store: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(store, indent=1, sort_keys=True))
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True)
    ap.add_argument("--tools", required=True)
    ap.add_argument("--config")
    ap.add_argument("--register", action="store_true",
                    help="after a PASS, record first-seen definitions into the store (reviewed act)")
    args = ap.parse_args()

    store_path = Path(args.store)
    store = load_store(store_path)
    tools = json.loads(Path(args.tools).read_text())

    config = load_mcp_security_config(args.config) if args.config else None
    scanner = MCPSecurityScanner(config=config)
    # Seed the registry with the stored definitions so check_rug_pull
    # compares each incoming definition against its registered one.
    for entry in store.values():
        scanner.register_tool(entry["name"], entry["description"], entry.get("schema"), entry["server"])

    findings = []
    worst = 0
    for tool in tools:
        threats = scanner.scan_tool(tool["name"], tool["description"], tool.get("schema"), tool.get("server", "unknown"))
        for t in threats:
            sev = t.severity
            findings.append({
                "tool": tool["name"], "server": tool.get("server", "unknown"),
                "type": t.threat_type.value, "severity": sev.value, "message": t.message,
            })
            if sev == MCPSeverity.CRITICAL:
                worst = max(worst, 3)
            elif sev == MCPSeverity.WARNING:
                worst = max(worst, 4)

    verdict = {0: "PASS", 3: "BLOCK", 4: "REVIEW"}[worst]
    print(json.dumps({"verdict": verdict, "tools_scanned": len(tools), "findings": findings}, indent=1))

    if worst == 0 and args.register:
        now = time.time()
        for tool in tools:
            key = f"{tool.get('server', 'unknown')}::{tool['name']}"
            if key not in store:
                store[key] = {"name": tool["name"], "server": tool.get("server", "unknown"),
                              "description": tool["description"], "schema": tool.get("schema"),
                              "first_seen": now, "last_seen": now}
            else:
                store[key]["last_seen"] = now
        save_store(store_path, store)
    return worst


if __name__ == "__main__":
    sys.exit(main())
