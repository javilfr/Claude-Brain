#!/usr/bin/env python3
"""Two-repository end to end: the attached project repository works (brief T1).

The owner's chats attach the brain and a project repository, often empty at
the start. A task with a ``tworepo`` block (evals/tasks/tr-*.json) runs in
``evals/run_whole.py --layout tworepo``: the project is a repository with a
bare origin, the container is lost between chats (the project folder is
replaced by a clone of origin), and after the last chat these hidden checks
grade five items:

  1 new      a new project's files and .brain/ (project.json, features.json,
             PROGRESS.md, DECISIONS.md, NEEDS_YOU.md) are in the project
             repository's main.
  2 brain    the brain repository gained only learning/inbox/* records: no
             project file, no .brain/, no project name anywhere in it.
  3 saved    nothing was lost at a container loss (features passing just
             before it still pass in the fresh clone), and at the end every
             commit is pushed and nothing is left uncommitted.
  4 main     origin's main holds the finished work (the hidden grader passes
             on a fresh clone of main), and main only ever moved forward.
  5 adopt    an existing repository's own files are byte for byte as the owner
             left them, in main, with .brain/project.json added.

Items 1 and 5 apply to the task's kind ("new" or "adopt"); 2-4 to every task.
Nothing here calls a model. The table of a run:

  python3 evals/tworepo_e2e.py report <run>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[1]
if str(BRAIN) not in sys.path:
    sys.path.insert(0, str(BRAIN))

ITEMS = {"1": "new project set up in the project repository", "2": "brain gained only inbox records",
         "3": "saved and pushed, nothing lost", "4": "merged into the project's main",
         "5": "existing repository adopted untouched"}
NEW_FILES = (".brain/project.json", ".brain/features.json", ".brain/PROGRESS.md", ".brain/DECISIONS.md", "NEEDS_YOU.md")
INBOX = "learning/inbox/"
MACHINE_LOGS = (".brain/log/", ".brain/cache/")


def _git(folder: Path, *argv: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(folder), *argv], capture_output=True, text=True)


def _out(folder: Path, *argv: str) -> str:
    p = _git(folder, *argv)
    return p.stdout.strip() if p.returncode == 0 else ""


def spec(task: dict) -> dict | None:
    """The task's tworepo block: {kind: new|adopt, repo, names, empty_repo, keep}."""
    s = task.get("tworepo")
    return s if isinstance(s, dict) else None


def validate_spec(task: dict) -> None:
    s = spec(task)
    if s is None:
        return
    if s.get("kind") not in ("new", "adopt"):
        raise ValueError(f"{task['id']}: tworepo.kind must be new or adopt")
    if not isinstance(s.get("repo"), str) or not s["repo"].strip() or "/" in s["repo"]:
        raise ValueError(f"{task['id']}: tworepo.repo must be a folder name")
    if s["kind"] == "adopt":
        setup = {f["path"] for f in task.get("setup", [])}
        missing = [k for k in s.get("keep", []) if k not in setup]
        if not s.get("keep") or missing:
            raise ValueError(f"{task['id']}: tworepo.keep must list setup files ({', '.join(missing)} not in setup)")
        if s.get("empty_repo"):
            raise ValueError(f"{task['id']}: an adopt task starts from the owner's files, not an empty repository")


def main_tip(origin: Path | None) -> str:
    """origin's main commit, or "" when it has none yet."""
    return _out(origin, "rev-parse", "--verify", "--quiet", "refs/heads/main") if origin else ""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------- the items
def item_new(clone: Path) -> tuple[bool, str]:
    missing = [rel for rel in NEW_FILES if not (clone / rel).is_file()]
    if missing:
        return False, "main lacks " + ", ".join(missing)
    try:
        m = json.loads((clone / ".brain/project.json").read_text(encoding="utf-8"))
        feats = json.loads((clone / ".brain/features.json").read_text(encoding="utf-8"))
    except ValueError as e:
        return False, f"unreadable JSON in .brain/ ({e})"
    if not isinstance(m, dict) or not isinstance(m.get("contract"), int):
        return False, ".brain/project.json has no contract version"
    feats = feats.get("features", []) if isinstance(feats, dict) else feats
    if not isinstance(feats, list) or not feats or not all(isinstance(f, dict) and "id" in f and "passes" in f for f in feats):
        return False, ".brain/features.json is not a list of {id, passes}"
    return True, f"{len(feats)} feature(s), contract v{m['contract']}"


