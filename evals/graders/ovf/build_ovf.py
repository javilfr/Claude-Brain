#!/usr/bin/env python3
"""Assemble evals/tasks/ovf-*.json (owner-fit tasks) from evals/graders/ovf/<id>/.

Same layout as build_ovh.py (task.json, setup/, reference/, grader/, optional null/).
The grader script gets common.py and ovf/_helpers.py pasted in front of it.

  python3 evals/graders/ovf/build_ovf.py          write the task files
  python3 evals/graders/ovf/build_ovf.py --check  fail if a task file is out of date
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRADERS = HERE.parent
TASKS = GRADERS.parent / "tasks"
sys.path.insert(0, str(GRADERS))
from build_ovh import files  # noqa: E402


def build(src: Path) -> dict:
    meta = json.loads((src / "task.json").read_text(encoding="utf-8"))
    pre = (GRADERS / "common.py").read_text(encoding="utf-8") + "\n\n" + (HERE / "_helpers.py").read_text(encoding="utf-8")
    grader = []
    for f in files(src / "grader"):
        if f["path"] == "_grader.py":
            f["content"] = pre + "\n\n" + f["content"]
        grader.append(f)
    task = {"id": meta["id"], "title": meta["title"], "family": meta["family"], "task_class": meta["task_class"],
            "tier": meta["tier"], "split": "overnight", "prompt": meta["prompt"],
            "setup": files(src / "setup"),
            "grader": {"type": "command", "command": "{python} _grader.py", "files": grader},
            "reference": files(src / "reference"), "null": files(src / "null"), "notes": meta["notes"]}
    return task


def main(argv):
    bad = 0
    for src in sorted(HERE.iterdir()):
        if not (src / "task.json").is_file():
            continue
        task = build(src)
        out = TASKS / f"{task['id']}.json"
        data = json.dumps(task, indent=2, ensure_ascii=False) + "\n"
        if "--check" in argv:
            if not out.is_file() or out.read_text(encoding="utf-8") != data:
                print(f"out of date: {out.name}")
                bad += 1
        else:
            out.write_text(data, encoding="utf-8")
            print(f"wrote {out.name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
