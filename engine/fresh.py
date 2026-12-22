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

import os
import sys
from pathlib import Path

from . import branches as br
from . import common as c
from . import land

WHEN = ("boot", "resume", "chats open")
FROM = "BRAIN_FROM"   # set for the second run: the commit this copy stood on before
RULES = ".claude/rules/owner.md"
FETCH_LIMIT = 20      # seconds; without the network the command goes on as it is


def _own_work(root: Path, base: str) -> list[str]:
    """Files changed here, committed or not, that ``main`` did not get this
    way. What a chat records does not count: it lands on ``main`` by itself."""
    return [n for n in br._names(br.out(root, "diff", "--name-only", "-z", base, "--")) if not n.startswith(br.BRAIN_RECORDS)]


def _records_landed(root: Path) -> bool:
    """This chat's records are on ``main``, and nothing here stands in the way
    of the same files coming back from there."""
    def lacking() -> bool:
        mine = {n: c.read_text(root / n) for n in land._record_files(root)}
        return bool(mine and land._record_changes(root, land.MAIN, mine))
    if lacking():
        land.records(root)
        br.run(root, "fetch", "-q", "origin", f"+refs/heads/main:{land.MAIN}", timeout=FETCH_LIMIT)
        if lacking():
            return False
    there = set(br._names(br.out(root, "ls-tree", "-r", "-z", "--name-only", land.MAIN, "--", *br.BRAIN_RECORDS)))
    tracked = set(br._names(br.out(root, "ls-files", "-z", "--", *br.BRAIN_RECORDS)))
    changed = [n for n in br._names(br.out(root, "diff", "--name-only", "-z", "HEAD", "--", *br.BRAIN_RECORDS)) if n in tracked]
    if changed:
        br.run(root, "checkout", "-q", "HEAD", "--", *changed)
    for n in land._record_files(root):
        if n in there and n not in tracked:
            (root / n).unlink(missing_ok=True)
    return True


def update(root: Path) -> tuple[str, str]:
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
    if own:
        return "", f"{stays}: it has changes of its own ({br._list(own, 3)}). Newer ones are on its main"
    if not _records_landed(root):
        return "", f"{stays}: its records could not be landed on main"
    moved = br.run(root, "reset", "-q", "--keep", land.MAIN)
    if moved.returncode:
        return "", f"{stays}: {c.clip(moved.stderr, 160)}"
    up = br.sha_of(root, "@{u}")
    if up and not br.contains(root, up, "HEAD"):  # else every commit of main counts as "not pushed" here
        br.run(root, "branch", "-q", "--unset-upstream")
    return old, ""


def changed(root: Path, old: str) -> list[str]:
    """What a chat that began with ``old`` has to take in: the rules in full,
    because they are short, and the names of the rest."""
    root = Path(root)
    names = br._names(br.out(root, "diff", "--name-only", "-z", old, "HEAD", "--", "CLAUDE.md", ".claude"))
    out = [f"the brain here was brought up to date ({br.out(root, 'rev-list', '--count', f'{old}..HEAD') or 'some'} commits)"
           + ("" if names else "; nothing you have read of it has changed")]
    if "CLAUDE.md" in names:
        out.append(f"read this again now, it has changed: {root / 'CLAUDE.md'}")
    skills = sorted({n.split("/")[2] for n in names if n.startswith(".claude/skills/")})
    if skills:
        out.append("changed skills, load one again before you go on working by it: " + ", ".join(skills))
    before, now = ([l[2:] for l in (t or "").splitlines() if l.startswith("- ")] for t in br._cat(root, [f"{old}:{RULES}", f"HEAD:{RULES}"]))
    out += [f"his standing rule, new for you: {l}" for l in now if l not in before]
    out += [f"no longer his rule: {l}" for l in before if l not in now]
    return out


def before(args, words: list[str]) -> list[str]:
    """Lines to print ahead of the command. Does not return when this copy was
    updated: the same command then starts again with the new program."""
    root = Path(c.BRAIN_ROOT)
    old = os.environ.pop(FROM, "")
    if old:
        return changed(root, old)
    if not any(words[:len(w.split())] == w.split() for w in WHEN):
        return []
    from . import detect
    if detect.detect(root, getattr(args, "name", None), getattr(args, "project", None))["mode"] == "brain-only":
        return []  # the brain itself is the work here
    old, note = update(root)
    if not old:
        return [note] if note else []
    sys.stdout.flush()
    try:
        os.execve(sys.executable, [sys.executable, str(root / "bin" / "brain"), *words], {**os.environ, FROM: old})
    except OSError:
        return changed(root, old)
