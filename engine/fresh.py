"""A chat works with the brain it was started with, and his main chats stay open for days.

On 22 December one had led a project for fourteen hours and was about to open
eight more chats, while the brain's ``main`` already held repairs and standing
rules of his that it never heard of. So the commands that begin a new stretch
of work (``boot``, ``resume`` after a compaction, ``chats open``) first bring
this copy up to ``main``, run again with the new program, and say what to read
again. ``bin/brain`` calls ``before`` ahead of every command.

A copy in which somebody is changing the brain stays as it is, and so does one
that stands on no branch: a trial has pinned that version.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from . import branches as br
from . import common as c
from . import land

WHEN = ("boot", "resume", "chats open")
FROM = "BRAIN_FROM"   # set for the second run: the commit this copy stood on before
UNTOLD = "brain-updated-from"   # the same, in .git: for the next run when this one is stopped before it could say it
RULES = ".claude/rules/owner.md"
RADAR = "learning/radar/state.json"
PROGRAM = ("bin", "engine", "tests", "contract", "kits", "method", ".claude", "hr", "evals", "site", "docs")
WRITTEN = (".py", ".md", ".js", ".mjs", ".jsx", ".css", ".html")   # new parts somebody writes; settings, locks and pictures are only left over
NOT_NEEDED = ("docs", "evals", "tests", "learning", "site", "hr", "stats")   # a new version starts without them
FETCH_LIMIT = 20      # seconds; without the network the command goes on as it is


def _own_work(root: Path, base: str) -> list[str]:
    """Files changed here, committed or not, that ``main`` did not get this
    way, and new parts in the brain's own folders. What a chat records does not
    count: it lands on ``main`` by itself."""
    new = br._names(br.out(root, "ls-files", "-z", "--others", "--exclude-standard", "--", *PROGRAM))
    names = br._names(br.out(root, "diff", "--name-only", "-z", base, "--")) + \
        [n for n in new if n.endswith(WRITTEN) and "node_modules/" not in n]
    return [n for n in dict.fromkeys(names) if not n.startswith(br.BRAIN_RECORDS)]


def _in_main_by_now(root: Path, new: str) -> bool:
    """What was changed here says the same on ``main`` by now: joined with it, main stays as it is, letter for letter. On 23 December
    a main chat that had repaired the brain itself was held at its old version by a repair that main had had for an hour."""
    if br.out(root, "status", "--porcelain", "--untracked-files=no") or _own_work(root, "HEAD"):
        return False
    joined = br.run(root, "merge-tree", "--write-tree", new, "HEAD")   # an older git without it: as before
    if joined.returncode or not joined.stdout.strip():
        return False
    left = br._names(br.out(root, "diff", "--name-only", "-z", joined.stdout.split()[0], new, "--"))
    return all(n.startswith(br.BRAIN_RECORDS) for n in left)


def _records_landed(root: Path) -> bool:
    """This chat's records are on ``main``: nothing here is lost with this copy."""
    def lacking() -> bool:
        mine = {n: c.read_text(root / n) for n in land._record_files(root)}
        return bool(mine and land._record_changes(root, land.MAIN, mine))
    if not lacking():
        return True
    land.records(root)
    br.run(root, "fetch", "-q", "origin", f"+refs/heads/main:{land.MAIN}", timeout=FETCH_LIMIT)
    return not lacking()


def _make_way(root: Path, base: str) -> dict[str, bytes]:
    """Takes away the record files that come back from ``main``, and what the
    radar has seen; returned, to be put back when this copy cannot move."""
    there = set(br._names(br.out(root, "ls-tree", "-r", "-z", "--name-only", land.MAIN, "--", *br.BRAIN_RECORDS)))
    tracked = set(br._names(br.out(root, "ls-files", "-z", "--", *br.BRAIN_RECORDS)))
    changed = [n for n in br._names(br.out(root, "diff", "--name-only", "-z", "HEAD", "--", *br.BRAIN_RECORDS)) if n in tracked and (root / n).is_file()]
    again = [n for n in land._record_files(root) if n in there and n not in tracked]
    radar = [RADAR] if (root / RADAR).is_file() and br.run(root, "diff", "--quiet", base, "--", RADAR).returncode else []
    was = {n: (root / n).read_bytes() for n in [*changed, *again, *radar]}
    if changed:
        br.run(root, "checkout", "-q", "HEAD", "--", *changed)
    for n in again:
        (root / n).unlink()
    return was


