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
)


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
    path = path.strip().strip('"')
    return path.startswith(".brain/") or path in BOOKKEEPING_FILES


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
def git(project: Path, *args: str) -> tuple[int, str]:
    try:
        r = subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        return 1, str(e)
    return r.returncode, (r.stdout if r.returncode == 0 else r.stderr).rstrip()


def resolve_ref(project: Path, branch: str) -> str:
    """origin/<branch> when it exists (what other chats pushed), else the
    local branch, else ""."""
    if not branch:
        return ""
    for ref in (f"refs/remotes/origin/{branch}", f"refs/heads/{branch}"):
        if git(project, "rev-parse", "--verify", "--quiet", ref)[0] == 0:
            return ref
    return ""


def commit_info(project: Path, ref: str) -> tuple[str, int]:
    code, out = git(project, "log", "-1", "--format=%h %ct", ref)
    if code or not out:
        return "", 0
    h, t = out.split()
    return h, int(t)


def ahead_commits(project: Path, base: str, tip: str) -> list[dict]:
    """Commits in tip not in base, oldest first."""
    code, out = git(project, "log", "--reverse", "--format=%h%x1f%ct%x1f%s", f"{base}..{tip}")
    if code:
        return []
    rows = []
    for line in out.splitlines():
        bits = line.split("\x1f")
        if len(bits) == 3:
            rows.append({"hash": bits[0], "time": int(bits[1]), "subject": bits[2]})
    return rows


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
    rules = "\n".join(f"- {r.format(branch=s['branch'], id=s['id'], integration=integration)}" for r in RULES)
    owns = "\n".join(f"- {o}" for o in s.get("owns", []))
    return (f"# {s['id']}: {s.get('title', '')}\n\n## Goal\n\n{s.get('title', '')}\n\n## Owns\n\n{owns}\n\n"
            f"## Rules\n\n{rules}\n\n## Items\n\n\n## Progress\n\n\n## For the lead\n\n")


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


def waiting_patches(project: Path, int_ref: str, sid: str = "") -> list[str]:
    names = set()
    d = patches_dir(project)
    if d.is_dir():
        names |= {p.name for p in d.iterdir() if p.is_file() and p.name.endswith(".patch")}
    if int_ref:
        code, out = git(project, "ls-tree", "--name-only", f"{int_ref}:.brain/streams/patches/")
        if code == 0:
            names |= {n for n in out.splitlines() if n.endswith(".patch")}
    return sorted(n for n in names if not sid or n.startswith(f"{sid}-"))


def stream_view(project: Path, s: dict, int_ref: str, now: float) -> dict:
    sid, branch = s["id"], s.get("branch", "")
    v = {"id": sid, "branch": branch, "owns": s.get("owns", []), "found": False, "ref": "", "tip": "", "tip_age": "",
         "behind": 0, "ahead": 0, "waiting": [], "outside": [], "overlap": {}, "progress": "none", "stale": "",
         "requests": [], "patches": waiting_patches(project, int_ref, sid), "changed": []}
    ref = resolve_ref(project, branch)
    if not ref:
        return v
    v.update(found=True, ref=ref)
    tip, tip_time = commit_info(project, ref)
    v["tip"], v["tip_age"] = tip, age(now - tip_time)
    if int_ref:
        v["behind"] = count(project, f"{ref}..{int_ref}")
        ahead = ahead_commits(project, int_ref, ref)
        v["ahead"] = len(ahead)
        v["waiting"] = [a for a in ahead if accepted(a["subject"], sid)]
        changed = changed_files(project, int_ref, ref) if ahead else []
        v["changed"] = [f for f in changed if not is_bookkeeping(f)]
        v["outside"] = [f for f in v["changed"] if not under(f, v["owns"])]
    brief = read_brief(show(project, ref, f".brain/streams/{sid}.md"))
    v["requests"] = brief["requests"]
    last = parse_when(brief["progress"][-1]) if brief["progress"] else None
    if last:
        v["progress"] = age(max(0.0, now - last.timestamp()))
        if tip_time - last.timestamp() > STALE_PROGRESS_HOURS * 3600:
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
            return f"{v['id']}: branch {v['branch']} not found; push it or close the stream"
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
    int_ref = resolve_ref(project, data["integration"])
    data["integration_found"] = bool(int_ref)
    data["integration_ref"] = int_ref
    now = c.now().timestamp()
    tip, t = commit_info(project, int_ref) if int_ref else ("", 0)
    data["tip"], data["tip_age"] = tip, (age(now - t) if tip else "")
    data["streams"] = [stream_view(project, s, int_ref, now) for s in open_streams(project)]
    find_overlaps(data["streams"])
    data["open"] = len(data["streams"])
    data["patches"] = waiting_patches(project, int_ref)
    data["next"] = next_action(data)
    return data


def failing(data: dict) -> bool:
    return not data.get("integration_found", True) or any(
        not v["found"] or v["waiting"] or v["outside"] or v["overlap"] for v in data["streams"])


def stream_lines(v: dict) -> list[str]:
    if not v["found"]:
        return [f"{v['id']} {v['branch']}: branch not found"]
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
    return [head] + (["  " + " | ".join(bits)] if bits else [])


