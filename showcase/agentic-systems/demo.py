import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
from agentic_systems import Task, plan

data = json.loads((Path(__file__).parent / "data/example.json").read_text())
tasks = [Task(**{**t, "depends_on": tuple(t.get("depends_on", ()))})
         for t in data["tasks"]]
result = plan(tasks, data["budget_tokens"])
for key in ("order", "executable", "blocked", "deferred", "tokens_planned"):
    print(f"{key}: {result[key]}")