def _put_back(root: Path, was: dict[str, bytes]) -> None:
    for n, data in was.items():
        (root / n).parent.mkdir(parents=True, exist_ok=True)
        (root / n).write_bytes(data)


def _seen_here(root: Path, mine: bytes) -> None:
    """What the radar showed in this chat is not shown again, whatever it has seen elsewhere."""
    try:
        here, now = json.loads(mine), c.read_json(root / RADAR, {}) or {}
        for k, v in here.items():
            t = now.get(k)
            if isinstance(v, dict) and isinstance(t, dict):
                seen = list(dict.fromkeys([*(t.get("seen") or []), *(v.get("seen") or [])]))
                now[k] = {**v, **t, **({"seen": seen} if seen else {})}
            elif t is None:
                now[k] = v
        if now != c.read_json(root / RADAR, {}):
            c.write_json(root / RADAR, now)
    except (ValueError, AttributeError):
        pass  # not readable here: what main has is enough


def _will_not_start(root: Path, new: str, command: str) -> str:
    """What the version at ``new`` says when it cannot run, else "". A chat
    whose brain does not start could not even fetch the repair. It is tried in
    a folder of its own, so this copy never stands on a broken one, not even
    when the command is stopped in the middle."""
    load = ("import importlib, os, sys; sys.path.insert(0, sys.argv[1]); import engine; "  # a later version may name its parts otherwise
            "names = [*getattr(engine, 'MODULES', []), *['fresh'] * os.path.isfile(os.path.join(sys.argv[1], 'engine', 'fresh.py'))]; "
            "[importlib.import_module('engine.' + m) for m in names]")
    with tempfile.TemporaryDirectory(prefix="brain-new-") as d:
        packed = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", new, "--", ".", *(f":(exclude){n}" for n in NOT_NEEDED)],
                                capture_output=True, timeout=120)
        if packed.returncode:
            return c.clip(packed.stderr.decode("utf-8", "replace"), 160) or "git could not read it"
        with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as t:
            t.extractall(d, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
        for words in (["-B", "-c", load, d], [str(Path(d) / "bin" / "brain"), command, "--help"]):
            try:
                r = subprocess.run([sys.executable, *words], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL, cwd=d)
            except (OSError, subprocess.TimeoutExpired) as e:
                return type(e).__name__
            if r.returncode:
                return c.clip((r.stderr.strip().splitlines() or ["no reason given"])[-1], 160)
    return ""


def update(root: Path, command: str = "resume") -> tuple[str, str]:
    """(the commit this copy stood on, "") once it stands on the newest
    ``main``; ("", a note) when it had to stay; ("", "") when nothing is newer."""
    root = Path(root)
    if os.environ.get("BRAIN_HANDS_OFF") == str(root.resolve()):  # set by the tests
        return "", ""
    if not (root / ".git").exists() or not br.has_remote(root) or not br.current_branch(root):
        return "", ""
    if br.run(root, "fetch", "-q", "origin", f"+refs/heads/main:{land.MAIN}", timeout=FETCH_LIMIT).returncode:
        return "", ""
    old, new = br.sha_of(root, "HEAD"), br.sha_of(root, land.MAIN)
    base = br.out(root, "merge-base", old, new) if old and new else ""
    if not base or base == new:
        return "", ""
    stays = f"note: this copy of the brain stays at its version of {br.age(int(br.out(root, 'log', '-1', '--format=%ct', base) or 0))} ago"
    own = _own_work(root, base)
    if own and not _in_main_by_now(root, new):
        return "", (f"{stays}: it has changes of its own ({br._list(own, 3)}). Its main has newer repairs and rules: release yours, "
                    "or take away what is only left over; where main has repaired the same thing (`git diff HEAD origin/main -- <file>` shows it) take main's "
                    "with `git reset --keep origin/main`. Then give this command again")
    if not _records_landed(root):
        return "", f"{stays}: its records could not be landed on main"
    new = br.sha_of(root, land.MAIN)   # landing the records can have moved it
    broken = _will_not_start(root, new, command)
    if broken:
        return "", f"{stays}: the newest one does not start here ({broken})"
    was, mark, moved = _make_way(root, base), br._git_dir(root) / UNTOLD, None
    try:
        mark.write_text(old, encoding="utf-8")
        moved = br.run(root, "reset", "-q", "--keep", new)
    finally:
        if br.sha_of(root, "HEAD") != new:
            mark.unlink(missing_ok=True)
            _put_back(root, was)
    if moved.returncode:
        return "", f"{stays}: {c.clip(moved.stderr, 160) or 'git refused'}"
    if RADAR in was:
        _seen_here(root, was[RADAR])
    up = br.sha_of(root, "@{u}")
    if up and not br.contains(root, up, "HEAD"):  # else every commit of main counts as "not pushed" here
        br.run(root, "branch", "-q", "--unset-upstream")
    return old, ""


def changed(root: Path, old: str) -> list[str]:
    """What a chat that began with ``old`` has to take in: the rules in full,
    because they are short, and the names of the rest."""
    root = Path(root)
    names = [n for n in br._names(br.out(root, "diff", "--name-only", "-z", old, "HEAD", "--", "CLAUDE.md", ".claude", "method"))
             if not n.startswith((".claude/hooks/", ".claude/settings"))]
    out = [f"the brain here was brought up to date ({br.out(root, 'rev-list', '--count', f'{old}..HEAD') or 'some'} commits)"
           + ("" if names else "; nothing you have read of it has changed")]
    if "CLAUDE.md" in names:
        out.append(f"read this again now, it has changed: {root / 'CLAUDE.md'}")
    skills = sorted({n.split("/")[2] for n in names if n.startswith(".claude/skills/")})
    if skills:
        out.append("changed skills, load one again before you go on working by it: " + ", ".join(skills))
    rest = [n for n in names if n not in ("CLAUDE.md", RULES) and not n.startswith(".claude/skills/")]
    if rest:
        out.append("also changed, read again what you work by: " + br._list(rest, 30))
    before, now = ([l[2:] for l in (t or "").splitlines() if l.startswith("- ")] for t in br._cat(root, [f"{old}:{RULES}", f"HEAD:{RULES}"]))
    out += [f"his standing rule, new for you: {l}" for l in now if l not in before]
    out += [f"no longer his rule: {l}" for l in before if l not in now]
    return out


def before(args, words: list[str]) -> list[str]:
    """Lines to print ahead of the command. Does not return when this copy was
    updated: the same command then starts again with the new program."""
    root = Path(c.BRAIN_ROOT)
    old = os.environ.pop(FROM, "")
    if not any(words[:len(w.split())] == w.split() for w in WHEN):
        return []
    mark = br._git_dir(root) / UNTOLD
    old = old or c.read_text(mark).strip()
    if old:
        mark.unlink(missing_ok=True)
        return changed(root, old)
    from . import detect
    if detect.detect(root, getattr(args, "name", None), getattr(args, "project", None))["mode"] == "brain-only":
        return []  # the brain itself is the work here
    old, note = update(root, words[0])
    if not old:
        return [note] if note else []
    sys.stdout.flush()
    try:
        os.execve(sys.executable, [sys.executable, str(root / "bin" / "brain"), *words], {**os.environ, FROM: old})
    except OSError:
        mark.unlink(missing_ok=True)
        return changed(root, old)