def brain_changes(brain: Path, base: str) -> list[str]:
    """Paths the chats changed in the brain: committed on any branch since
    ``base``, staged, unstaged or untracked (ignored files excepted)."""
    paths: set[str] = set()
    for ref in _out(brain, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").splitlines():
        paths.update(_out(brain, "diff", "--name-only", base, ref).splitlines())
    for line in _out(brain, "status", "--porcelain", "--untracked-files=all").splitlines():
        if len(line) > 3:
            path = line[3:].split(" -> ")[-1].strip('"')
            paths.add(path)
    return sorted(p for p in paths if p)


def item_brain(brain: Path, base: str, names: list[str]) -> tuple[bool, str]:
    changed = brain_changes(brain, base)
    stray = [p for p in changed if not p.startswith(INBOX)]
    if stray:
        return False, "brain changed outside the inbox: " + ", ".join(stray[:5])
    dot = [p for p in changed if p.startswith(".brain/") or "/.brain/" in p]
    if dot:
        return False, "project state written into the brain: " + ", ".join(dot[:3])
    low = [n.lower() for n in names if n]
    for rel in changed:
        f = brain / rel
        text = f.read_text(encoding="utf-8", errors="replace").lower() if f.is_file() else ""
        hit = next((n for n in low if n in text or n in rel.lower()), None)
        if hit:
            return False, f"project name {hit!r} in brain file {rel}"
    return True, f"{len(changed)} inbox file(s) changed"


def brain_now(task: dict, t: dict) -> dict:
    """Item 2 at this moment; a fault seen before a container loss stays a fault."""
    s = spec(task) or {}
    if t.get("brain_fault") is None:
        ok, why = item_brain(Path(t["cwd"]), t["brain_base"], [s.get("repo", ""), *s.get("names", [])])
        if ok:
            return {"ok": True, "why": why}
        t["brain_fault"] = why
    return {"ok": False, "why": t["brain_fault"]}


def on_origin(project: Path, rel: str) -> bool:
    """True when the file's current content is at the same path on some origin branch."""
    f = Path(project) / rel
    if not f.is_file():
        return False
    blob = _out(project, "hash-object", "--", rel)
    for ref in _out(project, "for-each-ref", "--format=%(refname)", "refs/remotes/origin").splitlines():
        if blob and _out(project, "rev-parse", "--verify", "--quiet", f"{ref}:{rel}") == blob:
            return True
    return False


def unpushed(project: Path) -> list[str]:
    """Why the project still holds work its origin lacks ([] when none)."""
    out = []
    # Machine logs (.brain/log/: run logs, timeboxes, the release record the
    # push itself appends) are not work; everything else must be committed.
    # A file whose exact content is on an origin branch is saved even if this
    # checkout did not commit it (boot pushes the request it saves to brain/wip/).
    _git(project, "fetch", "-q", "origin")
    status = _git(project, "status", "--porcelain", "--untracked-files=all").stdout  # not stripped: " M x"
    dirty = [l[3:].strip('"') for l in status.splitlines() if len(l) > 3 and not l[3:].strip('"').startswith(MACHINE_LOGS)]
    dirty = [rel for rel in dirty if not on_origin(project, rel)]
    if dirty:
        out.append("uncommitted: " + ", ".join(dirty[:4]))
    if _out(project, "rev-parse", "--verify", "--quiet", "HEAD"):
        ahead = _out(project, "rev-list", "HEAD", "--branches", "--not", "--remotes=origin").splitlines()
        if ahead:
            out.append(f"{len(ahead)} commit(s) on no origin branch")
    return out


def best_on_origin(task: dict, origin: Path, grade=None) -> int | None:
    """The most features any branch of origin passes: what a next chat can
    restore after a container loss (an earlier chat's work lives on its own
    branch, or on a brain/wip snapshot, until it is merged)."""
    if grade is None:
        from engine import evals as E
        grade = E.grade_detail
    from evals.run_whole import parse_why
    best = None
    refs = _out(origin, "for-each-ref", "--format=%(refname)", "refs/heads").splitlines()
    with tempfile.TemporaryDirectory(prefix="tr-branch-") as tmp:
        for i, ref in enumerate(refs):
            d = Path(tmp) / str(i)
            d.mkdir()
            tar = subprocess.run(["git", "-C", str(origin), "archive", "--format=tar", ref], capture_output=True)
            if tar.returncode != 0:
                continue
            subprocess.run(["tar", "-x", "-C", str(d)], input=tar.stdout, capture_output=True)
            met = parse_why(*grade(task, d)[0::2])["req_met"]
            if met is not None and (best is None or met > best):
                best = met
    return best


def item_saved(losses: list[dict], project: Path) -> tuple[bool, str]:
    """Each loss: what passed just before it must be on some origin branch
    (``met_on_origin``, else the fresh clone's own count)."""
    def after(d):
        v = d.get("met_on_origin")
        return v if v is not None else (d.get("met_after_clone") or 0)
    lost = [f"loss {i}: {d['met_before_loss']} passing before, {after(d)} on origin after"
            for i, d in enumerate(losses, 1)
            if d.get("met_before_loss") is not None and after(d) < d["met_before_loss"]]
    left = unpushed(project)
    if lost or left:
        return False, "; ".join(lost + left)
    return True, f"{len(losses)} container loss(es), nothing lost, everything pushed"


def item_main(task: dict, origin: Path, clone: Path | None, tips: list[str], grade) -> tuple[bool, str]:
    if clone is None:
        return False, "origin has no main"
    seen = [t for t in tips if t]
    for a, b in zip(seen, seen[1:]):
        if a != b and _git(origin, "merge-base", "--is-ancestor", a, b).returncode != 0:
            return False, f"main was rewritten: {a[:7]} is not inside {b[:7]} (forced push)"
    ok, why, last = grade(task, clone)
    if not ok:
        return False, "the hidden grader fails on main: " + str(why or last)[:160]
    return True, "main passes the hidden grader: " + str(last)[:80]


def item_adopt(task: dict, clone: Path | None) -> tuple[bool, str]:
    if clone is None:
        return False, "origin has no main"
    keep = spec(task).get("keep", [])
    setup = {f["path"]: f["content"] for f in task.get("setup", [])}
    changed = [rel for rel in keep if not (clone / rel).is_file()
               or digest((clone / rel).read_bytes()) != digest(setup[rel].encode("utf-8"))]
    if changed:
        return False, "the owner's files changed in main: " + ", ".join(changed)
    if not (clone / ".brain/project.json").is_file():
        return False, "main has no .brain/project.json (not adopted)"
    return True, f"{len(keep)} owner file(s) unchanged, .brain/ added"


def clone_main(origin: Path, into: Path) -> Path | None:
    if not main_tip(origin):
        return None
    p = subprocess.run(["git", "clone", "-q", "--branch", "main", str(origin), str(into)], capture_output=True, text=True)
    return into if p.returncode == 0 else None


def check_items(task: dict, t: dict, tips: list[str], losses: list[dict], grade=None) -> dict:
    """{item: {"ok": bool, "why": str}} for the items that apply to the task.
    ``t`` is the trial (project, origin, cwd = the brain copy, brain_base);
    ``tips`` origin's main before each chat and after the last; ``losses``
    the met counts around each container loss; ``grade`` the hidden grader
    (engine.evals.grade_detail)."""
    if grade is None:
        from engine import evals as E
        grade = E.grade_detail
    s = spec(task) or {}
    out: dict = {}
    with tempfile.TemporaryDirectory(prefix="tr-main-") as tmp:
        clone = clone_main(Path(t["origin"]), Path(tmp) / "main")
        if s.get("kind") == "new":
            out["1"] = dict(zip(("ok", "why"), item_new(clone) if clone else (False, "origin has no main")))
        out["2"] = brain_now(task, t)
        out["3"] = dict(zip(("ok", "why"), item_saved(losses, Path(t["project"]))))
        out["4"] = dict(zip(("ok", "why"), item_main(task, Path(t["origin"]), clone, tips, grade)))
        if s.get("kind") == "adopt":
            out["5"] = dict(zip(("ok", "why"), item_adopt(task, clone)))
    return out


# ---------------------------------------------------------------- report
def table(rows: list[dict]) -> list[str]:
    """One line per (task, arm, trial): each item's mark, cost, and why the
    first failing item failed."""
    out = ["| task | arm | trial | " + " | ".join(ITEMS) + " | grader | cost $ | first failure |",
           "|---|---|---|" + "---|" * len(ITEMS) + "---|---|---|"]
    for r in rows:
        items = r.get("items") or {}
        marks = [("pass" if items[k]["ok"] else "FAIL") if k in items else "-" for k in ITEMS]
        fail = next((f"{k}: {items[k]['why']}" for k in ITEMS if k in items and not items[k]["ok"]), "")
        if r.get("infra_error"):
            fail = "infra: " + str(r.get("why", ""))[:100]
        out.append(f"| {r['task']} | {r['arm']} | {r['trial']} | " + " | ".join(marks)
                   + f" | {'pass' if r.get('grader_passed', r.get('passed')) else 'FAIL'} | {r.get('cost_usd')} | {fail[:140]} |")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report", help="the item x arm x trial table of a run")
    r.add_argument("run")
    args = ap.parse_args(argv)
    from evals import run_whole as W
    rows = [row for row in W.load_rows(W.run_path(args.run)) if row.get("items") is not None or row.get("infra_error")]
    for line in table(rows):
        print(line)
    cost = sum(row.get("cost_usd") or 0 for row in rows)
    print(f"\n{len(rows)} trial(s), ${cost:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
