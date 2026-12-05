#!/usr/bin/env python3
"""Assemble evals/tasks/ovl-*.json (long-project trials: one project over four chats) from evals/graders/ovl/<id>/.

  <id>/task.json      id, title, family, task_class, tier, sessions (4; chats 2-4 have fresh_clone), notes
  <id>/setup/**       files the trial starts with
  <id>/reference/**   a solution that must pass the hidden grader
  <id>/alt/**         a differently written correct solution (used by tests, not put in the task file)
  <id>/grader/**      hidden files; grader/_grader.py gets common.py pasted in front

  python3 evals/graders/build_ovl.py          write the task files
  python3 evals/graders/build_ovl.py --check  fail if a task file is out of date
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE.parent / "tasks"
sys.path.insert(0, str(HERE))
from build_ovh import files  # noqa: E402


def build(src: Path) -> dict:
    meta = json.loads((src / "task.json").read_text(encoding="utf-8"))
    common = (HERE / "common.py").read_text(encoding="utf-8")
    grader = []
    for f in files(src / "grader"):
        if f["path"] == "_grader.py":
            f["content"] = common + "\n\n" + f["content"]
        grader.append(f)
    sessions = meta["sessions"]
    return {"id": meta["id"], "title": meta["title"], "family": meta["family"], "task_class": meta["task_class"],
            "tier": meta["tier"], "split": "overnight", "prompt": sessions[0]["prompt"], "sessions": sessions,
            "setup": files(src / "setup"),
            "grader": {"type": "command", "command": "{python} _grader.py", "files": grader},
            "reference": files(src / "reference"), "null": meta.get("null", []), "notes": meta["notes"]}


def main(argv):
    bad = 0
    for src in sorted((HERE / "ovl").iterdir()):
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
