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


def fetch(project: Path, timeout: float = 120) -> str:
    """Bring every branch of the remote up to date; "" or one line saying why not."""
    if not has_remote(project):
        return ""
    r = run(project, "fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*", timeout=timeout)
    return "" if r.returncode == 0 else "could not reach the remote: " + c.clip(r.stderr, 120)


def related(project: Path, a: str, b: str) -> bool:
    """True when the two commits share history. A cloud clone can be cut off
    after some commits; then the missing history is fetched first."""
    if out(project, "merge-base", a, b):
        return True
    if out(project, "rev-parse", "--is-shallow-repository") != "true":
        return False
    for step in (["--deepen=300"], ["--deepen=3000"], ["--unshallow"]):
        run(project, "fetch", "-q", *step, "origin", timeout=300)
        if out(project, "merge-base", a, b):
            return True
    return False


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


def compare(project: Path, base: str, ref: str) -> Diff:
    """What ``ref`` would change in ``base``, by content."""
    if not base:
        files = _names(out(project, "ls-tree", "-r", "-z", "--name-only", ref))
        work = [f for f in files if not is_bookkeeping(f)]
        return Diff("work" if work else ("records" if files else "merged"), work, int(out(project, "rev-list", "--count", ref) or 0))
    if contains(project, base, ref):
        return Diff()
    n = int(out(project, "rev-list", "--count", f"{base}..{ref}") or 0)
    r = run(project, "merge-tree", "--write-tree", "--name-only", "-z", "--no-messages", base, ref, timeout=60)
    parts = r.stdout.split("\0")
    if r.returncode in (0, 1) and parts and re.fullmatch(r"[0-9a-f]{40,64}", parts[0].strip()):
        conflicts = _names("\0".join(parts[1:]))
        files = set(_names(out(project, "diff", "--name-only", "-z", f"{base}^{{tree}}", parts[0].strip()))) | set(conflicts)
    else:  # an older git, or no shared history: files this branch changed that still differ
        conflicts = []
        mb = out(project, "merge-base", base, ref)
        differ = set(_names(out(project, "diff", "--name-only", "-z", base, ref)))
        files = differ & set(_names(out(project, "diff", "--name-only", "-z", mb, ref))) if mb else differ
    if not files:
        return Diff("merged", [], n)
    brain = is_brain(project)
    work = sorted(f for f in files if not is_bookkeeping(f) and not (brain and f.startswith(BRAIN_RECORDS)))
    return Diff("work" if work else "records", work, n, sorted(conflicts))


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


def _cat(project: Path, specs: list[str]) -> list[str | None]:
    """The text of many "<commit>:<path>" in one git process."""
    if not specs:
        return []
    try:
        p = subprocess.run(["git", "-C", str(project), "cat-file", "--batch"], input="\n".join(specs).encode() + b"\n",
                           capture_output=True, timeout=60)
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
                     for k in ("updated", "branch", "session", "item")})
    return rows


def snapshot_info(project: Path, sha: str) -> dict:
    """A snapshot's own record: the commit it was taken on, branch and folder.
    Snapshots before 0.12 carry no record; their last parent is that commit."""
    raw = out(project, "log", "-1", "--format=%P%x00%ct%x00%B", sha)
    parents, when, body = (raw.split("\0", 2) + ["", ""])[:3]
    if not body.startswith(MARK):
        return {}
    t = dict(re.findall(r"^Brain-(Head|Branch|Folder|State): (.*)$", body, re.M))
    ps = parents.split()
    return {"sha": sha, "when": int(when or 0), "previous": ps[0] if len(ps) == 2 else "",
            "head": t.get("Head", ps[-1] if ps else ""), "branch": t.get("Branch", ""), "folder": t.get("Folder", ""),
            "state": t.get("State", ""), "new": "Head" in t}