def board_lines(data: dict) -> list[str]:
    where = f"{data['tip']} {data['tip_age']} old" if data.get("integration_found", True) and data.get("tip") else "branch not found"
    lines = [f"integration {data['integration']} ({where}); {data['open']} open of {data['cap']}"]
    if data.get("fetch"):
        lines.append(data["fetch"])
    for v in data["streams"]:
        lines += stream_lines(v)
    lines.append(f"next: {data['next']}")
    return lines


def write_board(project: Path, lines: list[str]) -> None:
    text = f"Generated by `brain stream board` at {c.now_iso()}; do not edit, it is rewritten on every run.\n\n" + "\n".join(lines) + "\n"
    c.write_text(streams_dir(project) / "BOARD.md", text)


def boot_line(project: Path) -> str:
    """One line for `brain boot`, or "" without a registry. Never raises."""
    try:
        if not project or not registry_path(project).is_file():
            return ""
        data = board(project)
        line = f"streams: {data['open']} open of {data['cap']} on {data['integration']}"
        extra = []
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


def cmd_init(args) -> int:
    project = _project(args)
    if not project:
        return 1
    reg = load(project) if registry_path(project).is_file() else {"streams": []}
    old = reg.get("integration")
    if old and old != args.integration and not args.force:
        print(f"the integration branch is already {old}; every chat merges from it, so changing it needs --force")
        return 1
    reg["integration"] = args.integration
    if args.cap is not None:
        reg["cap"] = args.cap
    reg.setdefault("cap", DEFAULT_CAP)
    save(project, reg)
    print(f"streams: integration branch {args.integration}, cap {reg['cap']}" + (f" (was {old})" if old and old != args.integration else ""))
    return 0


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
    if any(s["id"] == args.id for s in live):
        print(f"stream {args.id} is already open")
        return 1
    if any(s.get("branch") == args.branch for s in live):
        print(f"branch {args.branch} already belongs to open stream " + next(s["id"] for s in live if s.get("branch") == args.branch))
        return 1
    clash = owns_conflict(reg, args.owns)
    if clash:
        print(f"refused: {clash}")
        return 1
    cap = reg.get("cap", DEFAULT_CAP)
    if len(live) + 1 > cap:
        print(f"refused: {len(live)} streams are open and the cap is {cap}; the owner raises it with brain stream cap <N>")
        return 1
    s = {"id": args.id, "title": args.title, "branch": args.branch, "owns": args.owns, "session": args.session or "",
         "model": args.model or "", "effort": args.effort or "", "status": "open", "opened": c.now_iso(), "closed": "",
         "wake": args.wake or ""}
    reg["streams"].append(s)
    save(project, reg)
    brief = streams_dir(project) / f"{args.id}.md"
    made = not brief.exists()
    if made:
        c.write_text(brief, brief_text(s, reg.get("integration", "")))
    print(f"stream {args.id} open on {args.branch} ({len(live) + 1} of {cap}); brief " + ("written" if made else "kept") + f": .brain/streams/{args.id}.md")
    cost = chat_cost(getattr(args, "brain_root", None))
    if cost:
        print(cost)
    return 0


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
    for k in ("session", "wake", "model", "effort"):
        val = getattr(args, k, None)
        if val is not None:
            s[k] = val
            changed.append(k)
    save(project, reg)
    print(f"stream {args.id}: " + (", ".join(changed) + " updated" if changed else "nothing to change"))
    return 0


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
    int_ref, ref = resolve_ref(project, reg.get("integration", "")), resolve_ref(project, s.get("branch", ""))
    waiting = [a for a in ahead_commits(project, int_ref, ref) if accepted(a["subject"], s["id"])] if int_ref and ref else []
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


def _patch_file(project: Path, name: str) -> Path:
    for cand in (Path(name), project / name, patches_dir(project) / name):
        if cand.is_file():
            return cand.resolve()
    return Path(name)


def _move(src: Path, dest_dir: Path) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    shutil.move(str(src), str(dest))
    return dest


def cmd_patch(args) -> int:
    project = _project(args)
    if not project:
        return 1
    if not args.file:
        names = waiting_patches(project, "")
        print(f"{len(names)} patch(es) waiting" + (": " + ", ".join(names[:10]) if names else ""))
        return 0
    f = _patch_file(project, args.file)
    if not f.is_file():
        print(f"no patch file {args.file}")
        return 1
    if args.refuse is not None:
        dest = _move(f, patches_dir(project) / "refused")
        note = dest.with_suffix(".txt")
        old = c.read_text(note)
        c.write_text(note, old + f"{c.now_iso()} refused: {args.refuse}\n")
        print(f"refused: {dest.name} moved to patches/refused/ with the reason")
        return 0
    if args.apply:
        code, out = git(project, "apply", "--3way", "--index", str(f))
        if code:
            first = next((l for l in out.splitlines() if l.strip()), "git apply failed")
            print(f"not applied, {f.name} left in place: {c.clip(first, 140)}")
            return 1
        _move(f, patches_dir(project) / "applied")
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
    a.add_argument("--owns", action="append", required=True, help="an owned path (repeat)")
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
    a = act("owner", cmd_owner, "which open stream owns a path, or the lead")
    a.add_argument("path")
    a = act("patch", cmd_patch, "list, apply or refuse a patch sent to the lead")
    a.add_argument("file", nargs="?")
    g = a.add_mutually_exclusive_group()
    g.add_argument("--apply", action="store_true")
    g.add_argument("--refuse")
