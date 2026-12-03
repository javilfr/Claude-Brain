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
    "An accepted commit is your place in the merge round: a script merges it with the others' on a clean copy and runs the gates. If the round sends it back (a conflict, or a gate that fails with it), the reason is on the board: fix it and commit a new accepted item.",
    "The board reads your branch, so a merge, a push or an accepted item needs no message; message the lead or the coordinator only for a decision, a conflict or a change that breaks other chats.",
    "Write times in UTC.",
)
# The third role of a programme (method/streams.md): a chat that builds
# nothing and keeps the others in step. On the first large project it caught
# every ownership break within the hour, and also spent most of its turns
# relaying what git already showed; these rules keep the first and drop the second.
COORD_RULES = (
    "Work only on branch {branch}. You build nothing: write no product change yourself; your branch holds your notes under .brain/streams/ and the merge rounds.",
    "Each round: run `brain stream board --fetch` and act only on what it flags: an edit outside owned paths, two chats changing one file, an unanswered request, commits without a Progress line, a chat far behind {integration}.",
    "Read status from git. Do not ask a chat whether it merged or pushed, and do not pass on what the board already shows: each message is a paid turn in every chat it reaches.",
    "When accepted work waits, run `brain stream train --push`: it merges the waiting items on a clean copy, runs the gates and sends back the item that breaks them. Never resolve a conflict or fix a failing check yourself: the item goes back to the chat that owns it.",
    "Send the lead the output of `brain stream board --digest` once per round, and at once for a conflict or a failing check nobody owns. Decisions are the lead's; you route them and record the ruling.",
    "When a chat is replaced, run `brain stream set <ID> --session <new>` and pass on what its handoff check prints.",
    "After a usage pause every chat looks stale: wake them, do not chase them.",
    "Append one line to Progress after each round and push. Write times in UTC.",
)
LEAD_RULES = (
    "This branch ({branch}) is the lead's own: decisions, briefs and state. The integration branch is {integration}; the merge round carries this branch into it.",
)
ROLES = ("builder", "coordinator", "lead")
TRAIN_FILE = ".brain/streams/TRAIN.json"  # the last merge round, written by `brain stream train`; it travels with the branch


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


def own_commits(project: Path, base: str, tip: str) -> list[dict]:
    """The commits a chat made itself on a branch that also holds merge
    rounds: the first-parent line, merges left out. A coordinator's branch
    carries every builder's commits once it has run a round, and those are
    not its work."""
    code, out = git(project, "log", "--reverse", "--first-parent", "--no-merges", "--format=%h%x1f%ct%x1f%s", f"{base}..{tip}")
    rows = []
    for line in out.splitlines() if code == 0 else []:
        bits = line.split("\x1f")
        if len(bits) == 3:
            rows.append({"hash": bits[0], "time": int(bits[1]), "subject": bits[2]})
    return rows


