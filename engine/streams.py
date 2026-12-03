"""Parallel chats on one project: a small registry and a board derived from git.

Why: the brain's first large project ran up to 15 chats on 100 branches and
kept a stream table, a branch register, an open-requests file and a board by
hand. Every one of them was wrong within two days (a lead three leads old,
finished work called "not merged" because it was measured against a frozen
branch, seven requests nobody answered). So the only hand-edited state is
``.brain/streams.json``, written only by this command, and everything the
board says is read from git each time it is asked. Nothing derived is stored
except ``BOARD.md``, which says it is generated and is rewritten on every run.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import statistics
import subprocess
from pathlib import Path

from . import common as c

DEFAULT_CAP = 4
COORDINATOR_FROM = 3  # builder chats from which a coordinator chat pays for itself (the lead's own board serves fewer)
STALE_PROGRESS_HOURS = 2  # a tip this much newer than the last Progress line means progress is not being recorded
STALE_TIP_HOURS = 24
FAR_BEHIND = 50
MIN_LEDGER_ROWS = 5
BOOKKEEPING_FILES = ("STATUS.md", "NEEDS_YOU.md")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$")

RULES = (
    "Work only on branch {branch}.",
    "Change only the paths under Owns; a change outside them goes to the lead as a patch file in .brain/streams/patches/{id}-<n>-<what>.patch.",
    "Merge the integration branch {integration} before each item.",
    "Commit finished items as '{id} accepted: <item>' and only after the item's check passes on a clean checkout of that commit; anything else is 'WIP (not accepted)'.",
    "Append one line to Progress after each item and push.",
    "The board reads your branch, so a merge, a push or an accepted item needs no message; message the lead or the coordinator only for a decision, a conflict or a change that breaks other chats.",
    "Write times in UTC.",
)
# The third role of a programme (method/streams.md): a chat that builds
# nothing and keeps the others in step. On the first large project it caught
# every ownership break within the hour, and also spent most of its turns
# relaying what git already showed; these rules keep the first and drop the second.
COORD_RULES = (
    "Work only on branch {branch}. You build nothing: change no product file; your branch holds only your notes under .brain/streams/.",
    "Each round: run `brain stream board --fetch` and act only on what it flags: an edit outside owned paths, two chats changing one file, an unanswered request, commits without a Progress line, a chat far behind {integration}.",
    "Read status from git. Do not ask a chat whether it merged or pushed, and do not pass on what the board already shows: each message is a paid turn in every chat it reaches.",
    "Send the lead the output of `brain stream board --digest` once per round, and at once for a conflict or a failing check nobody owns. Decisions are the lead's; you route them and record the ruling.",
    "When a chat is replaced, run `brain stream set <ID> --session <new>` and pass on what its handoff check prints.",
    "After a usage pause every chat looks stale: wake them, do not chase them.",
    "Append one line to Progress after each round and push. Write times in UTC.",
)
ROLES = ("builder", "coordinator")


def role_of(s: dict) -> str:
    return s.get("role") or "builder"


# ---------------------------------------------------------------- registry
def registry_path(project: Path) -> Path:
    return Path(project) / ".brain" / "streams.json"


def streams_dir(project: Path) -> Path:
    return Path(project) / ".brain" / "streams"


def patches_dir(project: Path) -> Path:
    return streams_dir(project) / "patches"


def load(project: Path) -> dict:
    """The registry, or {} when there is none (or it cannot be read)."""
    data = c.read_json(registry_path(project), {})
    if not isinstance(data, dict):
        return {}
    data.setdefault("streams", [])
    return data


def save(project: Path, reg: dict) -> None:
    c.write_json(registry_path(project), reg)


def open_streams(project: Path) -> list[dict]:
    return [s for s in load(project).get("streams", []) if s.get("status", "open") == "open"]


def find(reg: dict, sid: str) -> dict | None:
    hits = [s for s in reg.get("streams", []) if s.get("id") == sid]
    opened = [s for s in hits if s.get("status", "open") == "open"]
    return (opened or hits or [None])[-1]


# ---------------------------------------------------------------- paths
def parts(path: str) -> list[str]:
    p = str(path).strip().replace("\\", "/")
    return [x for x in p.split("/") if x and x != "."]


def overlaps(a: str, b: str) -> bool:
    """One path is a prefix of the other on whole components: src/a and src/ab
    do not overlap, src/a/ and src/a/x/ do."""
    pa, pb = parts(a), parts(b)
    n = min(len(pa), len(pb))
    return pa[:n] == pb[:n]


def under(path: str, owns: list[str]) -> bool:
    pp = parts(path)
    return any(pp[:len(parts(o))] == parts(o) for o in owns)


def is_bookkeeping(path: str) -> bool:
    """Files that record the work. The manifest and the project's own tools
    are not among them (``state.is_bookkeeping``): a stream that changes a
    gate command changes what green means, and the board must show it."""
    from .state import is_bookkeeping as records
    return records(path)


def owns_conflict(reg: dict, owns: list[str], skip_id: str = "") -> str:
    """'<path> overlaps stream X (<its path>)' for the first clash, or ""."""
    for s in reg.get("streams", []):
        if s.get("status", "open") != "open" or s.get("id") == skip_id:
            continue
        for mine in owns:
            for theirs in s.get("owns", []):
                if overlaps(mine, theirs):
                    return f"{mine} overlaps stream {s['id']} ({theirs})"
    return ""


def owner_of(project: Path, path: str) -> dict | None:
    best, depth = None, -1
    for s in open_streams(project):
        for o in s.get("owns", []):
            if under(path, [o]) and len(parts(o)) > depth:
                best, depth = s, len(parts(o))
    return best


# ---------------------------------------------------------------- git
def git_raw(project: Path, *args: str) -> tuple[int, str, str]:
    """(exit, stdout, stderr). Paths come back as written (``core.quotepath``
    off): git otherwise quotes and escapes a name such as ``señal``, and a
    quoted name never matches the paths a stream owns."""
    try:
        r = subprocess.run(["git", "-C", str(project), "-c", "core.quotepath=off", *args],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return 1, "", str(e)
    return r.returncode, r.stdout.rstrip(), r.stderr.rstrip()


def git(project: Path, *args: str) -> tuple[int, str]:
    code, out, err = git_raw(project, *args)
    return code, (out if code == 0 else err)


def resolve_ref(project: Path, branch: str, local_ahead: bool = False) -> str:
    """origin/<branch> when it exists (what other chats pushed), else the
    local branch, else "". With ``local_ahead`` (the integration branch, which
    the lead merges into here), the local branch wins when it already holds
    everything pushed: a merge the lead has not pushed yet still counts, or
    the board calls merged work unmerged until the push."""
    if not branch:
        return ""
    remote, local = f"refs/remotes/origin/{branch}", f"refs/heads/{branch}"
    have = [r for r in (remote, local) if git(project, "rev-parse", "--verify", "--quiet", r)[0] == 0]
    if local_ahead and len(have) == 2 and git(project, "merge-base", "--is-ancestor", remote, local)[0] == 0:
        return local
    return have[0] if have else ""


def commit_info(project: Path, ref: str) -> tuple[str, int]:
    code, out = git(project, "log", "-1", "--format=%h %ct", ref)
    if code or not out:
        return "", 0
    h, t = out.split()
    return h, int(t)


def ahead_commits(project: Path, base: str, tip: str) -> list[dict]:
    """The stream's own commits: in tip, not in base, oldest first. Merges
    are left out; merging the integration branch is the rule, not new work."""
    code, out = git(project, "log", "--reverse", "--no-merges", "--format=%h%x1f%ct%x1f%s", f"{base}..{tip}")
    if code:
        return []
    rows = []
    for line in out.splitlines():
        bits = line.split("\x1f")
        if len(bits) == 3:
            rows.append({"hash": bits[0], "time": int(bits[1]), "subject": bits[2]})
    return rows


def in_by_content(project: Path, base: str, tip: str) -> bool:
    """True when merging ``tip`` into ``base`` would change nothing: base
    already holds that work, though not its commits (a squash merge)."""
    code, out, _ = git_raw(project, "merge-tree", "--write-tree", base, tip)
    if code or not out:
        return False  # a conflict, or a git too old to say
    code, tree = git(project, "rev-parse", f"{base}^{{tree}}")
    return code == 0 and out.splitlines()[0].strip() == tree


def unmerged_commits(project: Path, base: str, tip: str) -> list[dict]:
    """Commits of tip whose work is not in base. Ancestry alone is not
    enough: the merge button most used from a phone squashes, and a squashed,
    rebased or cherry-picked commit is in the branch without being an
    ancestor. Such work once stayed "waiting" for good, and the only way to
    close its stream was the flag that skips the check."""
    rows = ahead_commits(project, base, tip)
    if not rows or in_by_content(project, base, tip):
        return []
    code, out = git(project, "cherry", base, tip)
    same = [l[2:].strip() for l in out.splitlines() if l.startswith("- ")] if code == 0 else []
    return [r for r in rows if not any(full.startswith(r["hash"]) for full in same)]


def count(project: Path, rng: str) -> int:
    code, out = git(project, "rev-list", "--count", rng)
    return int(out) if code == 0 and out.isdigit() else 0


def changed_files(project: Path, base: str, tip: str) -> list[str]:
    code, mb = git(project, "merge-base", base, tip)
    if code or not mb:
        return []
    code, out = git(project, "diff", "--name-only", f"{mb}..{tip}")
    return [l.strip() for l in out.splitlines() if l.strip()] if code == 0 else []


def show(project: Path, ref: str, path: str) -> str:
    code, out = git(project, "show", f"{ref}:{path}")
    return out if code == 0 else ""


def accepted(subject: str, sid: str) -> bool:
    return re.match(rf"^{re.escape(sid)} accepted\b", subject) is not None


# ---------------------------------------------------------------- brief
def brief_text(s: dict, integration: str) -> str:
    coordinator = role_of(s) == "coordinator"
    rules = "\n".join(f"- {r.format(branch=s['branch'], id=s['id'], integration=integration)}"
                      for r in (COORD_RULES if coordinator else RULES))
    owns = "\n".join(f"- {o}" for o in s.get("owns", [])) or "- nothing: you coordinate, you do not build"
    return (f"# {s['id']}: {s.get('title', '')}\n\n## Goal\n\n{s.get('title', '')}\n\n## Owns\n\n{owns}\n\n"
            f"## Rules\n\n{rules}\n\n## Items\n\n\n## Progress\n\n\n## For the lead\n\n")


def refresh_brief(project: Path, s: dict, integration: str) -> bool:
    """Rewrite the Owns and Rules sections of an existing brief from the
    registry and leave the rest (goal, items, progress, requests) as written.
    The chat reads its brief, so a brief that still names the old integration
    branch or the old paths sends it to the wrong place."""
    path = streams_dir(project) / f"{s['id']}.md"
    old = c.read_text(path)
    if not old.strip():
        return False
    fresh = sections(brief_text(s, integration))
    out, skip = [], False
    for line in old.splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
            skip = name in ("owns", "rules")
            out.append(line)
            if skip:
                out += [""] + [l for l in fresh.get(name, []) if l.strip()] + [""]
            continue
        if not skip:
            out.append(line)
    new = "\n".join(out).rstrip("\n") + "\n"
    if new == old:
        return False
    c.write_text(path, new)
    return True


def sections(text: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    cur = ""
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip().lower()
            out.setdefault(cur, [])
        elif cur:
            out[cur].append(line)
    return out


def parse_when(text: str) -> dt.datetime | None:
    """A Progress line's date. A bare date counts as the end of that day, so a
    chat that writes only dates is not called stale on the day it worked."""
    tok = text.split()[0] if text.split() else ""
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", tok):
            d = dt.datetime.fromisoformat(tok) + dt.timedelta(hours=23, minutes=59, seconds=59)
        else:
            d = dt.datetime.fromisoformat(tok.replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def read_brief(text: str) -> dict:
    sec = sections(text)
    prog = [l[2:].strip() for l in sec.get("progress", []) if l.startswith("- ")]
    reqs = [l[6:].strip() for l in sec.get("for the lead", []) if l.startswith("- [ ]")]
    return {"progress": prog, "requests": reqs}


# ---------------------------------------------------------------- board
def age(seconds: float) -> str:
    h = seconds / 3600
    if h < 1:
        return "<1h"
    return f"{int(h)}h" if h < 48 else f"{int(h // 24)}d"


def patch_owner(name: str, ids: list[str]) -> str:
    """The stream a patch file belongs to: the longest id the name starts
    with (`A-2-1-x.patch` is stream A-2's when both A and A-2 exist)."""
    hits = [i for i in ids if name.startswith(f"{i}-")]
    return max(hits, key=len) if hits else ""


PATCHES = ".brain/streams/patches"


def _tree_patches(project: Path, ref: str, sub: str = "") -> set[str]:
    code, out = git(project, "ls-tree", "--name-only", f"{ref}:{PATCHES}/{sub}")
    return {n for n in out.splitlines() if n.endswith(".patch")} if code == 0 else set()


def patch_sources(project: Path, int_ref: str) -> dict[str, str]:
    """{patch name: where it waits}: "" for the patches folder of this
    checkout, else the ref that holds it. A stream delivers a patch by
    committing it on its own branch (it must not push the integration
    branch), so the open streams' branches are read as well as the
    integration branch. A name already under applied/ or refused/ is done."""
    d = patches_dir(project)
    here = {p.name for p in d.iterdir() if p.is_file() and p.name.endswith(".patch")} if d.is_dir() else set()
    done = set()
    for sub in ("applied", "refused"):
        if (d / sub).is_dir():
            done |= {p.name for p in (d / sub).iterdir() if p.name.endswith(".patch")}
        if int_ref:
            done |= _tree_patches(project, int_ref, sub + "/")
    found = {n: "" for n in here}
    refs = [int_ref] if int_ref else []
    try:
        refs += [resolve_ref(project, s.get("branch", "")) for s in open_streams(project)]
    except Exception:
        pass
    for ref in [r for r in refs if r]:
        for n in _tree_patches(project, ref):
            if ref == int_ref and n not in here and (d / n).parent.is_dir() and _deleted_here(project, n):
                continue  # moved away in this checkout, not committed yet
            found.setdefault(n, ref)
    return {n: where for n, where in found.items() if n not in done or n in here}


def _deleted_here(project: Path, name: str) -> bool:
    code, out = git(project, "status", "--porcelain", "--", f"{PATCHES}/{name}")
    return code == 0 and out[:2].strip() == "D"


def waiting_patches(project: Path, int_ref: str, sid: str = "", ids: list[str] | None = None) -> list[str]:
    names = set(patch_sources(project, int_ref))
    return sorted(n for n in names if not sid or patch_owner(n, ids or [sid]) == sid)


def stream_view(project: Path, s: dict, int_ref: str, now: float, ids: list[str] | None = None) -> dict:
    sid, branch = s["id"], s.get("branch", "")
    v = {"id": sid, "branch": branch, "owns": s.get("owns", []), "found": False, "ref": "", "tip": "", "tip_age": "",
         "behind": 0, "ahead": 0, "waiting": [], "outside": [], "overlap": {}, "progress": "none", "stale": "",
         "requests": [], "patches": waiting_patches(project, int_ref, sid, ids), "changed": [],
         "wake": s.get("wake", ""), "role": role_of(s)}
    ref = resolve_ref(project, branch)
    if not ref:
        return v
    v.update(found=True, ref=ref)
    tip, tip_time = commit_info(project, ref)
    v["tip"], v["tip_age"] = tip, age(now - tip_time)
    if int_ref:
        v["behind"] = count(project, f"{ref}..{int_ref}")
        ahead = unmerged_commits(project, int_ref, ref)
        v["ahead"] = len(ahead)
        v["waiting"] = [a for a in ahead if accepted(a["subject"], sid)]
        changed = changed_files(project, int_ref, ref) if ahead else []
        v["changed"] = [f for f in changed if not is_bookkeeping(f)]
        v["outside"] = [f for f in v["changed"] if not under(f, v["owns"])]
        own_time = max((a["time"] for a in ahead), default=0)
    else:
        own_time = 0
    brief = read_brief(show(project, ref, f".brain/streams/{sid}.md"))
    v["requests"] = brief["requests"]
    last = parse_when(brief["progress"][-1]) if brief["progress"] else None
    if last:
        v["progress"] = age(max(0.0, now - last.timestamp()))
        if own_time - last.timestamp() > STALE_PROGRESS_HOURS * 3600:
            v["stale"] = "commits since the last Progress line"
    elif brief["progress"]:
        v["progress"] = "undated"
    if not v["stale"] and now - tip_time > STALE_TIP_HOURS * 3600:
        v["stale"] = f"no commit for {age(now - tip_time)}"
    return v


def find_overlaps(views: list[dict]) -> None:
    for v in views:
        for w in views:
            if w is v:
                continue
            both = sorted(set(v["changed"]) & set(w["changed"]))
            if both:
                v["overlap"][w["id"]] = both


def next_action(data: dict) -> str:
    views = data["streams"]
    if not data.get("integration_found", True):
        return f"the integration branch {data['integration']} was not found: create or push it, or fix it with brain stream init --force"
    for v in views:
        if not v["found"]:
            if not data.get("fetched"):
                return f"{v['id']}: branch {v['branch']} is not in this checkout; run the board with --fetch before deciding anything"
            return f"{v['id']}: branch {v['branch']} is not on the remote; its chat pushes it, or the stream is closed"
    for v in views:
        if v["outside"]:
            return f"{v['id']} changed {v['outside'][0]} outside its paths: have it sent to the lead as a patch, or move ownership"
    for v in views:
        if v["overlap"]:
            other, files = next(iter(v["overlap"].items()))
            return f"{v['id']} and {other} both change {files[0]}: decide one owner before either merges"
    waiting = sorted((v for v in views if v["waiting"]), key=lambda v: v["waiting"][0]["time"])
    if waiting:
        v = waiting[0]
        return f"merge {v['id']}'s accepted work into {data['integration']} ({len(v['waiting'])} commit(s), oldest {c.clip(v['waiting'][0]['subject'], 50)})"
    for v in views:
        if v["requests"]:
            return f"answer {v['id']}'s request: {c.clip(v['requests'][0], 70)}"
    if data.get("patches"):
        return f"a patch waits for the lead: brain stream patch {data['patches'][0]} --apply, or --refuse \"<why>\""
    for v in views:
        if v["stale"]:
            return f"{v['id']} looks stale ({v['stale']}): ask its chat for a Progress line or close it"
    for v in views:
        if v["behind"] > FAR_BEHIND:
            return f"{v['id']} is {v['behind']} commits behind {data['integration']}: it should merge the integration branch"
    return "nothing urgent"


def board(project: Path, fetch: bool = False) -> dict:
    """The derived structure. Reads git only; writes nothing."""
    project = Path(project)
    reg = load(project)
    data = {"integration": reg.get("integration", ""), "cap": reg.get("cap", DEFAULT_CAP), "fetch": "", "streams": []}
    if fetch:
        code, _ = git(project, "fetch", "--quiet", "origin")
        data["fetch"] = "" if code == 0 else "fetch from origin failed; the board shows what is already here"
    int_ref = resolve_ref(project, data["integration"], True)
    data["integration_found"] = bool(int_ref)
    data["integration_ref"] = int_ref
    now = c.now().timestamp()
    tip, t = commit_info(project, int_ref) if int_ref else ("", 0)
    data["tip"], data["tip_age"] = tip, (age(now - t) if tip else "")
    live = open_streams(project)
    ids = [s["id"] for s in live]
    if fetch:  # a single-branch or shallow clone does not follow other branches by itself
        for b in [data["integration"]] + [s.get("branch", "") for s in live]:
            if b and git(project, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{b}")[0] != 0:
                git(project, "fetch", "--quiet", "origin", f"+refs/heads/{b}:refs/remotes/origin/{b}")
        int_ref = resolve_ref(project, data["integration"], True)
        data["integration_found"], data["integration_ref"] = bool(int_ref), int_ref
        tip, t = commit_info(project, int_ref) if int_ref else ("", 0)
        data["tip"], data["tip_age"] = tip, (age(now - t) if tip else "")
    data["fetched"] = bool(fetch)
    data["streams"] = [stream_view(project, s, int_ref, now, ids) for s in live]
    find_overlaps(data["streams"])
    data["open"] = sum(1 for v in data["streams"] if v["role"] != "coordinator")
    data["coordinator"] = next((v["id"] for v in data["streams"] if v["role"] == "coordinator"), "")
    data["patches"] = waiting_patches(project, int_ref)
    waits = [w["time"] for v in data["streams"] for w in v["waiting"]]
    released = [parse_when(str(r.get("at", ""))) for r in c.read_jsonl(project / ".brain" / "log" / "releases.jsonl")]
    released = [r.timestamp() for r in released if r]
    data["lane"] = {"waiting": len(waits), "oldest": age(max(0.0, now - min(waits))) if waits else "",
                    "last_release": age(max(0.0, now - max(released))) if released else ""}
    data["next"] = next_action(data)
    return data


def failing(data: dict) -> bool:
    return not data.get("integration_found", True) or any(
        not v["found"] or v["waiting"] or v["outside"] or v["overlap"] for v in data["streams"])


def stream_lines(v: dict) -> list[str]:
    if not v["found"]:
        return [f"{v['id']} {v['branch']}: branch not found here"]
    head = f"{v['id']} {v['branch']}: tip {v['tip']} {v['tip_age']} old, behind {v['behind']}, ahead {v['ahead']}, progress {v['progress']}"
    if v["stale"]:
        head += f", stale ({v['stale']})"
    bits = []
    if v["outside"]:
        bits.append(f"outside {len(v['outside'])}: " + ", ".join(v["outside"][:3]))
    for other, files in v["overlap"].items():
        bits.append(f"overlap with {other}: " + ", ".join(files[:3]))
    if v["waiting"]:
        bits.append(f"waiting {len(v['waiting'])}: " + "; ".join(c.clip(w["subject"], 60) for w in v["waiting"][:3]))
    if v["requests"]:
        bits.append(f"requests {len(v['requests'])}, oldest: {c.clip(v['requests'][0], 60)}")
    if v["patches"]:
        bits.append(f"patches {len(v['patches'])}")
    if v.get("wake"):
        bits.append(f"wake-up {c.clip(v['wake'], 40)}")
    return [head] + (["  " + " | ".join(bits)] if bits else [])


def board_lines(data: dict) -> list[str]:
    where = f"{data['tip']} {data['tip_age']} old" if data.get("integration_found", True) and data.get("tip") else "branch not found"
    lines = [f"integration {data['integration']} ({where}); {data['open']} open of {data['cap']}"
             + (f", coordinator {data['coordinator']}" if data.get("coordinator") else "")]
    if data.get("fetch"):
        lines.append(data["fetch"])
    lane = lane_line(data)
    if lane:
        lines.append(lane)
    for v in data["streams"]:
        lines += stream_lines(v)
    lines.append(f"next: {data['next']}")
    return lines


def lane_line(data: dict) -> str:
    """The integration lane: what waits to merge and when the owner last got a
    release. On the first large project eight builders and a coordinator kept
    every chat busy for 33 hours and no build reached the owner: the one lane
    through the lead's merge and gate was the limit, and nothing showed it."""
    lane = data.get("lane") or {}
    bits = []
    if lane.get("waiting"):
        bits.append(f"{lane['waiting']} accepted item(s) wait to merge, oldest {lane['oldest']}")
    if lane.get("last_release"):
        bits.append(f"last release {lane['last_release']} ago")
    return "lane: " + "; ".join(bits) if bits else ""


def digest_lines(data: dict) -> list[str]:
    """What the lead needs from a round, in at most six lines: work ready to
    merge, conflicts, what waits on the lead, which chats need a word, and the
    lane. Everything here is read from git, so nobody has to report it."""
    views = data["streams"]
    lines = []
    ready = [v for v in views if v["waiting"]]
    if ready:
        lines.append("merge-ready: " + ", ".join(f"{v['id']} ({len(v['waiting'])})" for v in ready)
                     + f"; oldest waits {data['lane']['oldest']}")
    clashes = [f"{v['id']} changed {v['outside'][0]} outside its paths" + (f" (+{len(v['outside']) - 1})" if len(v["outside"]) > 1 else "")
               for v in views if v["outside"]]
    seen = set()
    for v in views:
        for other, files in v["overlap"].items():
            pair = tuple(sorted((v["id"], other)))
            if pair not in seen:
                seen.add(pair)
                clashes.append(f"{pair[0]} and {pair[1]} both change {files[0]}")
    if clashes:
        lines.append("conflicts: " + "; ".join(clashes[:4]) + (f"; and {len(clashes) - 4} more" if len(clashes) > 4 else ""))
    asks = [(v["id"], r) for v in views for r in v["requests"]]
    waiting_lead = []
    if asks:
        waiting_lead.append(f"{len(asks)} request(s), first from {asks[0][0]}: {c.clip(asks[0][1], 70)}")
    if data.get("patches"):
        waiting_lead.append(f"{len(data['patches'])} patch(es) to apply or refuse")
    if waiting_lead:
        lines.append("for the lead: " + "; ".join(waiting_lead))
    tell = []
    for v in views:
        if not v["found"]:
            tell.append(f"{v['id']} push its branch")
        elif v["stale"]:
            tell.append(f"{v['id']} add a Progress line ({v['stale']})")
        elif v["behind"] > FAR_BEHIND:
            tell.append(f"{v['id']} merge {data['integration']} ({v['behind']} behind)")
    if tell:
        lines.append("needs a word: " + "; ".join(tell[:5]))
    lane = data.get("lane") or {}
    if lane.get("last_release"):
        lines.append(f"lane: last release {lane['last_release']} ago")
    if not (ready or clashes or waiting_lead or tell):
        lines.insert(0, "nothing for the lead: no accepted work waits, no conflicts, no requests, no chat needs a word")
    return lines


def handoff_lines(v: dict, integration: str) -> list[str]:
    """What a successor chat would lose or trip over, from the stream's branch."""
    if not v["found"]:
        return [f"branch {v['branch']} is not here: fetch it, or the earlier chat never pushed"]
    out = []
    if v["stale"].startswith("commits"):
        out.append("there are commits since the last Progress line: the successor starts from Progress, so that work would be done twice")
    if v["progress"] == "none":
        out.append("the brief has no Progress line: the successor cannot tell what is done")
    if v["outside"]:
        out.append(f"{len(v['outside'])} change(s) outside the owned paths are on the branch (first: {v['outside'][0]})")
    if v["requests"]:
        out.append(f"{len(v['requests'])} request(s) to the lead are unanswered")
    if v["patches"]:
        out.append(f"{len(v['patches'])} patch(es) from this stream wait for the lead")
    if v["behind"]:
        out.append(f"the branch is {v['behind']} commit(s) behind {integration}: merge it before the first item")
    if v["ahead"] and not v["waiting"]:
        out.append(f"{v['ahead']} commit(s) on the branch are not accepted work: the successor decides whether to finish or drop them")
    return out


def write_board(project: Path, lines: list[str]) -> None:
    text = f"Generated by `brain stream board` at {c.now_iso()}; do not edit, it is rewritten on every run.\n\n" + "\n".join(lines) + "\n"
    c.write_text(streams_dir(project) / "BOARD.md", text)


def boot_line(project: Path) -> str:
    """One line for `brain boot`, or "" without a registry. Never raises."""
    try:
        if not project or not registry_path(project).is_file():
            return ""
        ensure_driver(project)
        data = board(project)
        line = f"streams: {data['open']} open of {data['cap']} on {data['integration']}"
        extra = [f"coordinator {data['coordinator']}"] if data.get("coordinator") else []
        if not data.get("coordinator") and data["open"] >= COORDINATOR_FROM:
            extra.append("no coordinator chat (a large project runs with one)")
        if data.get("lane", {}).get("waiting"):
            extra.append(f"lane: {data['lane']['waiting']} accepted item(s) wait, oldest {data['lane']['oldest']}")
        n = sum(1 for v in data["streams"] if v["waiting"])
        if n:
            extra.append(f"{n} with accepted work waiting")
        n = sum(1 for v in data["streams"] if v["outside"] or v["overlap"])
        if n:
            extra.append(f"{n} with ownership breaks or overlaps")
        n = sum(1 for v in data["streams"] if v["stale"])
        if n:
            extra.append(f"{n} stale")
        n = sum(1 for v in data["streams"] if not v["found"])
        if n:
            extra.append(f"{n} branch not found")
        return line + ("; " + ", ".join(extra) if extra else "")
    except Exception:
        return ""


# ---------------------------------------------------------------- merges between chats
KEEP_MINE = (".brain/STATE.md", ".brain/CHECKLIST.md", "STATUS.md", ".brain/streams/BOARD.md")
KEEP_BOTH = (".brain/DECISIONS.md", "NEEDS_YOU.md")
ATTR_MARK = "# brain: each chat rewrites the first group (a merge keeps this checkout's copy); the second only grows (a merge keeps both sides)"


def ensure_driver(project: Path) -> None:
    """Name the merge driver the rules below use, in this clone's own git
    settings (they are not part of a clone, so every chat sets them at boot).
    The driver is `true`: do nothing, which leaves this checkout's copy."""
    if git(project, "config", "--get", "merge.brain-keep.driver")[1].strip() != "true":
        git(project, "config", "merge.brain-keep.name", "keep this checkout's copy of a file every chat regenerates")
        git(project, "config", "merge.brain-keep.driver", "true")


def merge_rules(project: Path) -> str:
    """Write the merge rules for the record files into .gitattributes (once)
    and return a line to print, or "". Two chats that each checkpoint used to
    conflict in five files on every merge; four of those are regenerated by
    the next checkpoint and one is a list that only grows."""
    ensure_driver(project)
    path = Path(project) / ".gitattributes"
    old = c.read_text(path)
    want = [f"{p} merge=brain-keep" for p in KEEP_MINE] + [f"{p} merge=union" for p in KEEP_BOTH]
    have = {l.strip() for l in old.splitlines()}
    new = [l for l in want if l not in have]
    if not new:
        return ""
    head = [] if ATTR_MARK in have else [ATTR_MARK]
    c.write_text(path, (old.rstrip("\n") + "\n\n" if old.strip() else "") + "\n".join(head + new) + "\n")
    return "merge rules for the record files written to .gitattributes (commit it): two chats' checkpoints no longer conflict"


# ---------------------------------------------------------------- cost
def chat_cost(brain_root: Path | None = None) -> str:
    """'about $X per chat so far (median of N)' from the brain's ledger, or ""."""
    costs = []
    for f in sorted((Path(brain_root or c.BRAIN_ROOT) / "stats" / "ledger").glob("*.jsonl")):
        for row in c.read_jsonl(f):
            models = row.get("models")
            if isinstance(models, dict):
                vals = [m.get("cost") for m in models.values() if isinstance(m, dict) and isinstance(m.get("cost"), (int, float))]
                if vals:
                    costs.append(sum(vals))
    if len(costs) < MIN_LEDGER_ROWS:
        return ""
    return f"about ${statistics.median(costs):.2f} per chat so far (median of {len(costs)}; ${sum(costs):.2f} in total)"


# ---------------------------------------------------------------- cli
def _project(args):
    return c.need_project(args)


def _registry(project: Path) -> dict | None:
    if not registry_path(project).is_file():
        print("no streams registry yet: run brain stream init --integration <branch>")
        return None
    return load(project)


@c.serial(".brain/streams.json")
def cmd_init(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = load(project) if registry_path(project).is_file() else {"streams": []}
    old = reg.get("integration")
    if old and old != args.integration and not args.force:
        print(f"the integration branch is already {old}; every chat merges from it, so changing it needs --force")
        return 1
    if args.cap is not None and args.cap < 1:
        print("the cap is the number of chats that may be open at once: at least 1")
        return 1
    reg["integration"] = args.integration
    if args.cap is not None:
        reg["cap"] = args.cap
    reg.setdefault("cap", DEFAULT_CAP)
    save(project, reg)
    briefs = [s["id"] for s in reg["streams"] if s.get("status", "open") == "open" and refresh_brief(project, s, args.integration)]
    rules = merge_rules(project)
    print(f"streams: integration branch {args.integration}, cap {reg['cap']}" + (f" (was {old})" if old and old != args.integration else ""))
    if briefs:
        print("briefs brought up to date: " + ", ".join(briefs) + " (commit and push them; each chat merges before its next item)")
    if rules:
        print(rules)
    return 0


@c.serial(".brain/streams.json")
def cmd_add(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = _registry(project)
    if reg is None:
        return 1
    if not ID_RE.match(args.id):
        print("a stream ID is letters, digits, '-' or '_' (at most 32)")
        return 1
    if args.branch == reg.get("integration"):
        print(f"refused: {args.branch} is the integration branch; a stream works on its own branch and the lead merges it in")
        return 1
    live = [s for s in reg["streams"] if s.get("status", "open") == "open"]
    role = getattr(args, "role", None) or "builder"
    if any(s["id"] == args.id for s in live):
        print(f"stream {args.id} is already open")
        return 1
    args.owns = list(args.owns or [])
    if role == "coordinator":
        if args.owns:
            print("refused: a coordinator owns no path; it builds nothing and its notes live under .brain/streams/")
            return 1
        if any(role_of(s) == "coordinator" for s in live):
            print("refused: a coordinator is already open (" + next(s["id"] for s in live if role_of(s) == "coordinator")
                  + "); one keeps up to six builder chats in step")
            return 1
    elif not args.owns:
        print("refused: a builder stream needs --owns (the folders or files only it changes)")
        return 1
    if any(s.get("branch") == args.branch for s in live):
        print(f"branch {args.branch} already belongs to open stream " + next(s["id"] for s in live if s.get("branch") == args.branch))
        return 1
    empty = [o for o in args.owns or [] if not parts(o) or ".." in parts(o)]
    if empty:
        print("refused: --owns names a folder or file inside the project; an empty path or '.' would claim all of it")
        return 1
    clash = owns_conflict(reg, args.owns)
    if clash:
        print(f"refused: {clash}")
        return 1
    cap = reg.get("cap", DEFAULT_CAP)
    builders = [s for s in live if role_of(s) != "coordinator"]
    if role != "coordinator" and len(builders) + 1 > cap:
        print(f"refused: {len(builders)} streams are open and the cap is {cap}; the owner raises it with brain stream cap <N>")
        return 1
    s = {"id": args.id, "title": args.title, "branch": args.branch, "owns": args.owns, "role": role, "session": args.session or "",
         "model": args.model or "", "effort": args.effort or "", "status": "open", "opened": c.now_iso(), "closed": "",
         "wake": args.wake or ""}
    reg["streams"].append(s)
    save(project, reg)
    brief = streams_dir(project) / f"{args.id}.md"
    made, note = not brief.exists(), "written"
    earlier = [x for x in reg["streams"] if x.get("id") == args.id and x is not s]
    if not made and earlier:
        # The id was used before: its brief belongs to the closed stream.
        old_dir = streams_dir(project) / "closed"
        old_dir.mkdir(parents=True, exist_ok=True)
        _move(brief, old_dir)
        made, note = True, "written (the closed stream's brief is in .brain/streams/closed/)"
    if made:
        c.write_text(brief, brief_text(s, reg.get("integration", "")))
    else:
        note = "kept, Owns and Rules brought up to date" if refresh_brief(project, s, reg.get("integration", "")) else "kept"
    if role == "coordinator":
        print(f"coordinator {args.id} open on {args.branch} (beside {len(builders)} builder chat(s)); brief {note}: .brain/streams/{args.id}.md")
        if len(builders) < COORDINATOR_FROM:
            print(f"note: with fewer than {COORDINATOR_FROM} builder chats the lead's own `brain stream board` does this job; a coordinator pays from the third builder on")
    else:
        print(f"stream {args.id} open on {args.branch} ({len(builders) + 1} of {cap}); brief {note}: .brain/streams/{args.id}.md")
        if len(builders) + 1 >= COORDINATOR_FROM and not any(role_of(x) == "coordinator" for x in live):
            print(f"{len(builders) + 1} builder chats and no coordinator: for a large project open one "
                  "(`brain stream add CO --role coordinator --title \"Keep the chats in step\" --branch <branch>`)")
    cost = chat_cost(getattr(args, "brain_root", None))
    if cost:
        print(cost)
    return 0


@c.serial(".brain/streams.json")
def cmd_set(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = _registry(project)
    if reg is None:
        return 1
    s = find(reg, args.id)
    if not s or s.get("status", "open") != "open":
        print(f"no open stream {args.id}")
        return 1
    if args.owns:
        clash = owns_conflict(reg, args.owns, skip_id=args.id)
        if clash:
            print(f"refused: {clash}")
            return 1
        s["owns"] = args.owns
    changed = ["owns"] if args.owns else []
    new_chat = getattr(args, "session", None) is not None and args.session != s.get("session", "") and bool(s.get("session"))
    for k in ("session", "wake", "model", "effort"):
        val = getattr(args, k, None)
        if val is not None:
            s[k] = val
            changed.append(k)
    save(project, reg)
    if args.owns and refresh_brief(project, s, reg.get("integration", "")):
        changed.append("brief")
    print(f"stream {args.id}: " + (", ".join(changed) + " updated" if changed else "nothing to change"))
    if new_chat:  # a successor took over: say what it would lose or trip over
        live = open_streams(project)
        int_ref = resolve_ref(project, reg.get("integration", ""), True)
        v = stream_view(project, s, int_ref, c.now().timestamp(), [x["id"] for x in live])
        found = handoff_lines(v, reg.get("integration", ""))
        print("handoff check: " + ("clean: Progress is current and nothing waits" if not found else f"{len(found)} thing(s) for the new chat"))
        for line in found:
            print(f"  - {line}")
    return 0


@c.serial(".brain/streams.json")
def cmd_close(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = _registry(project)
    if reg is None:
        return 1
    s = find(reg, args.id)
    if not s or s.get("status", "open") != "open":
        print(f"no open stream {args.id}")
        return 1
    int_ref, ref = resolve_ref(project, reg.get("integration", ""), True), resolve_ref(project, s.get("branch", ""))
    waiting = [a for a in unmerged_commits(project, int_ref, ref) if accepted(a["subject"], s["id"])] if int_ref and ref else []
    if waiting and not args.force:
        print(f"refused: {len(waiting)} accepted commit(s) on {s['branch']} are not in {reg.get('integration')} (merge them, or --force):")
        for w in waiting[:5]:
            print(f"  {w['hash']} {c.clip(w['subject'], 70)}")
        return 1
    s["status"], s["closed"] = "closed", c.now_iso()
    if args.superseded_by:
        s["superseded_by"] = args.superseded_by
    save(project, reg)
    print(f"stream {args.id} closed" + (f", superseded by {args.superseded_by}" if args.superseded_by else ""))
    return 0


@c.serial(".brain/streams.json")
def cmd_cap(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = _registry(project)
    if reg is None:
        return 1
    if args.n < 1:
        print("the cap is at least 1")
        return 1
    old = reg.get("cap", DEFAULT_CAP)
    reg["cap"] = args.n
    save(project, reg)
    print(f"stream cap: {old} -> {args.n}")
    return 0


def cmd_board(args) -> int:
    project = _project(args)
    if not project:
        return 1
    if _registry(project) is None:
        return 1
    data = board(project, fetch=args.fetch)
    if args.json:
        print(json.dumps(data, indent=1))
    elif getattr(args, "digest", False):
        print("\n".join(digest_lines(data)))
    else:
        lines = board_lines(data)
        write_board(project, lines)
        print("\n".join(lines))
    return 1 if args.check and failing(data) else 0


def cmd_owner(args) -> int:
    project = _project(args)
    if not project:
        return 1
    s = owner_of(project, args.path)
    print(f"{s['id']} ({s.get('branch')})" if s else "the lead")
    return 0


def _patch_file(project: Path, name: str) -> Path | None:
    """The waiting patch a name means, or None. Only a `.patch` file in the
    patches folder is one: a bare name used to match any project file first,
    and `--refuse README.md` moved the README away."""
    folder = patches_dir(project).resolve()
    cand = (folder / Path(name).name) if Path(name).name == name else Path(name)
    if not cand.is_absolute():
        cand = Path(project) / cand
    cand = cand.resolve()
    if cand.suffix == ".patch" and cand.parent == folder and cand.is_file():
        return cand
    return None


def _move(src: Path, dest_dir: Path) -> Path:
    """Move without replacing: a second patch of the same name gets -2, -3."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest, n = dest_dir / src.name, 1
    while dest.exists():
        n += 1
        dest = dest_dir / f"{src.stem}-{n}{src.suffix}"
    shutil.move(str(src), str(dest))
    return dest


def cmd_patch(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = load(project) if registry_path(project).is_file() else {}
    sources = patch_sources(project, resolve_ref(project, reg.get("integration", ""), True))
    if not args.file:
        names = sorted(sources)
        print(f"{len(names)} patch(es) waiting" + (": " + ", ".join(names[:10]) if names else ""))
        return 0
    f = _patch_file(project, args.file)
    name = Path(args.file).name
    if f is None and sources.get(name):
        # It waits on a branch (a stream commits its patch on its own branch): bring the file here.
        code, text, _ = git_raw(project, "show", f"{sources[name]}:{PATCHES}/{name}")
        if code == 0:
            c.write_text(patches_dir(project) / name, text + "\n")
            f = _patch_file(project, name)
    if f is None:
        print(f"no waiting patch {args.file}: a patch is a .patch file in .brain/streams/patches/ (`brain stream patch` lists them)")
        return 1
    if args.refuse is not None:
        dest = _move(f, patches_dir(project) / "refused")
        git(project, "add", "-A", "--", PATCHES)
        note = dest.with_suffix(".txt")
        c.write_text(note, f"{c.now_iso()} refused: {args.refuse}\n")
        print(f"refused: {dest.name} moved to patches/refused/ with the reason")
        return 0
    if args.apply:
        # Try it without touching anything first: a three-way apply that hits
        # a conflict exits 0 and leaves conflict markers in the file.
        code, out, err = git_raw(project, "apply", "--check", "--3way", "--index", str(f))
        said = (err + "\n" + out).strip()
        if code or "with conflicts" in said:
            first = next((l for l in said.splitlines() if l.strip()), "git apply failed")
            print(f"not applied, nothing was changed, {f.name} left in place: {c.clip(first, 140)}")
            print("the owning stream merges the integration branch and sends the patch again")
            return 1
        code, out, err = git_raw(project, "apply", "--3way", "--index", str(f))
        if code:
            print(f"not applied, {f.name} left in place: {c.clip(err or out or 'git apply failed', 140)}")
            return 1
        _move(f, patches_dir(project) / "applied")
        git(project, "add", "-A", "--", PATCHES)
        print(f"applied {f.name} to the index; moved to patches/applied/ (commit it)")
        return 0
    print(f"{f.name}: waiting (use --apply or --refuse \"<why>\")")
    return 0


def register(sub) -> None:
    p = sub.add_parser("stream", help="parallel chats: a small registry and a board derived from git")
    acts = p.add_subparsers(dest="action")

    def act(name, func, help_):
        a = acts.add_parser(name, help=help_)
        c.add_project_arg(a)
        a.set_defaults(func=func)
        return a

    a = act("init", cmd_init, "create the registry with the integration branch every chat merges from")
    a.add_argument("--integration", required=True)
    a.add_argument("--cap", type=int)
    a.add_argument("--force", action="store_true", help="change an existing integration branch")
    a = act("add", cmd_add, "register a stream and write its brief")
    a.add_argument("id")
    a.add_argument("--title", required=True)
    a.add_argument("--branch", required=True)
    a.add_argument("--owns", action="append", help="an owned path (repeat); required for a builder, none for a coordinator")
    a.add_argument("--role", choices=ROLES, default="builder",
                   help="coordinator: a chat that builds nothing and keeps the builder chats in step (one per programme)")
    for k in ("--session", "--model", "--effort", "--wake"):
        a.add_argument(k)
    a = act("set", cmd_set, "update a stream's fields")
    a.add_argument("id")
    a.add_argument("--owns", action="append")
    for k in ("--session", "--model", "--effort", "--wake"):
        a.add_argument(k)
    a = act("close", cmd_close, "close a stream (refused while accepted work is not merged)")
    a.add_argument("id")
    a.add_argument("--superseded-by")
    a.add_argument("--force", action="store_true")
    a = act("cap", cmd_cap, "set how many streams may be open at once (the owner's word)")
    a.add_argument("n", type=int)
    a = act("board", cmd_board, "the board: accepted work waiting, ownership breaks, overlaps, stale streams, requests")
    a.add_argument("--check", action="store_true", help="exit 1 while work waits, ownership breaks or overlaps exist")
    a.add_argument("--fetch", action="store_true")
    a.add_argument("--json", action="store_true")
    a.add_argument("--digest", action="store_true", help="at most six lines for the lead: merge-ready, conflicts, what waits on the lead, who needs a word")
    a = act("owner", cmd_owner, "which open stream owns a path, or the lead")
    a.add_argument("path")
    a = act("patch", cmd_patch, "list, apply or refuse a patch sent to the lead")
    a.add_argument("file", nargs="?")
    g = a.add_mutually_exclusive_group()
    g.add_argument("--apply", action="store_true")
    g.add_argument("--refuse")
