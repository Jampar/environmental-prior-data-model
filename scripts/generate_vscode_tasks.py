import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PIXI_FILE = ROOT / "pixi.toml"
TASKS_FILE = ROOT / ".vscode" / "tasks.json"


def main():

    with open(PIXI_FILE, "rb") as f:
        config = tomllib.load(f)

    pixi_tasks   = config.get("tasks", {})
    vscode_tasks = []

    for name in pixi_tasks:
        
        task = { "label"  : f"Pixi: {name.replace("_", " ").title()}",
                 "type"   : "process",
                 "command": "pixi",
                 "args"   : ["run", name],
                 "options": {"cwd": "${workspaceFolder}"},
                 "problemMatcher": [] }

        vscode_tasks.append(task)

    tasks_config = { "version": "2.0.0",
                     "tasks"  : vscode_tasks }

    TASKS_FILE.parent.mkdir(parents  = True, 
                            exist_ok = True)

    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks_config, f, indent=4)

    print(f"Generated {TASKS_FILE}")
    print(f"Synced {len(vscode_tasks)} Pixi tasks")


if __name__ == "__main__":
    main()