def files_of(project: Path, commits: list[dict]) -> list[str]:
    seen: list[str] = []
    for r in commits:
        code, out = git(project, "show", "--name-only", "--format=", r["hash"])
        for f in out.splitlines() if code == 0 else []:
            if f.strip() and f.strip() not in seen:
                seen.append(f.strip())
    return seen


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
    role = role_of(s)
    rules = "\n".join(f"- {r.format(branch=s['branch'], id=s['id'], integration=integration)}"
                      for r in {"coordinator": COORD_RULES, "lead": LEAD_RULES}.get(role, RULES))
    owns = "\n".join(f"- {o}" for o in s.get("owns", [])) or (
        "- everything no stream owns" if role == "lead" else "- nothing: you coordinate, you do not build")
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
    integration branch. A name already under applied/, refused/ or approved/
    no longer waits for the lead (an approved one waits for a merge round)."""
    d = patches_dir(project)
    here = {p.name for p in d.iterdir() if p.is_file() and p.name.endswith(".patch")} if d.is_dir() else set()
    done = set()
    for sub in ("applied", "refused", "approved"):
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


def approved_patches(project: Path, ref: str = "") -> list[str]:
    """Patches the lead said yes to, waiting for a merge round to apply and
    test them: from ``ref`` when given, else from this checkout."""
    if ref:
        return sorted(_tree_patches(project, ref, "approved/"))
    d = patches_dir(project) / "approved"
    return sorted(p.name for p in d.iterdir() if p.name.endswith(".patch")) if d.is_dir() else []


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
         "wake": s.get("wake", ""), "role": role_of(s), "hold": s.get("hold", ""), "round": ""}
    ref = resolve_ref(project, branch)
    if not ref:
        return v
    v.update(found=True, ref=ref)
    tip, tip_time = commit_info(project, ref)
    v["tip"], v["tip_age"] = tip, age(now - tip_time)
    if int_ref:
        v["behind"] = count(project, f"{ref}..{int_ref}")
        if v["role"] == "builder":
            ahead = unmerged_commits(project, int_ref, ref)
            v["waiting"] = [a for a in ahead if accepted(a["subject"], sid)]
            changed = changed_files(project, int_ref, ref) if ahead else []
        else:  # a chat that merges others' work: only what it wrote itself is its own
            ahead = own_commits(project, int_ref, ref)
            # a file it changed and changed back is no change; a file a merged stream changed is not its own
            changed = [f for f in files_of(project, ahead) if git(project, "diff", "--quiet", int_ref, ref, "--", f)[0] != 0]
        v["ahead"] = len(ahead)
        v["changed"] = [f for f in changed if not is_bookkeeping(f)]
        if v["role"] == "lead":  # the lead owns what no stream owns; a file a stream owns is not the lead's to change
            v["outside"] = [f for f in v["changed"] if owner_of(project, f) is not None]
        else:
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


def read_round(project: Path, ref: str = "") -> dict:
    """The last merge round's record, from a ref or from this checkout; {} when none."""
    text = show(project, ref, TRAIN_FILE) if ref else c.read_text(Path(project) / TRAIN_FILE)
    try:
        data = json.loads(text) if text.strip() else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def latest_round(project: Path, refs: list[str]) -> dict:
    """The newest record among this checkout and the given refs (a
    coordinator's branch holds a round the lead has not landed yet)."""
    found = [read_round(project)] + [dict(read_round(project, r), _ref=r) for r in refs if r]
    found = [f for f in found if f.get("n")]
    return max(found, key=lambda f: (str(f.get("at", "")), f.get("n", 0))) if found else {}


