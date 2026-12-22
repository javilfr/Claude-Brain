"""Which branch holds what, answered from git, and bringing the right one back.

A long project is worked on by several chats at once: one main chat that
decides and merges, and auxiliary chats on branches of their own. A new chat
that says "Continue" must pick up the main chat's work, all of it, and nothing
else. The first version merged the three newest branches it could find. On the
owner's projects that pulled in other chats' half-finished work, and in one
project it would have taken three finished helpers and left the main chat's
branch out (audit of 22 Dec 2026).

What this module knows:

- a **line of work** is one main chat's branch, known by the state file it
  writes (``.brain/STATE.md``: newest ``updated``, and since 0.12 the
  ``branch`` it was written on) or by the snapshots it saves
  (``brain/wip/<session>``: only chats that have the brain make them);
- a branch whose changes are already in this one by content (squashed or
  picked, whatever the commit ids say) is merged, and a branch that differs
  only in bookkeeping files holds no work;
- unsaved work is the difference between a snapshot and **the commit it was
  taken on**, never between a snapshot and today's branch: that comparison
  once offered to put 86 files back to five days earlier.

Standard library only. Nothing here pushes to a real branch or forces.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from . import common as c

WIP_PREFIX = "brain/wip/"
MARK = "brain: work-in-progress snapshot"
STATE = ".brain/STATE.md"
CHATS = ".brain/chats"
WALK = 150          # snapshots read from one old-style side branch
RECENT_MINUTES = 30  # a line saved this recently may still have its chat running


# ---------------------------------------------------------------- git
def run(project: Path, *args: str, timeout: float = 60, env: dict | None = None, text_in: str | None = None) -> subprocess.CompletedProcess:
    """One git command. A timeout or a missing git gives a failed result (124,
    127), never an exception and never an empty success."""
    cmd = ["git", "-C", str(project), *args]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout, env=env, input=text_in)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", f"git {args[0]} took longer than {timeout:g} s")
    except OSError as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


def out(project: Path, *args: str, timeout: float = 60) -> str:
    """Output of a git command, or "" when it failed."""
    r = run(project, *args, timeout=timeout)
    return r.stdout.rstrip() if r.returncode == 0 else ""


def identity_env(project: Path) -> dict:
    """The environment for a commit: a fresh container may have no identity,
    and saved work must not be lost for that."""
    env = dict(os.environ)
    if not out(project, "config", "user.email"):
        for k in ("GIT_AUTHOR", "GIT_COMMITTER"):
            env.setdefault(f"{k}_NAME", "Claude Brain")
            env.setdefault(f"{k}_EMAIL", "brain@localhost")
    return env


def has_remote(project: Path) -> bool:
    return "origin" in out(project, "remote").split()


def sha_of(project: Path, ref: str) -> str:
    return out(project, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")


def contains(project: Path, whole: str, part: str) -> bool:
    """True when commit ``part`` is in the history of ``whole``."""
    return bool(whole and part) and run(project, "merge-base", "--is-ancestor", part, whole).returncode == 0


def current_branch(project: Path) -> str:
    return out(project, "symbolic-ref", "--short", "--quiet", "HEAD")


HALF_DONE = {"MERGE_HEAD": "a merge", "CHERRY_PICK_HEAD": "a cherry-pick", "REVERT_HEAD": "a revert", "rebase-apply/applying": "a patch series"}


def _git_dir(project: Path) -> Path:
    return Path(out(project, "rev-parse", "--absolute-git-dir") or "/nowhere")


def rebasing(project: Path) -> bool:
    folder = _git_dir(project)
    return (folder / "rebase-merge").exists() or (folder / "rebase-apply/rebasing").exists()


def under_way(project: Path) -> str:
    """The git operation that stands half done in this folder, or "". A commit
    of the brain in between would end it: after a revert with a conflict, git
    then knows of nothing to go on with or to take back.

    Not a rebase: it goes on only while no file is changed, so there what the
    brain has written must be committed. Nor the list git keeps of a series
    that somebody ended with `git commit`: nothing of it is open any more."""
    folder = _git_dir(project)
    return "" if rebasing(project) else next((words for name, words in HALF_DONE.items() if (folder / name).exists()), "")


def no_branch(project: Path) -> str:
    """Why nothing can be pushed from a folder that stands on no branch."""
    return "a rebase is half done here: finish it or end it, `git status` says how" if rebasing(project) else \
        "no branch is checked out here (detached HEAD): `git switch -c claude/<short name>`"


def fetch(project: Path, timeout: float = 120) -> str:
    """Bring every branch of the remote up to date; "" or one line saying why not.

    A cloud clone is cut off after 50 commits. A branch merged before that
    looks open then, and one command put a deleted app back from such a
    branch. So the first call completes the history: all commits and folder
    lists, but the contents of old files only when something reads them. On a
    history of 1 GB that takes 3 seconds; the plain fetch took 45."""
    if not has_remote(project):
        return ""
    every = ("-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")
    if out(project, "rev-parse", "--is-shallow-repository") == "true" and \
            run(project, "fetch", "--unshallow", "--filter=blob:none", *every, timeout=300).returncode == 0:
        return ""
    r = run(project, "fetch", *every, timeout=timeout)
    return "" if r.returncode == 0 else "could not reach the remote: " + c.clip(r.stderr, 120)


def bring(project: Path, commits: list[str], paths: list[str]) -> None:
    """Fetch what these commits hold at these paths, in one request. Without
    it git asks the remote for each missing file on its own, a third of a
    second each."""
    if not commits or not paths or out(project, "config", "--get", "remote.origin.promisor") != "true":
        return
    asked = "\n".join([*dict.fromkeys(commits), "--", *dict.fromkeys(paths)]) + "\n"
    rows = run(project, "rev-list", "--objects", "--missing=print", "--no-walk", "--sparse", "--stdin", text_in=asked).stdout
    ids = "".join(x[1:] + "\n" for x in rows.splitlines() if x.startswith("?"))
    if ids:
        run(project, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "origin", "--no-tags", "--no-write-fetch-head",
            "--recurse-submodules=no", "--filter=blob:none", "--stdin", text_in=ids, timeout=120)


def related(project: Path, a: str, b: str) -> bool:
    """True when the two commits share history, completed first when it is cut off."""
    if not out(project, "merge-base", a, b) and out(project, "rev-parse", "--is-shallow-repository") == "true":
        fetch(project)
    return bool(out(project, "merge-base", a, b))


def changed(project: Path) -> list[tuple[str, str]]:
    """(code, path) of every uncommitted change. A rename gives both paths, so
    a file moved out of .brain/ still counts as work."""
    r = run(project, "status", "--porcelain", "-z", "--untracked-files=all")
    rows, parts = [], r.stdout.split("\0")
    i = 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:]
        rows.append((code, path))
        if code[0] in "RC" and i < len(parts):
            rows.append((code, parts[i]))
            i += 1
    return rows


# ---------------------------------------------------------------- what counts as work
def is_bookkeeping(path: str) -> bool:
    """Contract files that record the work but are not the work. The manifest
    and the project's own tools are excluded: changing a gate command or a
    project tool changes what "green" means, so it must not ride along as
    bookkeeping."""
    path = path.strip().strip('"')
    if path == ".brain/project.json" or path.startswith(".brain/ext/"):
        return False
    return path.startswith(".brain/") or path in ("STATUS.md", "NEEDS_YOU.md")


BRAIN_RECORDS = ("learning/inbox/", "learning/radar/")  # in the brain's own repository


def main_branch(project: Path) -> str:
    """Where finished work goes when no manifest says it: main when the
    remote has one, else the branch the remote opens with, else main."""
    if sha_of(project, "refs/remotes/origin/main"):
        return "main"
    name = out(project, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD").removeprefix("origin/")
    return name if name and not name.startswith(("claude/", "brain/")) and sha_of(project, f"refs/remotes/origin/{name}") else "main"


def is_brain(project: Path) -> bool:
    return (Path(project) / "bin" / "brain").is_file() and (Path(project) / "engine" / "branches.py").is_file()


# Union: every line of both sides is right. Newer: one position, the later one wins.
UNION = re.compile(r"^(\.brain/(DECISIONS|PROGRESS|REQUESTS)\.md|\.brain/.*\.jsonl|NEEDS_YOU\.md)$")


def _names(text: str) -> list[str]:
    return [n for n in text.split("\0") if n]


# ---------------------------------------------------------------- comparing
@dataclass
class Diff:
    """What merging a branch would bring in. ``kind``: merged (nothing),
    records (bookkeeping only) or work."""
    kind: str = "merged"
    files: list[str] = field(default_factory=list)   # work files only
    commits: int = 0
    conflicts: list[str] = field(default_factory=list)


def compare(project: Path, base: str, ref: str, exact: bool = True) -> Diff:
    """What ``ref`` would change in ``base``, by content. ``exact`` tries the
    merge, which also names the conflicts. Without it one file that only the
    branch changed is enough to call it work: many branches are looked at
    this way in a moment, since only file names are compared."""
    def names(a: str, b: str) -> set[str]:
        return set(_names(out(project, "diff", "--name-only", "-z", "--no-renames", a, b)))

    brain = is_brain(project)

    def work(files) -> list[str]:
        return sorted(f for f in files if not is_bookkeeping(f) and not (brain and f.startswith(BRAIN_RECORDS)))

    if not base:
        files = _names(out(project, "ls-tree", "-r", "-z", "--name-only", ref))
        return Diff("work" if work(files) else ("records" if files else "merged"), work(files), int(out(project, "rev-list", "--count", ref) or 0))
    if contains(project, base, ref):
        return Diff()
    n = int(out(project, "rev-list", "--count", f"{base}..{ref}") or 0)
    shared = out(project, "merge-base", "--all", base, ref).split()  # several: each merged the other before, only a merge can tell
    files, conflicts = names(base, ref), []
    if shared:
        files &= set().union(*(names(mb, ref) for mb in shared))
        if exact or len(shared) > 1 or (work(files) and not set(work(files)) - names(shared[0], base)):
            r = run(project, "merge-tree", "--write-tree", "--name-only", "-z", "--no-messages", base, ref, timeout=60)
            parts = r.stdout.split("\0")
            if r.returncode in (0, 1) and re.fullmatch(r"[0-9a-f]{40,64}", parts[0].strip()):  # else an older git: the names have to do
                conflicts = _names("\0".join(parts[1:]))
                files = names(f"{base}^{{tree}}", parts[0].strip()) | set(conflicts)
    if not files:
        return Diff("merged", [], n)
    return Diff("work" if work(files) else "records", work(files), n, sorted(conflicts))


def lacks(project: Path, base: str, ref: str) -> bool:
    """True when ``ref`` holds work that ``base`` never had."""
    return compare(project, base, ref, exact=False).kind == "work" and not taken_in(project, base, ref)


def taken_in(project: Path, base: str, ref: str, files: list[str] | None = None) -> bool:
    """True when every work file of ``ref`` stood in ``base`` exactly like that
    at some time since the two parted: it was squashed in by hand and main
    changed the same file again. A merge calls that a conflict, although
    nothing is missing."""
    files, start = compare(project, base, ref).files if files is None else files, out(project, "merge-base", base, ref)
    if not files or not start:
        return False
    raw = _names(out(project, "log", "--raw", "-z", "--no-abbrev", "--no-renames", "--format=", f"{start}..{base}", "--", *files))
    was, there = {(row.split()[3], path) for row, path in zip(raw[::2], raw[1::2])}, _blobs(project, ref)
    return all((there.get(f, "0" * 40), f) in was for f in files)


# ---------------------------------------------------------------- lines of work
@dataclass
class Line:
    """One main chat's work: the commit to bring in, and unsaved changes on top."""
    name: str                 # the branch it was made on ("" when unknown)
    ref: str                  # what to merge
    sha: str
    when: int = 0             # newest sign of life, unix time
    source: str = ""          # "state file", "saved snapshot", "only open branch"
    snapshot: str = ""        # commit whose tree holds unsaved changes over sha
    folder: str = ""
    unpushed: bool = False    # its commits are on no branch of the remote
    helper: bool = False      # saved from a helper's folder, not the chat's own


