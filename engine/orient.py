"""The continue block: where a long project stands, in one block, at boot.

The overnight long-project runs (RESULTS.md §7-§9) showed the brain paying
about twice plain Claude Code's cost per project on Opus. The extra turns at
the start of every chat went to rediscovering facts a script can read in a
second: which feature is next, did the checks pass last time, which files were
touched last. This module reads them once from the checked-out branch, after
``branches.restore`` has brought the main chat's work into it. It never reads
another branch: a helper's feature list once stood in for the project's own.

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


LIST_BEHIND = 20  # commits; below it, the list of features is simply the one in use


def list_behind(project: Path) -> int:
    """How many commits of work came after the list of features was last
    changed, 0 when they are few. In a real project 17 of 38 stood as failing
    208 commits after they had been built, released and shown to him."""
    last = git(project, "log", "-1", "--format=%H", "--", FEATURES)
    n = int(git(project, "rev-list", "--count", "--no-merges", f"{last}..HEAD", "--", ":(top)", ":(top,exclude).brain", ":(top,exclude)STATUS.md", ":(top,exclude)NEEDS_YOU.md") or 0) if last else 0
    return n if n >= LIST_BEHIND else 0


def check_line(project: Path, ref: str, checks: list[dict]) -> str:
    """Whether the code the chat starts from is proven. The gates say it when
    they have run on this very code, by a release or by hand; else the last
    smoke or whole-suite check, or the last check of any kind, and what the
    gates still miss."""
    from .gate import proof
    green, open_ = proof(project, ref or "HEAD")
    if green and not open_:
        return ("last check: " + ", ".join(str(g.get("id")) for g, _ in green) + f" green at {max(str(r.get('at')) for _, r in green)[:16]} on the code you start from; "
                "no need to re-run it before starting")
    missing = "; " + "; ".join(why.split("\n")[0] for _, why in open_[:3]) if open_ and any(g.get("source") != "project check" for g, _ in open_) else ""
    return _last_check(project, ref, checks) + missing


def _last_check(project: Path, ref: str, checks: list[dict]) -> str:
    if not checks:
        return "last check: none recorded (record one with `BRAIN check smoke -- <command>`)"
    smoke = [r for r in checks if str(r.get("id", "")).lower() in SMOKE_IDS]
    r = (smoke or checks)[-1]
    state = "PASS" if r.get("exit") == 0 else f"FAIL (exit {r.get('exit')})"
    line = f"last check: {r.get('id')} `{c.clip(str(r.get('command', '')), 90)}` {state} at {str(r.get('at', ''))[:16]}"
    commit, files = str(r.get("commit") or ""), str(r.get("files") or "")
    if files:  # it ran before the commit: the code is the same when exactly those files were committed
        from .gate import work_id
        same = files == work_id(project, ref or "HEAD")
        line += (" = the code you start from" + ("; no need to re-run it before starting" if r.get("exit") == 0 else "; fix this first")) if same \
            else "; the code has changed since, re-run it once"
    elif r.get("changed"):
        line += "; files changed while it ran, so it proves nothing: run it again"
    elif commit:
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


SMALL = 40  # files; above this a list of names says little


def orient_lines(project: Path) -> list[tuple[int, str]]:
    """The continue block for one project as (rank, line), read from the
    checked-out files; [] when there is nothing to continue. Rank 1 lines
    survive a tight byte budget longest."""
    project = Path(project)
    features = parse_features(show(project, "", FEATURES))
    checks = parse_checks(show(project, "", CHECKS))
    progress = show(project, "", PROGRESS)
    done_md = done_summary(show(project, "", "DONE.md"))
    if not (features or checks or progress or done_md):
        return []
    out: list[tuple[int, str]] = []
    if features:
        todo = [f for f in features if f.get("passes") is not True]
        line = f"features: {len(features) - len(todo)}/{len(features)} pass"
        if todo:
            f = todo[0]
            behind = list_behind(project)
            line += f" (this list is {behind} commits behind the code: run a feature's check before you build it)" if behind else ""
            line += f" · next failing: {f.get('id')} {c.clip(str(f.get('description', '')), 110)}"
            if f.get("check"):
                line += f" · check: {c.clip(str(f['check']), 90)}"
            if len(todo) > 1:
                line += f" · then {', '.join(str(x.get('id')) for x in todo[1:6])}"
        else:
            line += " · all pass: only the new request's features remain"
        out.append((1, line))
    if done_md:
        out.append((1, done_md))
    if checks or features:
        out.append((1, check_line(project, "", checks)))
    from . import branches as br
    dirty = [f for _, f in br.changed(project)]
    here = br.current_branch(project) or "no branch"
    out.append((2, f"working tree: {'clean' if not dirty else 'uncommitted: ' + ', '.join(dirty[:4]) + (f' (+{len(dirty) - 4})' if len(dirty) > 4 else '')} on {here}"))
    tools = check_tools(project)
    if tools:
        out.append((3, tools))
    names = git(project, "ls-files").splitlines()
    files = file_list(project) if len(names) <= SMALL else ""
    if files:
        out.append((3, f"files (lines): {files}"))
    touched = last_touched(project, "")
    if touched:
        out.append((3, f"last touched: {touched}"))
    if progress:
        tail = [l.strip() for l in progress.splitlines() if l.strip() and not l.startswith("#")]
        if tail:
            out.append((2, "progress: " + c.clip(tail[-1], 240)))
    return [(r, c.clip(l, 400)) for r, l in out]


# ---------------------------------------------------------------- recording
def record_check(project: Path, check_id: str, command: str, result: dict, commit: bool = True, cwd: str = "", tree: str = "") -> str:
    """Append the result to .brain/checks.jsonl, set the feature's passes flag,
    and commit both (only those files). Returns a one-line note. ``cwd`` is
    where it ran, "." for the project's own folder: a release counts such a
    run of a gate's command as that gate's. ``tree``: ``gate.folder_tree`` from
    before it ran. It says which code was tested: a commit made while a check
    ran in the background once went out as green."""
    from . import branches as br
    from .gate import folder_id, record_test, rewritten, work_id
    project = Path(project)
    changed, is_record = rewritten(project, tree) if tree else [], record_test(project)
    # The project's own tools and its manifest lie in .brain/ too, and they are work: a check must not prove a commit without them.
    dirty = bool(changed) or any(not is_record(f) and f != "DONE.md" for _, f in br.changed(project))
    row = {"at": c.now_iso(), "id": check_id, "command": command, "exit": result["exit"],
           "seconds": round(result.get("seconds", 0), 1), "commit": None if dirty else _commit(project, ""),
           "dirty": dirty, "summary": c.clip(" | ".join(result.get("shown", [])[-2:]), 200), **({"cwd": cwd} if cwd else {})}
    if changed:
        row["changed"] = changed[:8]
    elif dirty and tree:
        row["files"] = work_id(project, tree)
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
            hit[0]["passes"] = result["exit"] == 0 and not changed
            feats_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            note = f"; {check_id} passes = {str(hit[0]['passes']).lower()} in {FEATURES}"
        else:
            note = f"; no feature {check_id} in {FEATURES}"
    if changed:
        note += (f"; {c.clip(', '.join(changed), 160)} changed while it ran, so it proves neither version: run it again. "
                 "If the check writes that itself, its folder belongs in `paths.evidence` of .brain/project.json")
    elif dirty:
        note += "; commit exactly these files and it counts for that commit" if row.get("files") and row["files"] == folder_id(project) else \
            "; ran on uncommitted changes, so the next chat will re-run it (commit first to avoid that)"
    if commit and (project / ".git").exists() and not br.under_way(project):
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
    from .gate import checking, folder_tree, run_filtered, print_digest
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
    with checking(project):
        tree = folder_tree(project)
        r = run_filtered(command, where, managed, args.tail, args.timeout)
        print_digest(command, r)
        print("recorded in .brain/checks.jsonl" + record_check(project, args.id, command, r, commit=not args.no_commit, tree=tree,
                                                               cwd="." if where.resolve() == project.resolve() else str(where)))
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
