#!/usr/bin/env python3
"""Assemble evals/tasks/ovu-*.json from the readable sources in evals/graders/ovu/<id>/.

Hidden-graded tasks for kinds of request no other task covers (refactor, add tests,
codebase questions, performance, SQL, CI, Spanish email, decision memo, phone
dashboard, personal-finance calculator, backtest).

  <id>/task.json         id, title, family, task_class, tier, prompt, notes, null?
  <id>/setup/**          files the trial starts with
  <id>/reference/**      a solution that must pass the hidden grader
  <id>/grader/**         hidden files; grader/_grader.py gets common.py pasted in front
  <id>/reference_alt/**  a differently written correct solution (tests only, not built)
  <id>/near/<name>/**    near misses: files laid over the reference that must FAIL
                         (tests only, not built; near/<name>/_delete lists paths to remove)

  python3 evals/graders/build_ovu.py          write the task files
  python3 evals/graders/build_ovu.py --check  fail if a task file is out of date
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE.parent / "tasks"
SRC = HERE / "ovu"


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
    task.update({"setup": files(src / "setup"),
                 "grader": {"type": "command", "command": "{python} _grader.py", "files": grader},
                 "reference": files(src / "reference"), "null": meta.get("null", []), "notes": meta["notes"]})
    return task


def sources():
    return [s for s in sorted(SRC.iterdir()) if (s / "task.json").is_file()] if SRC.is_dir() else []


def main(argv):
    bad = 0
    for src in sources():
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
    if "--check" in argv:
        built = {s.name for s in sources()}
        for out in sorted(TASKS.glob("ovu-*.json")):
            if out.stem not in built:
                print(f"no source for: {out.name}")
                bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
