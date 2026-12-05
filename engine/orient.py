"""The continue block: where a long project stands, in one block, at boot.

The overnight long-project runs (RESULTS.md §7-§9) showed the brain paying
about twice plain Claude Code's cost per project on Opus. The extra turns at
the start of every chat went to rediscovering facts a script can read in a
second: which earlier chat branch holds the work, which feature is next, did
the checks pass last time, which files were touched last. This module reads
them once, from the newest saved work (the earlier chat's branch when the
checked-out branch lacks it), so the model can trust the block instead of
re-deriving it from `git log`, the progress notes and a re-read of every file.

It also records check results: ``brain check <id> -- <command>`` runs a
feature's check (or the smoke check), appends the result to the committed
``.brain/checks.jsonl`` and sets that feature's ``passes`` flag in
``.brain/features.json``. A check then runs once per feature, and the next
chat sees the last result without running it again.

Works on any git project, managed by the brain or not. Standard library only.
"""
from __future__ import annotations

import json
import shlex
import subprocess
from pathlib import Path

from . import common as c
from .state import git

FEATURES = ".brain/features.json"
CHECKS = ".brain/checks.jsonl"
PROGRESS = ".brain/PROGRESS.md"
SMOKE_IDS = ("smoke", "all", "suite", "gate")


# ---------------------------------------------------------------- reading
def show(project: Path, ref: str, rel: str) -> str | None:
    """A file's text at a ref ("" ref means the working tree), or None."""
    if not ref:
        try:
            return (Path(project) / rel).read_text(encoding="utf-8")
        except OSError:
            return None
    p = subprocess.run(["git", "-C", str(project), "show", f"{ref}:{rel}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def parse_features(text: str | None) -> list[dict]:
    """features.json as a list of dicts: a list, or {"features": [...]}."""
    if not text:
        return []
    try:
        data = json.loads(text)
    except ValueError:
        return []
    if isinstance(data, dict):
        data = data.get("features", [])
    return [f for f in data if isinstance(f, dict)] if isinstance(data, list) else []


def parse_checks(text: str | None) -> list[dict]:
    out = []
    for line in (text or "").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            out.append(row)
    return out


def source_ref(project: Path, branches: list[str]) -> tuple[str, list[str]]:
    """The ref holding the newest work and the merge commands that bring it in.
    ``branches`` are chat_branches() lines ("origin/x (date, n commit(s) ...)"),
    newest first. Branches already contained in the newest one need no merge."""
    refs = [b.split(" ")[0] for b in branches]
    if not refs:
        return "", []
    newest, merges = refs[0], [refs[0]]
    for r in refs[1:]:
        inside = subprocess.run(["git", "-C", str(project), "merge-base", "--is-ancestor", r, newest],
                                capture_output=True).returncode == 0
        if not inside:
            merges.append(r)
    return newest, merges


def last_touched(project: Path, ref: str, n: int = 6) -> str:
    """Files changed by the newest non-bookkeeping commits at the ref."""
    log = git(project, "log", "-5", "--name-only", "--format=@%h %s", ref or "HEAD")
    files, subject, current = [], "", ""
    for line in log.splitlines():
        if line.startswith("@"):
            current = line[1:]
            continue
        name = line.strip()
        if name and name not in files and not name.startswith(".brain/") and name not in ("DONE.md", "NEEDS_YOU.md", "STATUS.md"):
            files.append(name)
            subject = subject or current  # the newest commit that changed real files, not a check record
    if not files:
        return ""
    more = f" (+{len(files) - n})" if len(files) > n else ""
    return ", ".join(files[:n]) + more + (f" · last commit {c.clip(subject, 70)}" if subject else "")


def _tree(project: Path, ref: str) -> str:
    return git(project, "rev-parse", "--verify", "--quiet", f"{ref or 'HEAD'}^{{tree}}")


def _commit(project: Path, ref: str) -> str:
    return git(project, "rev-parse", "--verify", "--quiet", ref or "HEAD")


def check_line(project: Path, ref: str, checks: list[dict]) -> str:
    """The last smoke or whole-suite check, else the last check of any kind,
    and whether it ran on the code the chat will start from."""
    if not checks:
        return "last check: none recorded (record one with `BRAIN check smoke -- <command>`)"
    smoke = [r for r in checks if str(r.get("id", "")).lower() in SMOKE_IDS]
    r = (smoke or checks)[-1]
    state = "PASS" if r.get("exit") == 0 else f"FAIL (exit {r.get('exit')})"
    line = f"last check: {r.get('id')} `{c.clip(str(r.get('command', '')), 90)}` {state} at {str(r.get('at', ''))[:16]}"
    commit = str(r.get("commit") or "")
    if commit:
        line += f" on {commit[:7]}"
        # The check commits its own record, so the tip is one bookkeeping commit
        # past it: compare the non-bookkeeping files instead of the commit.
        changed = git(project, "diff", "--name-only", commit, ref or "HEAD")
        code = [f for f in changed.splitlines() if f and not f.startswith(".brain/") and f not in ("DONE.md", "STATUS.md", "NEEDS_YOU.md")]
        if not code and git(project, "cat-file", "-t", commit):
            line += " = the code you start from" + ("; no need to re-run it before starting" if r.get("exit") == 0 else "; fix this first")
        elif git(project, "cat-file", "-t", commit):
            line += f"; {len(code)} file(s) changed since, re-run it once"
    return line


def restore(project: Path, branches: list[str] | None = None, fetch: bool = True) -> list[str]:
    """Merge the earlier chats' branches into the checked-out branch, so the
    chat starts from the newest work in the same call that orients it. Only
    on a clean working tree, never forced; a conflict is aborted and said."""
    from .state import chat_branches
    project = Path(project)
    if branches is None:
        branches = chat_branches(project, fetch=fetch)
    _, merges = source_ref(project, branches)
    if not merges:
        return []
    # New untracked files (a request note the chat wrote first, e26) do not
    # block: git itself refuses, before touching anything, a merge that would
    # overwrite one. Changed tracked files do, since aborting a conflicted
    # merge over them could lose them.
    changed = [l for l in git(project, "status", "--porcelain").splitlines() if l.strip() and not l.startswith("??")]
    if changed:
        return [f"not restored: uncommitted changes in {project.name}; commit them, then merge {', '.join(merges)}"]
    out = []
    for m in merges:
        p = subprocess.run(["git", "-C", str(project), "merge", "--no-edit", m], capture_output=True, text=True)
        if p.returncode == 0:
            out.append(f"restored: merged {m} into {git(project, 'rev-parse', '--abbrev-ref', 'HEAD') or 'HEAD'}")
        else:
            subprocess.run(["git", "-C", str(project), "merge", "--abort"], capture_output=True)
            out.append(f"NOT restored: merging {m} conflicts; merge it by hand: `git -C {shlex.quote(str(project))} merge {m}`")
    return out


def file_list(project: Path, n: int = 14) -> str:
    """Tracked project files with their line counts, so no `ls` is needed."""
    names = [f for f in git(project, "ls-files").splitlines()
             if f and not f.startswith(".brain/") and not f.startswith(".") and "node_modules/" not in f]
    if not names:
        return ""
    parts = []
    for f in names[:n]:
        try:
            lines = (Path(project) / f).read_bytes().count(b"\n")
            parts.append(f"{f}({lines})")
        except OSError:
            parts.append(f)
    return " ".join(parts) + (f" +{len(names) - n} more" if len(names) > n else "")


DONE_RE = r"^\s*[-*]?\s*\**([A-Za-z]+\d+)\**\s*[:\-]\s*(not done|done)\b"


def done_summary(text: str | None) -> str:
    """A DONE.md of `R1: done` / `R2: not done` lines, in one line."""
    import re
    done, todo = [], []
    for line in (text or "").splitlines():
        m = re.match(DONE_RE, line, re.I)
        if m:
            (todo if m.group(2).lower().startswith("not") else done).append(m.group(1))
    if not (done or todo):
        return ""
    out = f"DONE.md: {len(done)} done ({_span(done)})"
    return out + (f", not done: {', '.join(todo[:8])}" if todo else ", none marked not done")


def _span(ids: list[str]) -> str:
    return f"{ids[0]}-{ids[-1]}" if len(ids) > 2 else ", ".join(ids)


def check_tools(project: Path) -> str:
    """Check scripts kept in the repo and, for web work, how a browser check
    runs here, so a chat need not hunt for chrome or playwright again."""
    names = [f for f in git(project, "ls-files").splitlines()
             if f and not f.startswith(".brain/") and ("test" in f.lower() or "check" in f.lower()) and not f.endswith(".md")]
    parts = []
    if names:
        parts.append("kept checks: " + ", ".join(names[:5]) + (f" +{len(names) - 5}" if len(names) > 5 else ""))
    web = any(f.endswith(".html") for f in git(project, "ls-files").splitlines())
    if web:
        where = playwright_dir()
        if where is not None:
            prefix = f"NODE_PATH={where} " if where else ""
            parts.append(f"browser check: `{prefix}node <script>` with require('playwright'), chromium.launch(), "
                         "page.goto a `python3 -m http.server` URL")
    return " · ".join(parts)


PLAYWRIGHT_DIRS = ("/usr/local/lib/node_modules_global", "/opt/node-tools/node_modules", "/usr/local/lib/node_modules",
                   "/usr/lib/node_modules")


def playwright_dir() -> str | None:
    """"" when `require('playwright')` already works here, the node_modules
    folder that holds it when NODE_PATH must name it, None when absent. Trial
    and hook shells often lack the NODE_PATH an interactive shell has, and the
    e23 traces show chats hunting for it every time."""
    import os
    try:
        if subprocess.run(["node", "-e", "require.resolve('playwright')"], capture_output=True, timeout=10).returncode == 0:
            return ""
    except (OSError, subprocess.SubprocessError):
        return None
    cands = [d for d in os.environ.get("NODE_PATH", "").split(os.pathsep) if d]
    try:
        cands.append(subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=10).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    for d in [*cands, *PLAYWRIGHT_DIRS]:
        if d and (Path(d) / "playwright" / "package.json").is_file():
            return d
    return None


def orient_lines(project: Path, branches: list[str] | None = None, fetch: bool = True) -> list[str]:
    """The continue block for one project: at most eight lines, or [] when the
    project holds no features, checks or chat branches (nothing to continue)."""
    from .state import chat_branches
    project = Path(project)
    if branches is None:
        branches = chat_branches(project, fetch=fetch)
    ref, merges = source_ref(project, branches)
    features = parse_features(show(project, ref, FEATURES))
    checks = parse_checks(show(project, ref, CHECKS))
    progress = show(project, ref, PROGRESS)
    done_md = done_summary(show(project, ref, "DONE.md"))
    if not (features or checks or merges or progress or done_md):
        return []
    current = git(project, "rev-parse", "--abbrev-ref", "HEAD") or "HEAD"
    p = shlex.quote(str(project))
    out = [f"continue {project.name} (on {current}; trust this block, do not re-derive it from git log, notes or a re-read of every file):"]
    for m in merges:
        out.append(f"  1. bring in the earlier chat's work first: `git -C {p} merge --no-edit {m}`")
    where = f" at {ref}" if ref else ""
    if features:
        done = [f for f in features if f.get("passes") is True]
        todo = [f for f in features if f.get("passes") is not True]
        line = f"  features{where}: {len(done)}/{len(features)} pass"
        if todo:
            f = todo[0]
            line += f" · next failing: {f.get('id')} {c.clip(str(f.get('description', '')), 110)}"
            if f.get("check"):
                line += f" · check: {c.clip(str(f['check']), 90)}"
            if len(todo) > 1:
                line += f" · then {', '.join(str(x.get('id')) for x in todo[1:6])}"
        else:
            line += " · all pass: only the new request's features remain"
        out.append(line)
    elif not done_md:
        out.append(f"  features{where}: no {FEATURES} yet")
    if done_md:
        out.append(f"  {done_md}")
    if checks or features:
        out.append("  " + check_line(project, ref, checks))
    tools = check_tools(project) if not ref else ""
    if tools:
        out.append("  " + tools)
    dirty = git(project, "status", "--porcelain")
    out.append(f"  working tree: {'uncommitted changes' if dirty else 'clean'} on {current}; nothing else to verify before you start")
    if not ref:
        files = file_list(project)
        if files:
            out.append(f"  files (lines): {files}")
    touched = last_touched(project, ref)
    if touched:
        out.append(f"  last touched{where}: {touched}")
    if progress:
        tail = [l.strip() for l in progress.splitlines() if l.strip() and not l.startswith("#")]
        if tail:
            out.append("  progress: " + c.clip(tail[-1], 200))
    return [c.clip(l, 400) for l in out]


# ---------------------------------------------------------------- recording
def record_check(project: Path, check_id: str, command: str, result: dict, commit: bool = True) -> str:
    """Append the result to .brain/checks.jsonl, set the feature's passes flag,
    and commit both (only those files). Returns a one-line note."""
    project = Path(project)
    head = _commit(project, "")
    dirty = [l[3:] for l in git(project, "status", "--porcelain").splitlines()
             if l.strip() and not l[3:].startswith(".brain/") and l[3:] not in ("DONE.md",)]
    row = {"at": c.now_iso(), "id": check_id, "command": command, "exit": result["exit"],
           "seconds": round(result.get("seconds", 0), 1), "commit": head if not dirty else None,
           "dirty": bool(dirty), "summary": c.clip(" | ".join(result.get("shown", [])[-2:]), 200)}
    c.append_jsonl(project / CHECKS, row)
    note = ""
    feats_path = project / FEATURES
    if feats_path.is_file() and check_id.lower() not in SMOKE_IDS:
        try:
            data = json.loads(feats_path.read_text(encoding="utf-8"))
        except ValueError:
            data = None
        items = data.get("features", []) if isinstance(data, dict) else data
        hit = [f for f in (items or []) if isinstance(f, dict) and str(f.get("id")) == check_id]
        if hit:
            hit[0]["passes"] = result["exit"] == 0
            feats_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            note = f"; {check_id} passes = {str(hit[0]['passes']).lower()} in {FEATURES}"
        else:
            note = f"; no feature {check_id} in {FEATURES}"
    if dirty:
        note += "; ran on uncommitted changes, so the next chat will re-run it (commit first to avoid that)"
    if commit and (project / ".git").exists():
        paths = [p for p in (CHECKS, FEATURES) if (project / p).exists()]
        subprocess.run(["git", "-C", str(project), "add", "--", *paths], capture_output=True)
        subprocess.run(["git", "-C", str(project), "commit", "-q", "-m", f"check {check_id}: exit {result['exit']}", "--", *paths],
                       capture_output=True)
    return note


def check_project(explicit: str | None = None) -> Path | None:
    """The project a check belongs to: --project, BRAIN_PROJECT, the repository
    around the current folder, never the brain itself. From inside the brain
    (a two-repository chat starts there) it is the project beside the brain,
    so a check is never recorded in the brain's repository."""
    import os
    cand = explicit or os.environ.get("BRAIN_PROJECT")
    if cand and cand not in c.NO_PROJECT:
        return Path(cand).expanduser().resolve()
    cur = Path.cwd().resolve()
    found = next((p for p in (cur, *cur.parents) if (p / ".git").exists()), None)
    brain = Path(c.BRAIN_ROOT).resolve()
    if found is not None and found != brain:
        return found
    managed = c.resolve_project(None)
    if managed is not None and managed.resolve() != brain:
        return managed
    from .detect import detect
    d = detect()
    return Path(d["project"]) if d.get("project") and d.get("mode") not in ("choose",) else None


def cmd_check(args) -> int:
    from .gate import run_filtered, print_digest
    parts = list(args.cmd)
    # Options typed after the id land in the remainder (`check F1 --project P -- cmd`):
    # take them out, or they would become part of the command.
    while parts and parts[0] != "--" and parts[0] in ("--project", "--tail", "--timeout", "--no-commit"):
        opt = parts.pop(0)
        if opt == "--no-commit":
            args.no_commit = True
        elif parts:
            val = parts.pop(0)
            if opt == "--project":
                args.project = val
            else:
                setattr(args, opt[2:], int(val) if opt == "--tail" else float(val))
    if parts and parts[0] == "--":
        parts = parts[1:]
    if not parts:
        print("usage: brain check <feature-id|smoke> -- <command>")
        return 2
    command = parts[0] if len(parts) == 1 else shlex.join(parts)
    project = check_project(args.project)
    if project is None:
        print("brain check: run it inside the project, or pass --project")
        return 2
    managed = project if c.is_managed(project) else None
    cur = Path.cwd().resolve()
    where = cur if project.resolve() in (cur, *cur.parents) else project
    r = run_filtered(command, where, managed, args.tail, args.timeout)
    print_digest(command, r)
    print("recorded in .brain/checks.jsonl" + record_check(project, args.id, command, r, commit=not args.no_commit))
    return r["exit"]


def register(sub) -> None:
    p = sub.add_parser("check", help="run a feature's check (or the smoke check) once and record the result for the next chat")
    p.add_argument("id", help="the feature id in .brain/features.json, or 'smoke' for the whole suite")
    p.add_argument("--project", help="project path (default: the repository you are in)")
    p.add_argument("--tail", type=int, default=6)
    p.add_argument("--timeout", type=float, default=None)
    p.add_argument("--no-commit", action="store_true", help="record without committing")
    p.add_argument("cmd", nargs="...")
    p.set_defaults(func=cmd_check)
