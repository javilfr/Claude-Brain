#!/usr/bin/env python3
"""Assemble evals/tasks/ovh-*.json from the readable sources in evals/graders/ovh/<id>/.

  <id>/task.json      id, title, family, task_class, tier, prompt, sessions?, notes, null?
  <id>/setup/**       files the trial starts with
  <id>/reference/**   a solution that must pass the hidden grader
  <id>/grader/**      hidden files; grader/_grader.py gets common.py pasted in front

  python3 evals/graders/build_ovh.py          write the task files
  python3 evals/graders/build_ovh.py --check  fail if a task file is out of date
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE.parent / "tasks"


def files(folder: Path):
    if not folder.is_dir():
        return []
    return [{"path": p.relative_to(folder).as_posix(), "content": p.read_text(encoding="utf-8")}
            for p in sorted(folder.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]


def build(src: Path) -> dict:
    meta = json.loads((src / "task.json").read_text(encoding="utf-8"))
    common = (HERE / "common.py").read_text(encoding="utf-8")
    grader = []
    for f in files(src / "grader"):
        if f["path"] == "_grader.py":
            f["content"] = common + "\n\n" + f["content"]
        grader.append(f)
    task = {"id": meta["id"], "title": meta["title"], "family": meta["family"], "task_class": meta["task_class"],
            "tier": meta["tier"], "split": "overnight", "prompt": meta["prompt"]}
    if "sessions" in meta:
        task["sessions"] = meta["sessions"]
    task.update({"setup": files(src / "setup"),
                 "grader": {"type": "command", "command": "{python} _grader.py", "files": grader},
                 "reference": files(src / "reference"), "null": meta.get("null", []), "notes": meta["notes"]})
    return task


def main(argv):
    bad = 0
    for src in sorted((HERE / "ovh").iterdir()):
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