def _unix(iso: str) -> int:
    try:
        d = _dt.datetime.fromisoformat(str(iso).strip().replace("Z", "+00:00"))
    except ValueError:
        return 0
    return int((d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)).timestamp())


def when_of(project: Path, ref: str) -> int:
    """When its newest commit was made (unix), 0 when there is none."""
    return int(out(project, "log", "-1", "--format=%ct", ref) or 0)


def remote_branches(project: Path) -> list[dict]:
    """The remote's branches without the snapshot side branches, newest first."""
    fmt = "%(refname)%09%(objectname)%09%(committerdate:unix)%09%(contents:subject)"
    rows = []
    for line in out(project, "for-each-ref", "--sort=-committerdate", f"--format={fmt}", "refs/remotes/origin/").splitlines():
        ref, sha, when, subject = (line.split("\t", 3) + ["", "", ""])[:4]
        name = ref[len("refs/remotes/origin/"):]
        if name == "HEAD" or name.startswith(WIP_PREFIX):
            continue
        rows.append({"name": name, "ref": f"origin/{name}", "sha": sha, "when": int(when or 0), "subject": subject})
    return rows


def _cat(project: Path, specs: list[str], timeout: float = 60) -> list[str | None]:
    """The text of many "<commit>:<path>" in one git process."""
    if not specs:
        return []
    bring(project, [s.partition(":")[0] for s in specs if s[:1] != ":"], [s.partition(":")[2] for s in specs])
    try:
        p = subprocess.run(["git", "-C", str(project), "cat-file", "--batch"], input="\n".join(specs).encode() + b"\n",
                           capture_output=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return [None] * len(specs)
    data, texts = p.stdout, []
    for _ in specs:
        head, _, data = data.partition(b"\n")
        bits = head.split()
        if len(bits) < 3 or bits[-1] == b"missing" or not bits[-1].isdigit():
            texts.append(None)
            continue
        size = int(bits[-1])
        texts.append(data[:size].decode("utf-8", "replace") if bits[-2] == b"blob" else None)
        data = data[size + 1:]
    return texts


def not_in(project: Path, commit: str) -> set[str]:
    """Names of the remote's branches with commits that ``commit`` lacks."""
    arg = [f"--no-merged={commit}"] if commit else []
    return {n[len("refs/remotes/origin/"):] for n in
            out(project, "for-each-ref", *arg, "--format=%(refname)", "refs/remotes/origin/").splitlines()}


def state_heads(project: Path, shas: list[str]) -> list[dict]:
    """The ``updated``/``branch`` fields of the state file at each commit."""
    rows = []
    for text in _cat(project, [f"{s}:{STATE}" for s in shas]):
        head = (text or "").split("\n## ", 1)[0]
        rows.append({k: (m.group(1).strip() if (m := re.search(rf"^{k}:[ \t]*(.*)$", head, re.M)) else "")
                     for k in ("updated", "branch", "session", "item", "last_done", "next")})
    return rows


def snapshot_info(project: Path, sha: str) -> dict:
    """A snapshot's own record: the commit it was taken on, branch and folder.
    Snapshots before 0.12 carry no record; their last parent is that commit."""
    raw = out(project, "log", "-1", "--format=%P%x00%ct%x00%B", sha)
    parents, when, body = (raw.split("\0", 2) + ["", ""])[:3]
    if not body.startswith(MARK):
        return {}
    t = dict(re.findall(r"^Brain-(Head|Branch|Folder|State|Merging): (.*)$", body, re.M))
    ps = parents.split()
    return {"sha": sha, "when": int(when or 0), "previous": ps[0] if len(ps) == 2 else "",
            "head": t.get("Head", ps[-1] if ps else ""), "branch": t.get("Branch", ""), "folder": t.get("Folder", ""),
            "state": t.get("State", ""), "merging": t.get("Merging", ""), "new": "Head" in t, "left": re.findall(r"^Brain-Left-Out: (.*)$", body, re.M)}


def snapshot_changes(project: Path, info: dict) -> list[str]:
    """Files whose saved content differs from the commit the snapshot was taken on."""
    if not info.get("head") or info.get("state") == "clean":
        return []
    parts = _names(out(project, "diff", "--name-status", "-z", "--no-renames", info["head"], info["sha"]))
    rows = [(kind, name) for kind, name in zip(parts[::2], parts[1::2]) if not left_out(name)]
    gone = [n for kind, n in rows if kind == "D"]
    if swept(project, info["head"], len(gone), sum(kind == "A" for kind, _ in rows)):
        info["swept"] = len(gone)
        rows = [r for r in rows if r[0] != "D"]
    return [n for _, n in rows]


def swept(project: Path, commit: str, gone: int, new: int) -> bool:
    """Most of a project's files gone at once and nothing in their place: that
    is no chat's work, but a folder that was never filled (a clone without its
    files) or was cleared away. Such a folder was once saved as 2,599
    deletions, which the next chat to continue would have carried out."""
    if not gone or new * 2 >= gone:  # a folder moved as a whole is work
        return False
    total = len(_names(out(project, "ls-tree", "-r", "-z", "--name-only", commit)))
    return gone >= total or (gone >= 20 and gone * 2 > total)


def wip_lines(project: Path, base: str) -> list[Line]:
    """Work that exists only in snapshots, against ``base``: commits no branch
    of the remote has, or changes that were never committed. Newest first.

    An old-style side branch mixed every working folder of a chat into one
    chain, last one wins, so its tip may be an older folder. The chain is
    read back, and the line is the newest commit no other one contains."""
    lines: list[Line] = []
    rows = out(project, "for-each-ref", "--sort=-committerdate", "--format=%(refname) %(objectname)",
               f"refs/remotes/origin/{WIP_PREFIX}", f"refs/heads/{WIP_PREFIX}").splitlines()
    seen: set[str] = set()
    for row in rows:
        ref, _, tip = row.partition(" ")
        if tip in seen:
            continue
        seen.add(tip)
        info = snapshot_info(project, tip)
        if not info:
            continue
        chain = [info]
        while not chain[-1]["new"] and chain[-1]["previous"] and len(chain) < WALK:
            prev = snapshot_info(project, chain[-1]["previous"])
            if not prev:
                break
            chain.append(prev)
        heads: dict[str, dict] = {}
        for s in chain:  # newest first: the first snapshot of a commit is its last word
            heads.setdefault(s["head"], s)
        tops = [h for h in heads if h and not any(o != h and contains(project, o, h) for o in heads)]
        for h in tops:
            s = heads[h]
            files = snapshot_changes(project, s)
            unpushed = not out(project, "for-each-ref", "--contains", h, "--count=1", "--format=x", "refs/remotes/origin/claude",
                               "refs/remotes/origin/main", "refs/remotes/origin/master") and not _on_real_branch(project, h)
            work = unpushed and compare(project, base, h, exact=False).kind == "work"
            fresh = _missing(project, base, s, [f for f in files if not is_bookkeeping(f)])
            if not work and not fresh:
                continue
            lines.append(Line(s["branch"], h, h, s["when"], "saved snapshot", s["sha"] if files or s["left"] else "", s["folder"], bool(work),
                              "." in ref.rsplit("/", 1)[-1]))
    return sorted(lines, key=lambda x: -x.when)


def _on_real_branch(project: Path, sha: str) -> bool:
    return any(n and not n.startswith(f"origin/{WIP_PREFIX}") and n != "origin/HEAD" for n in
               out(project, "for-each-ref", "--contains", sha, "--format=%(refname:short)", "refs/remotes/origin/").splitlines())


def _blobs(project: Path, commit: str, paths: list[str] | None = None) -> dict[str, str]:
    """{path: content id} of a commit's files."""
    rows = {}
    for row in _names(out(project, "ls-tree", "-r", "-z", commit)) if commit else []:
        head, _, path = row.partition("\t")
        rows[path] = head.split()[-1]
    return {p: rows[p] for p in paths if p in rows} if paths is not None else rows


def _missing(project: Path, base: str, snap: dict, files: list[str]) -> list[str]:
    """The saved files whose content is really missing here: not in this
    branch, and nobody changed the file since the snapshot was taken. When
    half of the new files are here under another name, the folder was moved
    and worked on since, and the rest are old drafts."""
    if not files:
        return []
    here, then, saved = _blobs(project, base), _blobs(project, snap["head"]), _blobs(project, snap["sha"])
    shared = contains(project, base, snap["head"])
    held = set(here.values())
    left, new, moved = [], 0, 0
    for f in files:
        if saved.get(f) == here.get(f):
            continue
        if shared and here.get(f) != then.get(f):
            continue  # changed again since
        if f in saved and f not in then:
            new += 1
            if saved[f] in held:
                moved += 1
                continue
        left.append(f)
    if new and moved * 2 >= new:
        return []
    if left and base == sha_of(project, "HEAD"):  # already back in the working folder, not committed yet
        disk = _on_disk(project, left)
        left = [f for f in left if disk.get(f) != saved.get(f)]
    return left


def _on_disk(project: Path, paths: list[str]) -> dict[str, str]:
    """{path: content id} of files as they are in the working folder."""
    there = [p for p in paths if (Path(project) / p).is_file() and "\n" not in p]
    ids = run(project, "hash-object", "--stdin-paths", text_in="".join(p + "\n" for p in there)).stdout.split() if there else []
    return dict(zip(there, ids)) if len(ids) == len(there) else {}


def _same_blob(project: Path, a: str, b: str, path: str) -> bool:
    """True when both commits hold the same content at path (or neither has it)."""
    one = out(project, "rev-parse", "--verify", "--quiet", f"{a}:{path}") if a else ""
    return one == out(project, "rev-parse", "--verify", "--quiet", f"{b}:{path}")


def registered(project: Path, *refs: str) -> dict[str, str]:
    """{branch: name} of the auxiliary chats named in ``.brain/chats`` at the
    given commits. Their branches are the main chat's to merge, never a line
    of their own."""
    found: dict[str, str] = {}
    for ref in refs:
        if not ref:
            continue
        names = [n for n in _names(out(project, "ls-tree", "-z", "--name-only", ref, f"{CHATS}/"))
                 if n.endswith(".md") and not n.endswith(".report.md") and not n.endswith("README.md")]
        for n, text in zip(names, _cat(project, [f"{ref}:{n}" for n in names])):
            m = re.search(r"^branch:[ \t]*(\S+)", text or "", re.M)
            if m:
                found[m.group(1)] = Path(n).stem
    return found


_CHAT = "--format=%(trailers:key=Claude-Session,valueonly,separator=%x2C)"


def _saved_on(project: Path) -> dict[str, int]:
    """{branch: when} of the last snapshot a chat with the brain took on it (not from a helper's folder)."""
    rows = out(project, "for-each-ref", "--sort=committerdate", "--format=%00%(refname:lstrip=-1) %(committerdate:unix)%0a%(contents:body)",
               f"refs/remotes/origin/{WIP_PREFIX}").split("\0")
    return {m.group(1): int(r.split(None, 2)[1]) for r in rows if "." not in r.partition(" ")[0] and (m := re.search(r"^Brain-Branch: (\S+)$", r, re.M))}


def _session(project: Path, commit: str) -> str:
    """The chat that made a commit. The brain's own commits do not say; then
    it is the one named last before it on the same line."""
    return next((x.strip() for x in out(project, "log", "--first-parent", "-20", _CHAT, commit).splitlines() if x.strip()), "") if commit else ""


def _leads(project: Path, b: dict, state: dict, saved: dict[str, int], head: str) -> bool:
    """True when the chat of this branch has the brain: it wrote the state
    file or his page here, or saved a snapshot here. Any other chat's branch
    only carries a copy of those files, so the chat that wrote them is not the
    one that works on the branch. Without this a new main chat merged the
    unfinished branch of another chat, because it was the only open one. His
    page counts too: one main chat of a real project kept only that up to
    date, and "Continue" brought back the branch of the chat before it."""
    if state["branch"] or b["name"] in saved:
        return state["branch"] == b["name"] or b["name"] in saved
    works = _session(project, b["sha"])
    if works:
        return works == _session(project, out(project, "log", "-1", "--format=%H", b["sha"], "--", STATE, "NEEDS_YOU.md"))
    return bool(out(project, "log", "-1", "--format=x", f"{head}..{b['sha']}" if head else b["sha"], "--", STATE, "NEEDS_YOU.md"))


def _noted(project: Path, name: str, sha: str, state: dict) -> str:
    """The commit in which the chat of this branch last wrote where it stands, "" when it never did."""
    return out(project, "log", "-1", "--format=%H", sha, "--", STATE) if state["branch"] == name else ""


def lead_line(project: Path, sid: str | None = None) -> Line | None:
    """The main chat's line of work that this checkout lacks, or None.

    In order: this chat's own snapshot (a restarted machine); the branch where
    a main chat showed itself last, by its state file or a save, or the newest
    snapshot holding work, whichever is later; with neither, the only open
    branch of a chat that has the brain, or simply the only one in a project
    without a state file.

    The line with the newest note leads; that can be this very checkout, when
    the chat that leads releases or starts again. A save is a sign of life
    only from a chat that has that line's work. One beside it, cut from
    anywhere else, does a smaller task, however late it saves. And a branch
    that another one went on from is over until its chat writes a new note: he
    does ask old chats for small things, and the newest work must not
    disappear for that."""
    head = sha_of(project, "HEAD")
    branches = remote_branches(project)
    states = state_heads(project, [b["sha"] for b in branches])
    here = state_heads(project, [head])[0] if head else {"updated": "", "branch": ""}
    head_time = when_of(project, "HEAD") if head else 0
    open_names, saved = not_in(project, head), _saved_on(project)
    children = registered(project, head, *[b["sha"] for b, s in zip(branches, states) if b["name"] in (s["branch"], *saved)][:5])
    tips = {b["name"]: b["sha"] for b in branches}
    me, released = current_branch(project), sha_of(project, f"refs/remotes/origin/{release_branch(project)}")
    own = bool(me and here["branch"] == me and not contains(project, released, head))  # this chat has a line of its own, not released yet
    taken = not_in(project, released) - {me} if own else set()  # and these it may have gone on from
    mains = [(b, s) for b, s in zip(branches, states) if s["updated"] and b["name"] in (open_names | taken) - set(children)]
    noted = [(_unix(s["updated"]), b["sha"], b["name"]) for b, s in mains if s["branch"] == b["name"] and _unix(s["updated"]) >= _unix(here["updated"])]
    _, newest, named = max(noted + [(_unix(here["updated"]), head, me)] * own, default=(0, "", ""))

    def follows(sha: str) -> bool:
        """This commit has the work of the newest line, or its chat could not merge that and named it."""
        return not newest or f'"{named}"' in out(project, "show", f"{sha}:{UNMERGED}") or not lacks(project, sha, newest)

    def life(b: dict, s: dict) -> int:
        """When its main chat last showed itself. Without a note of its own a branch carries the one of the branch it
        was cut from, or one from before notes named their branch."""
        if s["branch"] == b["name"] or (b["name"] in saved and follows(b["sha"])):
            return max(_unix(s["updated"]), saved.get(b["name"], 0))
        return 0 if s["branch"] in tips else _unix(s["updated"])

    best: Line | None = None
    dated = [(b, s, when) for b, s in mains if (when := life(b, s)) and when >= _unix(here["updated"])]
    heads = {b["sha"] for b, *_ in dated} | ({head} if own else set())
    over = {b["name"] for b, s, when in dated if when != _unix(s["updated"]) and (upto := _noted(project, b["name"], b["sha"], s) or b["sha"])
            and any(contains(project, o, upto) for o in heads - {b["sha"]})}
    dated = [x for x in dated if x[0]["name"] not in over]
    if dated:
        top = max(x[2] for x in dated)
        tied = [(b, s) for b, s, when in dated if when == top]
        if top == _unix(here["updated"]) or len(tied) > 1:  # copies of one state file: whose is it?
            touched = lambda b: int(out(project, "log", "-1", "--format=%ct", f"{head}..{b['sha']}" if head else b["sha"], "--", ".brain", "NEEDS_YOU.md") or 0)
            tied = sorted(((b, s) for b, s in tied if _leads(project, b, s, saved, head)),
                          key=lambda x: (x[1]["branch"] == x[0]["name"], touched(x[0]), x[0]["when"]), reverse=True)
        if tied:
            b, s = tied[0]
            best = Line(b["name"], b["ref"], b["sha"], max(b["when"], top), "state file")

    wips = wip_lines(project, head)
    own = f"{WIP_PREFIX}{short_sid(sid)}"
    mine = {snapshot_info(project, t).get("head") for t in [sha_of(project, f"refs/remotes/origin/{own}")] if t}
    for w in wips:
        if w.sha in mine:  # this very chat, back on a new machine
            return w
        if w.name in children or w.helper:
            continue
        if best and (contains(project, w.sha, best.sha) or (w.name and w.name == best.name)):
            return w if contains(project, w.sha, best.sha) else best
        if best and contains(project, best.sha, w.sha) and not w.snapshot:
            continue
        if w.name not in over and not follows(w.sha):
            continue
        if best and w.snapshot and w.when > best.when and contains(project, best.sha, w.sha):  # begun on a commit that the newest line holds
            return Line(best.name, best.ref, best.sha, w.when, best.source, w.snapshot, w.folder)
        if w.name in over and (best or not contains(project, head, w.sha)):
            continue
        ahead = w.unpushed and contains(project, w.sha, head)  # this checkout plus commits that reached no branch
        # How new is this checkout? Its state file says, or the last records a chat wrote; the commit of a scheduled job says nothing.
        # Without a state file: its last commit.
        records = int(out(project, "log", "-1", "--format=%ct", "HEAD", "--", ".brain", "NEEDS_YOU.md") or 0) if w.unpushed and here["updated"] else 0
        floor = max(_unix(here["updated"]), records) if here["updated"] else head_time
        if w.when > (best.when if best else 0) and (ahead or w.when >= floor):
            return w
        break
    if best:
        return best

    open_ = [b for b, s in zip(branches, states) if b["name"] in open_names - set(children) and (b["when"] >= head_time or contains(project, b["sha"], head))
             and (not (here["updated"] or s["updated"]) or _leads(project, b, s, saved, head)) and follows(b["sha"]) and lacks(project, head, b["sha"])]
    tops = [b for b in open_ if not any(o is not b and contains(project, o["sha"], b["sha"]) and o["sha"] != b["sha"] for o in open_)]
    if len({b["sha"] for b in tops}) == 1:
        b = tops[0]
        return Line(b["name"], b["ref"], b["sha"], b["when"], "only open branch")
    return None


def others(project: Path, base: str = "HEAD", skip: set[str] | None = None, limit: int = 40, exact: bool = False) -> tuple[list[dict], int]:
    """Branches that hold work ``base`` lacks, newest first, and how many of
    the remote's open branches were not looked at. Only if ``exact``: the
    conflicts, and without what was squashed in by hand and changed since."""
    head = sha_of(project, base)
    rows, left = [], 0
    open_ = not_in(project, head) - (skip or set())
    for b in remote_branches(project):
        if b["name"] not in open_:
            continue
        if len(rows) >= limit:
            left += 1
            continue
        d = compare(project, head, b["sha"], exact)
        if d.kind == "work" and not (exact and taken_in(project, head, b["sha"], d.files)):
            rows.append({**b, "commits": d.commits, "files": d.files, "conflicts": d.conflicts})
    return rows, left


# ---------------------------------------------------------------- merging
def _stage(project: Path, n: int, path: str) -> bytes:
    p = subprocess.run(["git", "-C", str(project), "show", f":{n}:{path}"], capture_output=True)
    return p.stdout if p.returncode == 0 else b""


def _union(path: str, ours: bytes, base: bytes, theirs: bytes) -> bytes:
    """Both sides' lines of an append-only file, each once, in git's order."""
    with tempfile.TemporaryDirectory() as td:
        names = []
        for n, data in enumerate((ours, base, theirs)):
            f = Path(td) / str(n)
            f.write_bytes(data)
            names.append(str(f))
        subprocess.run(["git", "merge-file", "--union", "-q", *names], capture_output=True)
        text = Path(names[0]).read_bytes()
    if path.endswith(".jsonl"):
        lines = [x for x in text.splitlines() if x.strip()]
        text = b"\n".join(dict.fromkeys(lines)) + (b"\n" if lines else b"")
    elif path == ".brain/REQUESTS.md":  # both chats may have saved the same message
        from . import said
        text = said.joined(text.decode("utf-8", "replace")).encode()
    return text


FEATURES = ".brain/features.json"


def _features(*versions: bytes) -> bytes | None:
    """The feature list as it was, here and there, joined by id. In each field
    the side that changed it wins, so a requirement one chat set back to "not
    passing" does not pass again through the other's copy; when both changed
    ``passes``, or both wrote the same new id, it has to be checked again.
    None when one of them is unreadable."""
    try:
        was, ours, theirs = (json.loads(v or b"[]") for v in versions)
    except ValueError:
        return None
    lists = [x.get("features", []) if isinstance(x, dict) else x for x in (was, ours, theirs)]
    if not all(isinstance(x, list) for x in lists):
        return None
    old, mine, new = ({str(f.get("id")): f for f in x if isinstance(f, dict)} for x in lists)
    for i, f in new.items():
        if i not in mine:
            if i not in old:  # else it was taken out here
                lists[1].append(f)
            continue
        for k in {*f, *mine[i]}:
            here, there, then = mine[i].get(k), f.get(k), old.get(i, {}).get(k)
            if here == there:
                continue
            if i in old and here == then:
                mine[i][k] = there
            elif k == "passes" and (i not in old or there != then):
                mine[i][k] = False
    return (json.dumps(ours, indent=2, ensure_ascii=False) + "\n").encode()


def _join_features(project: Path, ours: str, theirs: str) -> None:
    """After a merge: where git saw no conflict it joined the feature list line
    by line, which can leave one feature in it twice."""
    show = lambda commit: run(project, "show", f"{commit}:{FEATURES}").stdout.encode() if commit else b""
    was, here, there = show(out(project, "merge-base", ours, theirs)), show(ours), show(theirs)
    if not here or not there or was in (here, there):  # changed on one side at most
        return
    data, path = _features(was, here, there), Path(project) / FEATURES
    if data and path.is_file() and path.read_bytes() != data:
        path.write_bytes(data)
        run(project, "commit", "-q", "--amend", "--no-edit", "--no-verify", "--", FEATURES, env=identity_env(project))


def settle(project: Path) -> list[str]:
    """Settle the bookkeeping files of a stopped merge by rule and return the
    conflicts that are left, which are in the work itself."""
    theirs_newer = _unix(state_heads(project, ["MERGE_HEAD"])[0]["updated"]) > _unix(state_heads(project, ["HEAD"])[0]["updated"])
    left = []
    for path in _names(out(project, "diff", "--name-only", "--diff-filter=U", "-z")):
        if not is_bookkeeping(path):
            left.append(path)
            continue
        data = _features(*(_stage(project, n, path) for n in (1, 2, 3))) if path == FEATURES else None
        if data is None and UNION.match(path):
            data = _union(path, *(_stage(project, n, path) for n in (2, 1, 3)))
        if data is None:  # one position, not two: the later state file's side wins
            pick = 3 if theirs_newer else 2
            data = _stage(project, pick, path) or _stage(project, 5 - pick, path)
        (Path(project) / path).parent.mkdir(parents=True, exist_ok=True)
        (Path(project) / path).write_bytes(data)
        run(project, "add", "--", path)
    return left


def _commit_books(project: Path, files: list[str]) -> None:
    if files and sha_of(project, "HEAD"):
        run(project, "add", "--", *files)
        run(project, "commit", "-q", "--no-verify", "-m", "chore(brain): checkpoint", "--", *files, env=identity_env(project))


def keep_new_lists(project: Path, ref: str) -> None:
    """Commit the new files of ours, such as the list of his words, that
    ``ref`` holds too: git refuses to merge over a file it does not know, and
    his first message would keep the whole work of the last chat away."""
    new = [p for code, p in changed(project) if code == "??" and is_bookkeeping(p)]
    _commit_books(project, [p for p in new if run(project, "cat-file", "-e", f"{ref}:{p}").returncode == 0])


def _keep_books(project: Path) -> None:
    """Commit the changed records: a request saved a moment ago must not stop
    a merge."""
    _commit_books(project, [p for code, p in changed(project) if code != "??" and is_bookkeeping(p)])


def _unsaved(project: Path) -> list[str]:
    """Changed files that are work, not records; new files do not count."""
    return [p for code, p in changed(project) if code != "??" and not is_bookkeeping(p)]


def merge(project: Path, ref: str, message: str = "", ff: bool = True) -> tuple[bool, str]:
    """Merge ``ref`` into the checked-out branch: (done, one line). Conflicts
    in bookkeeping files are settled by rule. A conflict in the work itself
    is undone completely and its files are named."""
    head = sha_of(project, "HEAD")
    if head and contains(project, head, ref):
        return True, "already in this branch"
    if head and not related(project, "HEAD", ref):
        return False, "shares no history with this branch"
    keep_new_lists(project, ref)
    head = sha_of(project, "HEAD")
    args = ["merge", "--no-edit", *([] if ff else ["--no-ff"]), *(["-m", message] if message else []), ref]
    env = identity_env(project)
    r = run(project, *args, timeout=300, env=env)
    if r.returncode == 0:
        _join_features(project, head, ref)
        return True, "merged"
    if not sha_of(project, "MERGE_HEAD"):  # git refused before touching anything
        return False, c.clip((r.stderr or r.stdout).strip(), 200)
    left = settle(project)
    if not left:
        done = run(project, "commit", "-q", "--no-edit", "--no-verify", env=env, timeout=120)
        if done.returncode == 0:
            _join_features(project, head, ref)
            return True, "merged (bookkeeping files joined by rule)"
        left = ["the merge could not be committed: " + c.clip(done.stderr or done.stdout, 120)]
    run(project, "merge", "--abort")
    return False, "conflicts in " + ", ".join(left[:6]) + (f" (+{len(left) - 6})" if len(left) > 6 else "")


# ---------------------------------------------------------------- snapshots
HEAVY = {"node_modules", ".venv", "venv", "__pycache__", ".next", ".turbo", ".cache", ".pytest_cache", ".mypy_cache", ".gradle", "DerivedData"}
SECRET_FILE = re.compile(r"^(\.env(rc|\..+)?|\.dev\.vars(\..+)?|.*\.(pem|p12|pfx|key|keystore|jks)|id_(rsa|dsa|ecdsa|ed25519)|.*credentials.*\.json|service[-_]?account.*\.json|client[-_]?secret.*\.json|secrets\.toml|\.netrc|\.pypirc|\.git-credentials|\.npmrc\.local)$", re.I)
SAMPLE_FILE = re.compile(r"\.(example|sample|template|dist|test)$", re.I)
BIG = 10 * 1024 * 1024
ALL = 40 * 1024 * 1024  # in one snapshot: code always fits, and a folder of pictures cannot hold up every message


def left_out(path: str) -> str:
    """Why a path never goes into a snapshot, or ""."""
    parts = path.split("/")
    if any(p in HEAVY for p in parts):
        return "installed or generated"
    name = parts[-1]
    if SECRET_FILE.match(name) and not SAMPLE_FILE.search(name):
        return "may hold a secret"
    return ""


def short_sid(sid: str | None = None) -> str:
    return "".join(ch for ch in (sid or c.session_id()) if ch.isalnum() or ch in "-_")[-24:] or "local"


def wip_ref(sid: str | None = None, project: Path | None = None) -> str:
    """This chat's side branch for one working folder. The repository's own
    folder has the plain name; every other folder of the same repository (a
    helper's worktree) has its own, so none overwrites another."""
    ref = WIP_PREFIX + short_sid(sid)
    if project is None:
        return ref
    folder = Path(project).resolve().name
    url = out(project, "config", "--get", "remote.origin.url")
    repo = re.sub(r"\.git$", "", url.rstrip("/").rsplit("/", 1)[-1]) if url else ""
    linked = (Path(project) / ".git").is_file()
    if not linked and (not repo or repo.lower() == folder.lower() or len(_same_origin(project, url)) < 2):
        return ref
    return f"{ref}.{re.sub(r'[^A-Za-z0-9_-]+', '-', folder).strip('-')[:40] or 'folder'}"


def _same_origin(project: Path, url: str) -> list[Path]:
    """Folders beside this one (itself included) with the same remote."""
    return [p for p in c.folders_in(Path(project).resolve().parent)
            if (p / ".git").exists() and out(p, "config", "--get", "remote.origin.url") == url]


def _mb(size: int) -> str:
    return f"{size / 1048576:.0f} MB"


def _refused_files(project: Path, paths: list[tuple[str, str]]) -> dict[str, str]:
    """{path: why} of the changed files that are not pushed: secrets, by name
    or by content, installed folders, folders with a repository of their own,
    files over 10 MB, and the largest ones when all of them are over 40 MB."""
    no: dict[str, str] = {}
    sizes: list[tuple[int, str]] = []
    for code, path in paths:
        if "D" in code:
            continue
        why = left_out(path)
        f = Path(project) / path
        try:
            if not why and f.is_dir() and not f.is_symlink():  # git shows such a folder as one entry
                why = OWN if (f / ".git").exists() else ""
            elif not why and f.is_file() and not f.is_symlink():
                size = f.stat().st_size
                if size > BIG:
                    why = _mb(size)
                elif size < 1_000_000 and c.secret_shapes(f.read_text(encoding="utf-8", errors="ignore")):
                    before = out(project, "show", f"HEAD:{path}")
                    why = "" if before and c.secret_shapes(before) else "may hold a secret"
                if not why:
                    sizes.append((size, path))
        except OSError:
            why = why or "unreadable"
        if why:
            no[path] = why
    total = 0
    for size, path in sorted(sizes):
        total += size
        if total > ALL:
            no[path] = f"{_mb(size)}, more than {_mb(ALL)} in all"
    return no


OWN = "a repository of its own"
GONE = "missing with most of the project"
QUIET = ("installed or generated", OWN, GONE)  # nobody misses these in a snapshot


def _missed(refused: dict[str, str]) -> list[str]:
    """The refused files somebody would miss, with the reason."""
    return [f"{p} ({w})" for p, w in refused.items() if w not in QUIET]


def begin_remote(project: Path) -> None:
    """GitHub takes the first branch pushed into an empty repository for its
    default one, and that was the snapshot of his first message. So the release
    branch goes there first, as one empty commit under everything that follows.
    A folder with commits of its own is left alone: what they hold reaches that
    branch only through a release."""
    project = Path(project)
    if sha_of(project, "HEAD") or not has_remote(project) or out(project, "for-each-ref", "--count=1", "refs/remotes/origin"):
        return
    heads = run(project, "ls-remote", "--heads", "origin")
    if heads.returncode or heads.stdout.strip():
        return
    branch = release_branch(project)
    made = run(project, "commit-tree", run(project, "mktree", text_in="").stdout.strip(), "-m", "An empty start, so that this branch is the first one here", env=identity_env(project))
    start = made.stdout.strip()
    if made.returncode == 0 and run(project, "push", "-q", "--no-verify", "origin", f"{start}:refs/heads/{branch}").returncode == 0:
        if current_branch(project) in ("", "master"):  # git's own name for a first branch, not one given to this chat
            run(project, "symbolic-ref", "HEAD", f"refs/heads/{branch}")
        run(project, "update-ref", "HEAD", start)
        run(project, "update-ref", f"refs/remotes/origin/{branch}", start)


def snapshot(project: Path, sid: str | None = None) -> str:
    """Push the working folder as it is (tracked and untracked files) to this
    chat's side branch, without touching HEAD, the index or a real branch.
    Returns a short note, or "" when there was nothing to say.

    Each snapshot records the commit, branch and folder it was taken on, and
    the files it could not hold; its parents are the previous snapshot and
    that commit, so commits no branch has are saved with it. When everything
    is committed and pushed, one last snapshot says so: the next chat then
    knows that nothing is missing, and that a chat with the brain worked on
    this branch. Only a chat that has nothing beyond what is released leaves
    no trace. The message asks hosting services not to build it."""
    project = Path(project)
    begin_remote(project)
    ref = wip_ref(sid, project)
    head = sha_of(project, "HEAD")
    paths = changed(project)
    refused = _refused_files(project, paths)
    gone = [p for code, p in paths if "D" in code]
    empty = bool(head) and swept(project, head, len(gone), sum(code == "??" or code[0] == "A" for code, _ in paths))
    if empty:
        refused.update(dict.fromkeys(gone, GONE))
    missed = _missed(refused)
    told = f"{len(gone)} files, most of this project, are missing in the folder {project.resolve().name}: not saved as deleted (`git checkout HEAD -- .` brings them back)" if empty else ""
    dirty = [p for _, p in paths if p not in refused]
    on_remote = bool(head) and _on_real_branch(project, head)
    # Only what the remote has counts as saved: a push that was cut off leaves
    # its commit here, and taking that for saved silenced every later save.
    remote = has_remote(project)
    last = sha_of(project, f"refs/remotes/origin/{ref}" if remote else f"refs/heads/{ref}")
    before = snapshot_info(project, last) if last else {}
    clean = not dirty and not missed and (on_remote or not remote)
    released = not remote or contains(project, sha_of(project, f"refs/remotes/origin/{release_branch(project)}"), head)
    if clean and (empty or (released if not before else before.get("state") == "clean" and before.get("head") == head)):
        return told  # a folder that was never filled is no chat's place of work: not even a note that all is well comes from it
    env = identity_env(project)
    with tempfile.TemporaryDirectory() as td:
        index = Path(td) / "index"
        real = Path(out(project, "rev-parse", "--git-path", "index") or "")
        real = real if real.is_absolute() else project / real
        env["GIT_INDEX_FILE"] = str(index)
        if head and real.is_file():  # keeps git's file dates, so nothing is read twice
            index.write_bytes(real.read_bytes())
        elif head:
            run(project, "read-tree", "HEAD", env=env)
        if clean:
            tree = out(project, "rev-parse", "HEAD^{tree}")
        else:
            spec = "\n".join([".", *[f":(exclude,literal){p}" for p in refused]]) + "\n"
            r = run(project, "add", "-A", "--pathspec-from-file=-", env=env, text_in=spec, timeout=120)
            if r.returncode != 0:
                return "snapshot not saved (" + c.clip(r.stderr, 100) + ")"
            if refused:  # a refused file keeps its committed version
                run(project, *(["reset", "-q", "HEAD"] if head else ["rm", "-q", "-r", "--cached", "--ignore-unmatch"]), "--pathspec-from-file=-",
                    env=env, text_in="".join(f":(literal){p}\n" for p in refused))
            tree = run(project, "write-tree", env=env).stdout.strip()
        if not tree:
            return "snapshot not saved (no tree)"
        note = "NOT saved: " + ", ".join(missed[:3]) + (f" (+{len(missed) - 3})" if len(missed) > 3 else "") if missed else ""
        note = "; ".join(filter(None, (note, told)))
        if last and before.get("head") == head and tree == out(project, "rev-parse", f"{last}^{{tree}}") and \
                (before.get("state") == "clean") == clean and before.get("left", []) == missed[:40]:
            return note
        body = (f"{MARK} [skip ci] ({c.now_iso()})\n\nBrain-Head: {head}\nBrain-Branch: {current_branch(project)}\n"
                f"Brain-Folder: {project.resolve().name}\nBrain-State: {'clean' if clean else 'unsaved'}\n"
                + (f"Brain-Merging: {merging}\n" if (merging := sha_of(project, "MERGE_HEAD")) else "")
                + "".join(f"Brain-Left-Out: {m}\n" for m in missed[:40]))
        for attempt in (1, 2):
            parents = [y for p in dict.fromkeys(x for x in (last, head) if x) for y in ("-p", p)]
            made = run(project, "commit-tree", tree, *parents, env=env, text_in=body)
            commit = made.stdout.strip()
            if made.returncode != 0 or not commit:
                return "snapshot not saved (" + c.clip(made.stderr, 80) + ")"
            run(project, "update-ref", f"refs/heads/{ref}", commit)
            if not remote:
                return f"work saved locally as {ref} (no remote)" + (f"; {note}" if note else "")
            pushed = run(project, "push", "-q", "--no-verify", "origin", f"{commit}:refs/heads/{ref}", timeout=180)
            if pushed.returncode == 0:
                break
            if attempt == 1 and ("rejected" in pushed.stderr or "fetch first" in pushed.stderr):
                run(project, "fetch", "-q", "origin", f"+refs/heads/{ref}:refs/remotes/origin/{ref}", timeout=60)
                last = sha_of(project, f"refs/remotes/origin/{ref}")
                continue
            return f"work snapshot NOT pushed ({c.clip(pushed.stderr, 100)})"
    run(project, "update-ref", f"refs/remotes/origin/{ref}", commit)
    run(project, "update-ref", "-d", f"refs/heads/{ref}")
    if clean:
        return "everything is committed and pushed"
    if not dirty and on_remote:
        return note
    return f"unsaved work pushed as a snapshot to {ref}" + (f"; {note}" if note else "")


def apply_unsaved(project: Path, info: dict) -> tuple[list[str], list[str]]:
    """Put a snapshot's uncommitted changes back into the working folder:
    (files restored, files left). A file is restored only when nobody changed
    it since the snapshot was taken; the lists only grow, his messages among
    them, so both copies are joined; the rest is named, never overwritten."""
    files = [f for f in snapshot_changes(project, info)]
    done, left = [], []
    dirty = {p for _, p in changed(project)}
    show = lambda commit, f: run(project, "show", f"{commit}:{f}").stdout.encode()
    for f in files:
        if _same_blob(project, "HEAD", info["sha"], f):
            continue
        if f in dirty or not _same_blob(project, "HEAD", info["head"], f):
            here = Path(project) / f
            if UNION.match(f) and here.is_file():
                here.write_bytes(_union(f, here.read_bytes(), show(info["head"], f), show(info["sha"], f)))
                done.append(f)
            else:
                left.append(f)
            continue
        if out(project, "rev-parse", "--verify", "--quiet", f"{info['sha']}:{f}"):
            r = run(project, "restore", f"--source={info['sha']}", "--worktree", "--", f":(literal){f}")
            ok = r.returncode == 0
        else:
            try:
                (Path(project) / f).unlink()
                ok = True
            except OSError:
                ok = False
        (done if ok else left).append(f)
    return done, left


# ---------------------------------------------------------------- words for a chat
def age(unix: int) -> str:
    """"12 min", "5 h", "3 days"."""
    s = max(0, int(c.now().timestamp()) - int(unix or 0))
    if s < 5400:
        return f"{max(1, s // 60)} min"
    return f"{s // 3600} h" if s < 172800 else f"{s // 86400} days"


def _list(files: list[str], n: int = 4) -> str:
    return ", ".join(files[:n]) + (f" (+{len(files) - n})" if len(files) > n else "")


def position_of(project: Path, ref: str) -> str:
    """The position in another branch's state file, in one line, or ""."""
    st = state_heads(project, [ref])[0]
    said = [f"{k}: {c.clip(st[f], 200)}" for k, f in (("item", "item"), ("last done", "last_done"), ("next", "next")) if st[f] and st[f] != "none"]
    return f"where that work stands ({st['updated'][:16]}): " + " · ".join(said) if said else ""


def take_words(project: Path, tips: list[str]) -> dict[str, list[tuple[str, str]]]:
    """His messages in the lists at these commits (branches of other chats)
    that this project's list lacks, added to it as they stand there:
    {commit: [(time, words)]}. They count from the moment he typed them, not
    from the merge of that chat's work."""
    from . import said
    head, got = sha_of(project, "HEAD"), {}
    for tip in dict.fromkeys(t for t in tips if t):
        base = out(project, "merge-base", head, tip) if head else ""
        if base == tip:
            continue
        there, then = _cat(project, [f"{tip}:{said.REQUESTS}", f"{base or tip}:{said.REQUESTS}"])
        new = said.take(project, there, then if base else "") if there else []
        for path in re.findall(r"the whole text is in (\.brain/requests/[\w.-]+\.md)\]", "\n".join(b for _, b in new)):
            whole = run(project, "show", f"{tip}:{path}")
            if whole.returncode == 0 and not (Path(project) / path).exists():
                c.write_text(Path(project) / path, whole.stdout)
        if new:
            got[tip] = new
    return got


def saved_lines(project: Path, head: str = "", show: int = 2) -> list[str]:
    """Work of other chats that only a snapshot holds, one line each."""
    lines = []
    for w in wip_lines(project, head or sha_of(project, "HEAD"))[:show]:
        what = "commits on no branch" if w.unpushed else "uncommitted changes"
        lines.append(f"saved but not here: {what} from {w.name or 'an earlier chat'}, {age(w.when)} ago"
                     + (f", folder {w.folder}" if w.folder else "") + f". Look: `git diff HEAD...{(w.snapshot or w.sha)[:12]} --stat`; "
                     f"bring in: `BRAIN boot --restore --take {(w.snapshot or w.sha)[:12]}`")
    return lines


def _words_back(project: Path) -> list[str]:
    """His messages that only a snapshot holds, from a chat that was cut off
    before it committed them. They belong here whatever became of its work."""
    from . import said
    tips = [t for t in out(project, "for-each-ref", "--sort=committerdate", "--format=%(objectname)", f"refs/remotes/origin/{WIP_PREFIX}").split()
            if snapshot_info(project, t).get("new")]
    have, new = {said.same(b) for _, b in said.entries(c.read_text(Path(project) / said.REQUESTS))}, []
    for text in _cat(project, [f"{t}:{said.REQUESTS}" for t in tips]):
        for head, body in said.entries(text or ""):
            if said.same(body) not in have:
                have.add(said.same(body))
                new.append((head[:16].replace(" ", "T").replace("x", "0") + ":00Z", body))
    n = said.add(project, sorted(new)) if new else 0
    typed = sum(len(w) for w in take_words(project, [sha_of(project, f"refs/remotes/origin/{b}") for b in registered(project, "HEAD")]).values())
    return ([f"{n} message(s) of his came back that a cut-off chat had only in its snapshot"] if n else []) \
        + ([f"{typed} message(s) he typed in auxiliary chats are now in {said.REQUESTS}"] if typed else [])


def restore(project: Path, sid: str | None = None, take: str | None = None, fetched: bool = False) -> list[str]:
    """Bring the main chat's line of work into the checked-out branch, and his
    messages that never reached a branch, and say in a few lines what was
    done. ``take`` names a branch or a snapshot to use instead of the one
    found. Nothing is forced and nothing uncommitted is overwritten."""
    project = Path(project)
    lines = _restore_line(project, sid, take, fetched)
    if current_branch(project) in registered(project, "HEAD"):
        return lines
    return lines + ([] if any(l.startswith("not restored") for l in lines) else _take_in(project)) + _words_back(project)


def release_branch(project: Path) -> str:
    return (c.load_manifest(project).get("release") or {}).get("branch") or main_branch(project)


def behind(project: Path) -> tuple[str, int]:
    """(the release branch, how many commits it holds that are not here)."""
    main = release_branch(project)
    tip, head = sha_of(project, f"refs/remotes/origin/{main}"), sha_of(project, "HEAD")
    if not tip or not head or contains(project, head, tip):
        return main, 0
    return main, int(out(project, "rev-list", "--count", f"{head}..{tip}") or 0)


def _take_in(project: Path) -> list[str]:
    """Bring in what others put on the release branch: a scheduled job, or a
    chat without the brain. A chat that was left open overnight worked on with
    the files of the day before and was told to leave the new ones alone."""
    main, n = behind(project)
    if not n:
        return []
    half = _unsaved(project)
    if half:
        return [f"{main} has {n} commit(s) that are not in this folder, and {_list(half)} changed here and not committed: commit, then `git merge origin/{main}`"]
    _keep_books(project)
    ok, why = merge(project, f"origin/{main}")
    return [f"took in {n} commit(s) that others put on {main}" if ok else
            f"{main} has {n} commit(s) that do not merge here by themselves: {why}. Merge them by hand before you build on those files: `git merge origin/{main}`"]


UNMERGED = ".brain/log/unmerged.jsonl"  # earlier work that did not merge at a start: named until it is in


def _remember_unmerged(project: Path, branch: str, why: str) -> None:
    """The warning of this start must outlive the chat. After the first
    checkpoint this chat's own position is the newer one, and the earlier
    work was offered from then on as some other chat's draft."""
    if any(r.get("branch") == branch for r in c.read_jsonl(Path(project) / UNMERGED)):
        return
    c.append_jsonl(Path(project) / UNMERGED, {"at": c.now_iso(), "branch": branch, "why": c.clip(why, 200)})
    _commit_books(project, [UNMERGED])


def unmerged_lines(project: Path) -> list[str]:
    """Earlier work that a start could not merge and that is still open."""
    head = sha_of(project, "HEAD")
    kids, lines = registered(project, head), []
    for r in c.read_jsonl(Path(project) / UNMERGED) if current_branch(project) not in kids else []:  # an auxiliary chat merges nothing
        name = str(r.get("branch") or "")
        tip = sha_of(project, f"refs/remotes/origin/{name}") if name else ""
        if tip and name not in kids and lacks(project, head, tip):
            lines.append(f"NOT merged yet: {name}, the main chat's earlier work ({age(when_of(project, tip))} old; {r.get('why')}). It is his and nobody else brings it in: "
                         f"`git merge origin/{name}` before you build on those files, or `BRAIN chats close {name} --why \"…\"` when it is no longer wanted")
    return lines


def _restore_line(project: Path, sid: str | None, take: str | None, fetched: bool) -> list[str]:
    said = []
    if not fetched:
        problem = fetch(project)
        if problem:
            said.append(problem)
        elif out(project, "rev-parse", "--is-shallow-repository") == "true":
            said.append("the older history could not be fetched, so a branch merged long ago may look open here")
    me, head = current_branch(project), sha_of(project, "HEAD")
    own = sha_of(project, f"refs/remotes/origin/{me}") if me else ""
    if own and head and not contains(project, head, own) and not take:
        # this chat's own branch, pushed from a machine that is gone
        ok, why = merge(project, f"origin/{me}")
        said.append(f"restored: this chat's own branch {me}" if ok else f"NOT restored: origin/{me}: {why}")
    if take:
        line = _named(project, take)
        if line is None:
            return said + [f"not restored: no branch or snapshot called {take}"]
    elif me and me in registered(project, "HEAD"):
        return said  # an auxiliary chat works on its own branch only
    else:
        line = lead_line(project, sid)
    released = line is not None and not line.snapshot and contains(project, sha_of(project, f"refs/remotes/origin/{release_branch(project)}"), line.sha)
    if line is None or (head and not take and released):  # what is released comes in by _take_in
        return said
    work_dirty = _unsaved(project)
    title = line.name or f"work of an earlier chat ({line.sha[:9]})"
    if work_dirty and not contains(project, sha_of(project, "HEAD"), line.sha):
        return said + [f"not restored: {_list(work_dirty)} changed here and not committed; commit, then `BRAIN boot --restore`"]
    head = sha_of(project, "HEAD")
    if not (head and contains(project, head, line.sha)):
        _keep_books(project)
        n = out(project, "rev-list", "--count", f"HEAD..{line.sha}") if head else out(project, "rev-list", "--count", line.sha)
        ok, why = merge(project, line.ref)
        if not ok and head and taken_in(project, head, line.sha):
            return said + [f"nothing to bring in from {title}: its files stood here as it left them, and some were changed again since"]
        if not ok:
            there = position_of(project, line.sha)
            if line.name and head:
                _remember_unmerged(project, line.name, why)
            return said + [f"NOT restored: {title} ({n} commits, {age(line.when)} ago): {why}. Merge it by hand before anything else: `git merge {line.ref}`"
                           + (f". Until then its changes are missing here; {there}" if there else "")]
        said.append(f"restored: {title}, {n} commit(s), last saved {age(line.when)} ago"
                    + (" (they were on no branch, only in a snapshot)" if line.unpushed else "")
                    + (f"; {why}" if "joined" in why else ""))
        if not line.unpushed and int(c.now().timestamp()) - line.when < RECENT_MINUTES * 60:
            said.append("its chat was active minutes ago: if that chat is still open, only one of the two may merge and release")
    if line.snapshot:
        info = snapshot_info(project, line.snapshot)
        done, left = apply_unsaved(project, info)
        if done:
            said.append(f"restored unsaved changes, not committed yet: {_list(done)}")
        if info.get("swept"):
            said.append(f"{info['swept']} files, most of the project, were missing in that chat's folder: they were not deleted here")
        if done and info["merging"] and not contains(project, sha_of(project, "HEAD"), info["merging"]):
            said.append(f"that chat was cut off in the middle of `git merge {info['merging'][:12]}`: these changes are that merge, half done, and may hold conflict marks "
                        "(<<<<<<<). Put them away with `git stash push -u -- . ':!.brain'` (his words stay), merge again, and take from the stash what it had settled")
        if left:
            said.append(f"older unsaved versions of {_list(left)} were left alone (the files changed since): `git diff HEAD {line.snapshot[:12]} -- <file>`")
        lost = [m for m in info["left"] if not (project / m.rsplit(" (", 1)[0]).exists()]
        if lost:
            said.append(f"that chat had more files that were never saved and are gone with its machine: {_list(lost)}. Make them again or say so")
    return said


def _named(project: Path, take: str) -> Line | None:
    for ref in (f"origin/{take}", take):
        sha = sha_of(project, ref)
        if not sha:
            continue
        info = snapshot_info(project, sha)
        if info:
            for w in wip_lines(project, sha_of(project, "HEAD")):
                if contains(project, sha, w.snapshot or w.sha):
                    return w
            return Line(info["branch"], info["head"], info["head"], info["when"], "saved snapshot", sha, info["folder"])
        return Line(take, ref, sha, when_of(project, sha), "named")
    return None


def open_lines(project: Path, show: int = 4, skip: set[str] | None = None) -> list[str]:
    """What other chats hold that this branch lacks, for boot: unsaved work
    first, then open branches. Silent when there is nothing."""
    project = Path(project)
    head = sha_of(project, "HEAD")
    kids = registered(project, head)
    lines = unmerged_lines(project) + saved_lines(project, head)
    me, named = current_branch(project), {str(r.get("branch")) for r in c.read_jsonl(project / UNMERGED)}
    rows, left = others(project, skip={me, release_branch(project), *kids, *named, *(skip or set())})
    went_on = [r for r, s in zip(rows, state_heads(project, [r["sha"] for r in rows])) if (n := _noted(project, r["name"], r["sha"], s)) and contains(project, head, n)]
    lines += [f"{r['name']} went on after this line had taken its work in: {r['commits']} commit(s) are missing here, the last {age(r['when'])} ago "
              f"(\"{c.clip(r['subject'], 50)}\"). He asked that chat for them: merge them before you build on (`git merge origin/{r['name']}`), or say why not" for r in went_on]
    rows, first = [r for r in rows if r not in went_on], []
    while rows and len(first) < show:  # squashed in by hand and changed again since: not missing. Only what is shown is looked at that closely
        r = rows.pop(0)
        first += [] if taken_in(project, head, r["sha"]) else [r]
    if first:
        # Asked where things stand, three chats of 22 December said "nothing since 5 December": this list held a branch of the 8th.
        # Work is compared with work: a last commit that only notes where things stand, or merges `main`, is none; what is not committed here is work of now, so nothing is newer.
        worked = lambda *which: int(out(project, "log", "-1", "--no-merges", "--format=%ct", *which, "--", ".", ":(exclude).brain") or 0)
        mine = 0 if any(not is_bookkeeping(f) for _, f in changed(project)) else worked("HEAD")
        newer = lambda when: ", newer than the work here" if 0 < mine < when else ""
        for r in first:
            r["when"] = worked(r["sha"], "^HEAD") or r["when"]
        shown = "; ".join(f"{r['name']} ({age(r['when'])} ago{newer(r['when'])}, {len(r['files'])} files, \"{c.clip(r['subject'], 50)}\")" for r in first)
        more = len(rows) + left
        lines.append(f"open branches with work this one lacks, not merged: {shown}" + (f"; +{more} more: `BRAIN branches`" if more > 0 else "")
                     + f". They may be other chats' unfinished work: only when the request is about it `BRAIN boot --restore --take {first[0]['name'] if len(first) == 1 and not more else '<branch>'}`")
    return lines


# ---------------------------------------------------------------- cli
def table(project: Path) -> list[str]:
    """Every open branch and snapshot, so nothing is lost in some chat."""
    project = Path(project)
    head = sha_of(project, "HEAD")
    kids = registered(project, head)
    rows, _ = others(project, limit=500, exact=True)
    all_ = remote_branches(project)
    lines = []
    for r in rows:
        note = f"auxiliary chat {kids[r['name']]}" if r["name"] in kids else ""
        if r["conflicts"]:
            note += ("; " if note else "") + "conflicts in " + _list(r["conflicts"], 3)
        lines.append(f"{r['name']}: {r['commits']} commits, {len(r['files'])} files, {age(r['when'])} ago" + (f" · {note}" if note else "")
                     + f" · {c.clip(r['subject'], 70)}")
    for w in wip_lines(project, head):
        lines.append(f"snapshot {(w.snapshot or w.sha)[:12]}: {'commits on no branch' if w.unpushed else 'uncommitted changes'}, "
                     f"{w.name or 'branch unknown'}{', folder ' + w.folder if w.folder else ''}, {age(w.when)} ago")
    here = current_branch(project) or "this commit"
    lines.append(f"{len(all_)} branches on the remote; {len(rows)} hold work that {here} lacks" if rows or lines else
                 f"nothing is missing: all {len(all_)} branches on the remote are in {here} or hold only bookkeeping")
    return lines


def cmd_branches(args) -> int:
    from .orient import check_project
    project = check_project(args.project)
    if project is None or not (project / ".git").exists():
        print("brain branches: run it inside the project, or pass --project")
        return 2
    problem = fetch(project)
    if problem:
        print(problem)
    for l in table(project):
        print(l)
    return 0


def register(sub) -> None:
    p = sub.add_parser("branches", help="every branch and snapshot that holds work this branch lacks, by content")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_branches)