def snapshot_changes(project: Path, info: dict) -> list[str]:
    """Files whose saved content differs from the commit the snapshot was taken on."""
    if not info.get("head") or info.get("state") == "clean":
        return []
    names = _names(out(project, "diff", "--name-only", "-z", "--no-renames", info["head"], info["sha"]))
    return [n for n in names if not left_out(n)]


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
            work = unpushed and compare(project, base, h).kind == "work"
            fresh = _missing(project, base, s, [f for f in files if not is_bookkeeping(f)])
            if not work and not fresh:
                continue
            lines.append(Line(s["branch"], h, h, s["when"], "saved snapshot", s["sha"] if files else "", s["folder"], bool(work),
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


def lead_line(project: Path, sid: str | None = None) -> Line | None:
    """The main chat's line of work that this checkout lacks, or None.

    In order: this chat's own snapshot (a restarted machine); the newest state
    file among the branches, or the newest snapshot holding work, whichever
    shows later life; with neither, the only open branch newer than this one."""
    head = sha_of(project, "HEAD")
    branches = remote_branches(project)
    states = state_heads(project, [b["sha"] for b in branches])
    here = state_heads(project, [head])[0] if head else {"updated": "", "branch": ""}
    head_time = int(out(project, "log", "-1", "--format=%ct", "HEAD") or 0) if head else 0
    names, open_names = {b["name"] for b in branches}, not_in(project, head)
    children = registered(project, head, *[b["sha"] for b, s in zip(branches, states) if s["branch"] == b["name"]][:3])

    best: Line | None = None
    dated = [(b, s) for b, s in zip(branches, states) if s["updated"] and b["name"] not in children
             # a branch cut from the main chat's carries a copy of its state file: not a line of its own
             and (not s["branch"] or s["branch"] == b["name"] or s["branch"] not in names)
             and _unix(s["updated"]) >= _unix(here["updated"]) and b["name"] in open_names]
    if dated:
        top = max(_unix(s["updated"]) for _, s in dated)
        tied = [(b, s) for b, s in dated if _unix(s["updated"]) == top]
        if top == _unix(here["updated"]) or len(tied) > 1:
            # Same date as this checkout or as each other: only a branch whose own
            # commits touched the brain's files is a main chat's.
            owned = [(b, s, int(out(project, "log", "-1", "--format=%ct", f"{head}..{b['sha']}" if head else b["sha"], "--",
                                    ".brain") or 0)) for b, s in tied]
            tied = [(b, s) for b, s, t in sorted(owned, key=lambda x: (x[1]["branch"] == x[0]["name"], x[2], x[0]["when"]), reverse=True)
                    if t or s["branch"] == b["name"]]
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
        ahead = w.unpushed and contains(project, w.sha, head)  # this checkout plus commits that reached no branch
        if w.when > (best.when if best else 0) and (ahead or w.when >= max(_unix(here["updated"]), head_time if w.unpushed else 0)):
            return w
        break
    if best:
        return best

    open_ = [b for b in branches if b["name"] in open_names - set(children) and (b["when"] >= head_time or contains(project, b["sha"], head))
             and compare(project, head, b["sha"]).kind == "work"]
    tops = [b for b in open_ if not any(o is not b and contains(project, o["sha"], b["sha"]) and o["sha"] != b["sha"] for o in open_)]
    if len({b["sha"] for b in tops}) == 1:
        b = tops[0]
        return Line(b["name"], b["ref"], b["sha"], b["when"], "only open branch")
    return None


def others(project: Path, base: str = "HEAD", skip: set[str] | None = None, limit: int = 40) -> tuple[list[dict], int]:
    """Branches that hold work ``base`` lacks, newest first, and how many of
    the remote's open branches were not looked at."""
    head = sha_of(project, base)
    rows, left = [], 0
    open_ = not_in(project, head) - (skip or set())
    for b in remote_branches(project):
        if b["name"] not in open_:
            continue
        if len(rows) >= limit:
            left += 1
            continue
        d = compare(project, head, b["sha"])
        if d.kind == "work":
            rows.append({**b, "commits": d.commits, "files": d.files, "conflicts": d.conflicts})
    return rows, left


# ---------------------------------------------------------------- merging
def _stage(project: Path, n: int, path: str) -> bytes:
    p = subprocess.run(["git", "-C", str(project), "show", f":{n}:{path}"], capture_output=True)
    return p.stdout if p.returncode == 0 else b""


def _union(project: Path, path: str) -> bytes:
    """Both sides' lines of an append-only file, each once, in git's order."""
    with tempfile.TemporaryDirectory() as td:
        names = []
        for n in (2, 1, 3):
            f = Path(td) / str(n)
            f.write_bytes(_stage(project, n, path))
            names.append(str(f))
        subprocess.run(["git", "merge-file", "--union", "-q", *names], capture_output=True)
        text = Path(names[0]).read_bytes()
    if path.endswith(".jsonl"):
        lines = [x for x in text.splitlines() if x.strip()]
        text = b"\n".join(dict.fromkeys(lines)) + (b"\n" if lines else b"")
    return text


def _features(project: Path, path: str) -> bytes | None:
    """features.json of both sides joined by id; a feature that passes on one
    side passes, since the merge holds that side's code. None when unreadable."""
    try:
        ours, theirs = (json.loads(_stage(project, n, path) or b"[]") for n in (2, 3))
    except ValueError:
        return None
    a = ours.get("features", []) if isinstance(ours, dict) else ours
    b = theirs.get("features", []) if isinstance(theirs, dict) else theirs
    if not isinstance(a, list) or not isinstance(b, list):
        return None
    by = {str(f.get("id")): f for f in a if isinstance(f, dict)}
    for f in b:
        if not isinstance(f, dict):
            continue
        if str(f.get("id")) in by:
            if f.get("passes") is True:
                by[str(f.get("id"))]["passes"] = True
        else:
            a.append(f)
    return (json.dumps(ours, indent=2, ensure_ascii=False) + "\n").encode()


def settle(project: Path) -> list[str]:
    """Settle the bookkeeping files of a stopped merge by rule and return the
    conflicts that are left, which are in the work itself."""
    theirs_newer = _unix(state_heads(project, ["MERGE_HEAD"])[0]["updated"]) > _unix(state_heads(project, ["HEAD"])[0]["updated"])
    left = []
    for path in _names(out(project, "diff", "--name-only", "--diff-filter=U", "-z")):
        if not is_bookkeeping(path):
            left.append(path)
            continue
        data = _features(project, path) if path == ".brain/features.json" else None
        if data is None and UNION.match(path):
            data = _union(project, path)
        if data is None:  # one position, not two: the later state file's side wins
            pick = 3 if theirs_newer else 2
            data = _stage(project, pick, path) or _stage(project, 5 - pick, path)
        (Path(project) / path).parent.mkdir(parents=True, exist_ok=True)
        (Path(project) / path).write_bytes(data)
        run(project, "add", "--", path)
    return left


def merge(project: Path, ref: str, message: str = "", ff: bool = True) -> tuple[bool, str]:
    """Merge ``ref`` into the checked-out branch: (done, one line). Conflicts
    in bookkeeping files are settled by rule. A conflict in the work itself
    is undone completely and its files are named."""
    head = sha_of(project, "HEAD")
    if head and contains(project, head, ref):
        return True, "already in this branch"
    if head and not related(project, "HEAD", ref):
        return False, "shares no history with this branch"
    args = ["merge", "--no-edit", *([] if ff else ["--no-ff"]), *(["-m", message] if message else []), ref]
    env = identity_env(project)
    r = run(project, *args, timeout=300, env=env)
    if r.returncode == 0:
        return True, "merged"
    if not sha_of(project, "MERGE_HEAD"):  # git refused before touching anything
        return False, c.clip((r.stderr or r.stdout).strip(), 200)
    left = settle(project)
    if not left:
        done = run(project, "commit", "-q", "--no-edit", "--no-verify", env=env, timeout=120)
        if done.returncode == 0:
            return True, "merged (bookkeeping files joined by rule)"
        left = ["the merge could not be committed: " + c.clip(done.stderr or done.stdout, 120)]
    run(project, "merge", "--abort")
    return False, "conflicts in " + ", ".join(left[:6]) + (f" (+{len(left) - 6})" if len(left) > 6 else "")


# ---------------------------------------------------------------- snapshots
HEAVY = {"node_modules", ".venv", "venv", "__pycache__", ".next", ".turbo", ".cache", ".pytest_cache", ".mypy_cache", ".gradle", "DerivedData"}
SECRET_FILE = re.compile(r"^(\.env(rc|\..+)?|\.dev\.vars(\..+)?|.*\.(pem|p12|pfx|key|keystore|jks)|id_(rsa|dsa|ecdsa|ed25519)|.*credentials.*\.json|service[-_]?account.*\.json|client[-_]?secret.*\.json|secrets\.toml|\.netrc|\.pypirc|\.git-credentials|\.npmrc\.local)$", re.I)
SAMPLE_FILE = re.compile(r"\.(example|sample|template|dist|test)$", re.I)
BIG = 10 * 1024 * 1024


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
    found = []
    try:
        for p in Path(project).resolve().parent.iterdir():
            if (p / ".git").exists() and out(p, "config", "--get", "remote.origin.url") == url:
                found.append(p)
    except OSError:
        pass
    return found


def _refused_files(project: Path, paths: list[tuple[str, str]]) -> dict[str, str]:
    """{path: why} of the changed files that must not be pushed: secrets, by
    name or by content, installed folders, and files over 10 MB."""
    no: dict[str, str] = {}
    for code, path in paths:
        if "D" in code:
            continue
        why = left_out(path)
        f = Path(project) / path
        try:
            if not why and f.is_file() and not f.is_symlink():
                size = f.stat().st_size
                if size > BIG:
                    why = f"{size // (1024 * 1024)} MB"
                elif size < 1_000_000 and c.secret_shapes(f.read_text(encoding="utf-8", errors="ignore")):
                    before = out(project, "show", f"HEAD:{path}")
                    why = "" if before and c.secret_shapes(before) else "may hold a secret"
        except OSError:
            why = why or "unreadable"
        if why:
            no[path] = why
    return no


def snapshot(project: Path, sid: str | None = None) -> str:
    """Push the working folder as it is (tracked and untracked files) to this
    chat's side branch, without touching HEAD, the index or a real branch.
    Returns a short note, or "" when there was nothing to say.

    Each snapshot records the commit, branch and folder it was taken on, and
    its parents are the previous snapshot and that commit, so commits no
    branch has are saved with it. When everything is committed and pushed, one
    last snapshot says so: the next chat then knows nothing is missing. The
    message asks hosting services not to build it."""
    project = Path(project)
    ref = wip_ref(sid, project)
    head = sha_of(project, "HEAD")
    paths = changed(project)
    refused = _refused_files(project, paths)
    dirty = [p for _, p in paths if p not in refused]
    on_remote = bool(head) and _on_real_branch(project, head)
    last = sha_of(project, f"refs/remotes/origin/{ref}") or sha_of(project, f"refs/heads/{ref}")
    before = snapshot_info(project, last) if last else {}
    clean = not dirty and (on_remote or not has_remote(project))
    if clean and (not before or (before.get("state") == "clean" and before.get("head") == head)):
        return ""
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
            for p in refused:  # a refused file keeps its committed version
                run(project, "reset", "-q", "HEAD", "--", f":(literal){p}", env=env) if head else run(
                    project, "rm", "-q", "--cached", "--ignore-unmatch", "--", f":(literal){p}", env=env)
            tree = run(project, "write-tree", env=env).stdout.strip()
        if not tree:
            return "snapshot not saved (no tree)"
        if last and before.get("head") == head and tree == out(project, "rev-parse", f"{last}^{{tree}}") and \
                (before.get("state") == "clean") == clean:
            return _refused_note(refused)
        body = (f"{MARK} [skip ci] ({c.now_iso()})\n\nBrain-Head: {head}\nBrain-Branch: {current_branch(project)}\n"
                f"Brain-Folder: {project.resolve().name}\nBrain-State: {'clean' if clean else 'unsaved'}\n")
        for attempt in (1, 2):
            parents = [y for p in dict.fromkeys(x for x in (last, head) if x) for y in ("-p", p)]
            made = run(project, "commit-tree", tree, *parents, env=env, text_in=body)
            commit = made.stdout.strip()
            if made.returncode != 0 or not commit:
                return "snapshot not saved (" + c.clip(made.stderr, 80) + ")"
            run(project, "update-ref", f"refs/heads/{ref}", commit)
            if not has_remote(project):
                return f"work saved locally as {ref} (no remote)" + _refused_note(refused, "; ")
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
    return f"unsaved work pushed as a snapshot to {ref}" + _refused_note(refused, "; ")


def _refused_note(refused: dict[str, str], lead: str = "") -> str:
    shown = {p: w for p, w in refused.items() if w != "installed or generated"}
    if not shown:
        return ""
    names = ", ".join(f"{p} ({w})" for p, w in list(shown.items())[:3]) + (f" +{len(shown) - 3}" if len(shown) > 3 else "")
    return f"{lead}left out: {names}"


def apply_unsaved(project: Path, info: dict) -> tuple[list[str], list[str]]:
    """Put a snapshot's uncommitted changes back into the working folder:
    (files restored, files left). A file is restored only when nobody changed
    it since the snapshot was taken; the rest is named, never overwritten."""
    files = [f for f in snapshot_changes(project, info)]
    done, left = [], []
    dirty = {p for _, p in changed(project)}
    for f in files:
        if _same_blob(project, "HEAD", info["sha"], f):
            continue
        if f in dirty or not _same_blob(project, "HEAD", info["head"], f):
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


def restore(project: Path, sid: str | None = None, take: str | None = None, fetched: bool = False) -> list[str]:
    """Bring the main chat's line of work into the checked-out branch and say
    in a few lines what was done. ``take`` names a branch or a snapshot to use
    instead of the one found. Nothing is forced and nothing uncommitted is
    overwritten."""
    project = Path(project)
    said = []
    if not fetched:
        problem = fetch(project)
        if problem:
            said.append(problem)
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
    if line is None:
        return said
    work_dirty = [p for code, p in changed(project) if code != "??" and not is_bookkeeping(p)]
    title = line.name or f"work of an earlier chat ({line.sha[:9]})"
    if work_dirty and not contains(project, sha_of(project, "HEAD"), line.sha):
        return said + [f"not restored: {_list(work_dirty)} changed here and not committed; commit, then `BRAIN boot --restore`"]
    head = sha_of(project, "HEAD")
    if not (head and contains(project, head, line.sha)):
        books = [p for code, p in changed(project) if code != "??" and is_bookkeeping(p)]
        if books:  # a request saved a moment ago must not stop the merge
            run(project, "add", "--", *books)
            run(project, "commit", "-q", "--no-verify", "-m", "chore(brain): checkpoint", "--", *books, env=identity_env(project))
        n = out(project, "rev-list", "--count", f"HEAD..{line.sha}") if head else out(project, "rev-list", "--count", line.sha)
        ok, why = merge(project, line.ref)
        if not ok:
            return said + [f"NOT restored: {title} ({n} commits, {age(line.when)} ago): {why}. Merge it by hand: `git merge {line.ref}`"]
        said.append(f"restored: {title}, {n} commit(s), last saved {age(line.when)} ago"
                    + (" (they were on no branch, only in a snapshot)" if line.unpushed else "")
                    + (f"; {why}" if "joined" in why else ""))
        if not line.unpushed and int(c.now().timestamp()) - line.when < RECENT_MINUTES * 60:
            said.append("its chat was active minutes ago: if that chat is still open, only one of the two may merge and release")
    if line.snapshot:
        done, left = apply_unsaved(project, snapshot_info(project, line.snapshot))
        if done:
            said.append(f"restored unsaved changes, not committed yet: {_list(done)}")
        if left:
            said.append(f"older unsaved versions of {_list(left)} were left alone (the files changed since): `git diff HEAD {line.snapshot[:12]} -- <file>`")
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
        return Line(take, ref, sha, int(out(project, "log", "-1", "--format=%ct", sha) or 0), "named")
    return None


def open_lines(project: Path, show: int = 4, skip: set[str] | None = None) -> list[str]:
    """What other chats hold that this branch lacks, for boot: unsaved work
    first, then open branches. Silent when there is nothing."""
    project = Path(project)
    head = sha_of(project, "HEAD")
    kids = registered(project, head)
    lines = []
    for w in wip_lines(project, head)[:2]:
        what = "commits on no branch" if w.unpushed else "uncommitted changes"
        lines.append(f"saved but not here: {what} from {w.name or 'an earlier chat'}, {age(w.when)} ago"
                     + (f", folder {w.folder}" if w.folder else "") + f". Look: `git diff HEAD...{(w.snapshot or w.sha)[:12]} --stat`; "
                     f"bring in: `BRAIN boot --restore --take {(w.snapshot or w.sha)[:12]}`")
    me = current_branch(project)
    rows, left = others(project, skip={me, *kids, *(skip or set())})
    if rows:
        shown = "; ".join(f"{r['name']} ({age(r['when'])} ago, {len(r['files'])} files, \"{c.clip(r['subject'], 50)}\")" for r in rows[:show])
        more = len(rows) - show + left
        lines.append(f"open branches with work this one lacks, not merged: {shown}" + (f"; +{more} more: `BRAIN branches`" if more > 0 else "")
                     + ". They may be other chats' unfinished work: merge one only when the request is about it")
    return lines


# ---------------------------------------------------------------- cli
def table(project: Path) -> list[str]:
    """Every open branch and snapshot, so nothing is lost in some chat."""
    project = Path(project)
    head = sha_of(project, "HEAD")
    kids = registered(project, head)
    rows, _ = others(project, limit=500)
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