def tip_commit(project: Path, ref: str) -> str:
    code, out = git(project, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    return out.strip() if code == 0 else ""


def mark_round(project: Path, data: dict) -> None:
    """Put the last round's verdict on each stream it sent back, while the
    stream's newest accepted commit is still the one the round judged, and
    note a green round that waits for the lead to land it."""
    rnd = data.get("round") or {}
    for kind in ("ejected", "held"):
        for e in rnd.get(kind, []) or []:
            for v in data["streams"]:
                if v["id"] != e.get("id") or not v["waiting"]:
                    continue
                if tip_commit(project, v["waiting"][-1]["hash"]) == e.get("of"):
                    v["round"] = f"round {rnd.get('n')} {'sent it back' if kind == 'ejected' else 'held it'}: {c.clip(e.get('why', ''), 90)}"
    data["candidate"] = {}
    int_ref = data.get("integration_ref", "")
    if rnd.get("green") and rnd.get("commit") and int_ref:
        if git(project, "merge-base", "--is-ancestor", rnd["commit"], int_ref)[0] != 0:
            data["candidate"] = {"n": rnd.get("n"), "by": rnd.get("by", ""), "commit": rnd["commit"][:7],
                                 "items": [t.get("id") for t in rnd.get("taken", [])]}


def takeable(v: dict) -> bool:
    """Accepted work a merge round would take as it stands."""
    return bool(v["waiting"]) and v["role"] == "builder" and not (v["hold"] or v["outside"] or v["overlap"] or v["round"])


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
    cand = data.get("candidate") or {}
    if cand:
        return (f"land round {cand['n']} ({', '.join(cand['items']) or 'patches'}; gates green on {cand['commit']}, run by {cand['by']}): "
                "`brain stream land --push`")
    ready = [v for v in views if takeable(v)]
    if ready or data.get("approved"):
        n = sum(len(v["waiting"]) for v in ready)
        what = f"{n} accepted item(s) from {', '.join(v['id'] for v in ready)} wait, oldest {data['lane']['oldest']}" if ready \
            else f"{len(data['approved'])} approved patch(es) wait"
        who = f"{data['coordinator']} runs" if data.get("coordinator") else "run"
        return f"{who} the merge round: `brain stream train --push` ({what})"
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
    for v in views:
        if v["round"]:
            return f"{v['id']}: {v['round']}; its chat fixes it and commits a new accepted item"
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
    data["open"] = sum(1 for v in data["streams"] if v["role"] == "builder")
    data["coordinator"] = next((v["id"] for v in data["streams"] if v["role"] == "coordinator"), "")
    data["patches"] = waiting_patches(project, int_ref)
    data["approved"] = sorted(set(approved_patches(project)) | set(approved_patches(project, int_ref) if int_ref else []))
    data["round"] = latest_round(project, [v["ref"] for v in data["streams"] if v["role"] == "coordinator" and v["found"]])
    mark_round(project, data)
    waits = [w["time"] for v in data["streams"] for w in v["waiting"]]
    released = [parse_when(str(r.get("at", ""))) for r in c.read_jsonl(project / ".brain" / "log" / "releases.jsonl")]
    released = [r.timestamp() for r in released if r]
    data["lane"] = {"waiting": len(waits), "oldest": age(max(0.0, now - min(waits))) if waits else "",
                    "last_release": age(max(0.0, now - max(released))) if released else ""}
    data["lane"]["round"] = data["round"].get("n", 0)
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
    if v.get("hold"):
        bits.append(f"held by the lead: {c.clip(v['hold'], 60)}")
    if v.get("round"):
        bits.append(v["round"])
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
    cand = data.get("candidate") or {}
    if cand:
        bits.append(f"round {cand['n']} is green on {cand['commit']} and waits to land")
    if data.get("approved"):
        bits.append(f"{len(data['approved'])} approved patch(es) wait for a round")
    if lane.get("last_release"):
        bits.append(f"last release {lane['last_release']} ago")
    return "lane: " + "; ".join(bits) if bits else ""


def digest_lines(data: dict) -> list[str]:
    """What the lead needs from a round, in at most six lines: work ready to
    merge, conflicts, what waits on the lead, which chats need a word, and the
    lane. Everything here is read from git, so nobody has to report it."""
    views = data["streams"]
    lines = []
    cand = data.get("candidate") or {}
    ready = [v for v in views if takeable(v) and v["id"] not in cand.get("items", [])]
    if ready:
        lines.append("waits for a merge round: " + ", ".join(f"{v['id']} ({len(v['waiting'])})" for v in ready)
                     + f"; oldest waits {age(max(0.0, c.now().timestamp() - min(v['waiting'][0]['time'] for v in ready)))}")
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
    if cand:
        waiting_lead.append(f"round {cand['n']} is green on {cand['commit']}: `brain stream land --push`")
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
        elif v.get("round"):
            tell.append(f"{v['id']} fix what the round sent back ({c.clip(v['round'], 70)})")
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
KEEP_MINE = (".brain/STATE.md", ".brain/CHECKLIST.md", "STATUS.md", ".brain/streams/BOARD.md", ".brain/streams/TRAIN.json", ".brain/log/**")
REGISTRY_RULE = ".brain/streams.json merge=brain-registry"
KEEP_BOTH = (".brain/DECISIONS.md", "NEEDS_YOU.md")
ATTR_MARK = "# brain: each chat rewrites the first group (a merge keeps this checkout's copy); the second only grows (a merge keeps both sides)"


def ensure_driver(project: Path) -> None:
    """Name the merge driver the rules below use, in this clone's own git
    settings (they are not part of a clone, so every chat sets them at boot).
    The driver is `true`: do nothing, which leaves this checkout's copy."""
    if git(project, "config", "--get", "merge.brain-keep.driver")[1].strip() != "true":
        git(project, "config", "merge.brain-keep.name", "keep this checkout's copy of a file every chat regenerates")
        git(project, "config", "merge.brain-keep.driver", "true")
    # The registry is one JSON file two chats may change (the lead adds a
    # stream, the coordinator records a successor): merged line by line it
    # conflicts, merged stream by stream and field by field it does not.
    want = f"python3 {c.BRAIN_ROOT / 'bin' / 'brain'} stream merge-registry %O %A %B"
    if git(project, "config", "--get", "merge.brain-registry.driver")[1].strip() != want:
        git(project, "config", "merge.brain-registry.name", "merge the streams registry stream by stream")
        git(project, "config", "merge.brain-registry.driver", want)


def merge_rules(project: Path) -> str:
    """Write the merge rules for the record files into .gitattributes (once)
    and return a line to print, or "". Two chats that each checkpoint used to
    conflict in five files on every merge; four of those are regenerated by
    the next checkpoint and one is a list that only grows."""
    ensure_driver(project)
    path = Path(project) / ".gitattributes"
    old = c.read_text(path)
    want = [f"{p} merge=brain-keep" for p in KEEP_MINE] + [f"{p} merge=union" for p in KEEP_BOTH] + [REGISTRY_RULE]
    have = {l.strip() for l in old.splitlines()}
    new = [l for l in want if l not in have]
    if not new:
        return ""
    head = [] if ATTR_MARK in have else [ATTR_MARK]
    c.write_text(path, (old.rstrip("\n") + "\n\n" if old.strip() else "") + "\n".join(head + new) + "\n")
    return "merge rules for the record files written to .gitattributes (commit it): two chats' checkpoints no longer conflict"


def merge_registry(base: dict, mine: dict, theirs: dict) -> dict:
    """Three-way merge of the registry, stream by stream and field by field.
    A field only one side changed takes that side's value; a field both
    changed keeps this checkout's. A stream either side added is kept."""
    def pick(o, a, b):
        return b if a == o else a

    out = {k: pick(base.get(k), mine.get(k), theirs.get(k)) for k in dict.fromkeys([*mine, *theirs]) if k != "streams"}
    out = {k: v for k, v in out.items() if v is not None}

    def key(s):
        return (s.get("id"), s.get("opened"))

    b = {key(s): s for s in base.get("streams", [])}
    a = {key(s): s for s in mine.get("streams", [])}
    t = {key(s): s for s in theirs.get("streams", [])}
    streams = []
    for k in dict.fromkeys([*a, *t]):
        if k in a and k in t:
            o = b.get(k, {})
            streams.append({f: pick(o.get(f), a[k].get(f), t[k].get(f)) for f in dict.fromkeys([*a[k], *t[k]])})
        elif k in b:  # one side removed it: the registry never removes, so keep what is left
            streams.append(a.get(k) or t[k])
        else:
            streams.append(a.get(k) or t[k])
    out["streams"] = streams
    return out


def cmd_merge_registry(args) -> int:
    """git's merge driver for .brain/streams.json: %O %A %B; the result goes to %A."""
    try:
        o, a, b = (c.read_json(Path(x), {}) or {} for x in (args.base, args.mine, args.theirs))
        merged = merge_registry(o, a, b)
        c.write_json(Path(args.mine), merged)
    except Exception as e:  # leave git's own conflict rather than a half-written file
        print(f"registry merge failed: {e}")
        return 1
    return 0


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
    live = [s for s in reg["streams"] if s.get("status", "open") == "open"]
    role = getattr(args, "role", None) or "builder"
    if args.branch == reg.get("integration") and role != "coordinator":
        print(f"refused: {args.branch} is the integration branch; a stream works on its own branch and a merge round brings it in "
              "(only a coordinator may work on the integration branch itself: it then runs the rounds there)")
        return 1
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
    elif role == "lead":
        if args.owns:
            print("refused: the lead owns whatever no stream owns; it takes no --owns")
            return 1
        if any(role_of(s) == "lead" for s in live):
            print("refused: a lead branch is already registered (" + next(s["id"] for s in live if role_of(s) == "lead")
                  + "); a new lead chat takes it over with `brain stream set <ID> --branch <its branch>`")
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
    builders = [s for s in live if role_of(s) == "builder"]
    if role == "builder" and len(builders) + 1 > cap:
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
    if role == "lead":
        print(f"lead {args.id} registered on {args.branch}: the merge round carries this branch into {reg.get('integration')}; brief {note}")
    elif role == "coordinator":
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
    new_branch = getattr(args, "branch", None)
    if new_branch:
        if role_of(s) != "lead":
            print("refused: only the lead's branch may change (nobody merges from it); a builder's or coordinator's branch is named once")
            return 1
        if new_branch == reg.get("integration") or any(x.get("branch") == new_branch and x is not s for x in reg["streams"] if x.get("status", "open") == "open"):
            print(f"refused: {new_branch} is the integration branch or another open stream's branch")
            return 1
        s["branch"] = new_branch
        changed.append("branch")
    if getattr(args, "hold", None) is not None:
        s["hold"] = args.hold.strip()
        changed.append("hold" if s["hold"] else "hold cleared")
    new_chat = getattr(args, "session", None) is not None and args.session != s.get("session", "") and bool(s.get("session"))
    for k in ("session", "wake", "model", "effort"):
        val = getattr(args, k, None)
        if val is not None:
            s[k] = val
            changed.append(k)
    save(project, reg)
    if (args.owns or new_branch) and refresh_brief(project, s, reg.get("integration", "")):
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
    if getattr(args, "approve", False):
        dest = _move(f, patches_dir(project) / "approved")
        git(project, "add", "-A", "--", PATCHES)
        print(f"approved: {dest.name} moved to patches/approved/ (commit and push it); the next merge round applies it on a clean copy and tests it with the rest")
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
    print(f"{f.name}: waiting (use --approve for the next merge round, --apply to apply it here, or --refuse \"<why>\")")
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
    a.add_argument("--owns", action="append", help="an owned path (repeat); required for a builder, none for a coordinator or the lead")
    a.add_argument("--role", choices=ROLES, default="builder",
                   help="coordinator: a chat that builds nothing, keeps the builder chats in step and runs the merge rounds (one per programme); "
                        "lead: the lead's own branch, when the integration branch belongs to the coordinator")
    for k in ("--session", "--model", "--effort", "--wake"):
        a.add_argument(k)
    a = act("set", cmd_set, "update a stream's fields")
    a.add_argument("id")
    a.add_argument("--owns", action="append")
    for k in ("--session", "--model", "--effort", "--wake"):
        a.add_argument(k)
    a.add_argument("--hold", help="keep this stream out of the merge rounds, with the reason; \"\" lifts it")
    a.add_argument("--branch", help="the lead's new branch (role lead only): a new lead chat takes over")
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
    a.add_argument("--digest", action="store_true", help="at most six lines for the lead: what waits for a merge round, conflicts, what waits on the lead, who needs a word")
    a = act("owner", cmd_owner, "which open stream owns a path, or the lead")
    a.add_argument("path")
    a = act("patch", cmd_patch, "list, apply or refuse a patch sent to the lead")
    a.add_argument("file", nargs="?")
    g = a.add_mutually_exclusive_group()
    g.add_argument("--approve", action="store_true", help="the lead's yes: the next merge round applies and tests it")
    g.add_argument("--apply", action="store_true")
    g.add_argument("--refuse")
    a = acts.add_parser("merge-registry")  # git's merge driver for the registry; not for people
    for k in ("base", "mine", "theirs"):
        a.add_argument(k)
    a.set_defaults(func=cmd_merge_registry)
    from . import train
    train.register(act)
