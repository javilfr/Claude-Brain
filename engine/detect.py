"""Find the project beside the brain and print a short orientation.

``boot`` replaces the start-of-session reading list. An earlier setup spent an
estimated 35,000-50,000 tokens reading six documents before doing anything;
this prints about fifteen lines.
"""
from __future__ import annotations

import os
from pathlib import Path

from . import common as c
from . import state as st_mod

BOOT_LIMIT = 1500  # bytes


def classify(path: Path) -> str:
    if c.is_managed(path):
        return "managed"
    if c.is_empty_repo(path):
        return "empty"
    return "unmanaged"


def pointed_project(root: Path, explicit: str | None = None) -> Path | None:
    """A project named outright: --project, then BRAIN_PROJECT, then the current
    folder when it is a repository outside the brain. The same order as every
    other command, so boot and the commands that follow agree on the project."""
    import os
    for cand in (explicit, os.environ.get("BRAIN_PROJECT")):
        if cand in c.NO_PROJECT:
            return None
        if cand:
            return Path(cand).expanduser().resolve()
    cur = Path.cwd().resolve()
    brains = {Path(root).resolve(), Path(c.BRAIN_ROOT).resolve()}
    for p in (cur, *cur.parents):
        if p in brains or any(b in p.parents for b in brains):
            return None
        if c.is_managed(p) or (p / ".git").exists():
            return p
    return None


def detect(brain_root: Path | None = None, named: str | None = None, explicit: str | None = None) -> dict:
    """Decide the working mode: a project named outright wins, otherwise the
    folders beside the brain."""
    root = Path(brain_root or c.BRAIN_ROOT)
    pointed = pointed_project(root, explicit)
    if (explicit or os.environ.get("BRAIN_PROJECT")) in c.NO_PROJECT:
        sibs = []
    elif pointed is not None and pointed.is_dir():
        sibs = [(pointed, classify(pointed))]
    else:
        sibs = [(p, classify(p)) for p in c.sibling_dirs(root)]
    # Only repositories count as candidate projects; stray folders are ignored.
    sibs = [(p, k) for p, k in sibs if k == "managed" or (p / ".git").exists()]
    out: dict = {"brain": str(root), "siblings": [{"path": str(p), "kind": k} for p, k in sibs], "project": None}
    managed = [p for p, k in sibs if k == "managed"]
    if named:
        hit = [p for p, _ in sibs if p.name.lower() == named.lower() or named.lower() in p.name.lower()]
        if len(hit) == 1:
            sibs = [(hit[0], classify(hit[0]))]
            managed = [p for p, k in sibs if k == "managed"]
    if not sibs:
        out["mode"] = "brain-only"
        return out
    if len(managed) > 1:
        # Most recently checkpointed wins; the caller is told there was a choice.
        managed.sort(key=lambda p: st_mod.read_state(p).get("updated", ""), reverse=True)
        out.update(mode="choose", project=str(managed[0]), others=[p.name for p in managed[1:]])
        return out
    if len(managed) == 1:
        proj = managed[0]
        ver = c.load_manifest(proj).get("contract")
        out["project"] = str(proj)
        if isinstance(ver, int) and ver > c.CONTRACT_VERSION:
            out["mode"] = "stale-brain"
        elif isinstance(ver, int) and ver < c.CONTRACT_VERSION:
            out["mode"] = "migrate"
        else:
            out["mode"] = "work"
        return out
    if len(sibs) == 1:
        out["project"] = str(sibs[0][0])
        out["mode"] = "bootstrap" if sibs[0][1] == "empty" else "adopt"
        return out
    out["mode"] = "choose"
    out["others"] = [p.name for p, _ in sibs]
    return out


MODE_HELP = {
    "brain-only": "no project attached: answer, maintain or learn; to build, attach a project repository",
    "bootstrap": "empty project: to build, first `brain init <path> --title T` (all project files go there, not in the brain)",
    "adopt": "existing codebase without a contract: `brain adopt <path>` (adds .brain/ only; the owner's files stay as they are)",
    "migrate": "project is on an older contract: run `brain migrate`",
    "stale-brain": "project uses a newer contract than this brain: write nothing to .brain/; tell the owner the brain needs updating",
    "choose": "several projects attached: use the one the owner named",
    "work": "",
}


def restore_all(root: Path | None = None, named: str | None = None, project: str | None = None) -> list[str]:
    """Merge the earlier chats' branches into every project boot orients.
    Runs before boot writes anything (the saved request), so a fresh clone's
    clean tree is not blocked by boot's own new file."""
    root = Path(root or c.BRAIN_ROOT)
    d = detect(root, named, project)
    proj = Path(d["project"]) if d.get("project") else None
    out: list[str] = []
    for target in orient_targets(root, proj, d["mode"]):
        try:
            from . import orient
            out += orient.restore(target)
        except Exception as e:
            out.append(f"restore failed in {target.name}: {type(e).__name__}")
    return out


def boot_lines(request: str | None = None, brain_root: Path | None = None, named: str | None = None, project: str | None = None,
               restore: bool = False, restored: list[str] | None = None) -> list[str]:
    """``restore`` merges the earlier chats' branches first; ``restored`` is
    what a caller's own restore_all() already did."""
    root = Path(brain_root or c.BRAIN_ROOT)
    restored = list(restored or [])
    if restore:  # bring in the earlier chats' branches before reading the state
        restored += restore_all(root, named, project)
    d = detect(root, named, project)
    mode = d["mode"]
    lines = [f"brain: {root.name} · mode: {mode}" + (f" · {MODE_HELP[mode]}" if MODE_HELP.get(mode) else "")]
    proj = Path(d["project"]) if d.get("project") else None
    lines += [c.clip(r, 240) for r in restored]
    family = None
    if proj and c.is_managed(proj) and c.manifest_problem(proj):
        lines.append(f"project: {proj.name} · PROBLEM: {c.manifest_problem(proj)}")
    elif proj and mode in ("work", "choose", "migrate") and c.is_managed(proj):
        m, st = c.load_manifest(proj), st_mod.read_state(proj)
        family = m.get("family")
        lines.append(f"project: {proj.name} · {m.get('project', {}).get('title', '')} · family {family} · contract v{m.get('contract')} · stage {st.get('stage') or m.get('stage')}")
        lines.append(f"item: {st.get('item') or 'none'} · last done: {st.get('last_done') or 'none'}")
        if st["next_list"]:
            lines.append("next: " + "; ".join(st["next_list"]))
        if st.get("blockers") and st["blockers"] != "none":
            lines.append(f"blockers: {st['blockers']}")
        if st.get("notes"):
            lines.append("notes: " + c.clip(st["notes"], 220))
        rq, needs = st_mod.req_counts(proj), st_mod.open_needs(proj)
        rel = m.get("release", {}).get("rule", "none")
        if rq.get("broken"):
            lines.append("PROBLEM: .brain/requirements.jsonl has an unreadable line; run `brain req check` and repair it first")
        lines.append(f"requirements: {rq['done']}/{rq['total']} done, {rq['open']} open · needs owner: {len(needs)} · release: {rel}")
        warn = st_mod.lease_warning(st)
        if warn:
            lines.append("WARNING: " + warn)
        if d.get("others"):
            lines.append("also attached: " + ", ".join(d["others"]) + " (using the most recently active)")
    elif proj:
        lines.append(f"project folder: {proj.name}")
    # The continue block: where the work stands, read once by script, so a
    # long project's next chat need not rediscover it (ORIENT_COST.md).
    oriented: set[str] = set()
    for target in orient_targets(root, proj, mode):
        try:
            from . import orient
            block = orient.orient_lines(target)
        except Exception:
            block = []
        if block:
            oriented.add(str(target.resolve()))
            lines += [c.clip(l, 240) for l in block]
    if (oriented or restored) and mode in ("bootstrap", "adopt"):
        # A fresh clone of a near-empty main is not a new project when an
        # earlier chat's branch holds the work.
        lines[0] = f"brain: {root.name} · mode: continue · earlier chats' work found: follow the continue block"
    if proj:
        try:
            last = st_mod.last_request(proj)
            if last:
                lines.append("last request: " + last)
        except Exception:
            pass
    elif d.get("others"):
        lines.append("attached: " + ", ".join(d["others"]))
    models = c.read_json(root / "memory" / "models.json", {}) or {}
    age = c.days_since(models.get("verified_on", ""))
    if age > int(models.get("recheck_days", 90)):
        lines.append(f"note: model facts were verified {age} days ago; re-check memory/models.json before relying on prices or model names")
    if mode == "brain-only":
        lines += brain_work_lines(root)
    managed = proj if proj and c.is_managed(proj) and mode in ("work", "choose") else None
    lines += session_start_lines(root, managed, skip_branches=bool(managed and str(managed.resolve()) in oriented))
    if managed is None:  # a new or unmanaged project: its saved work must still be found (no hooks in two-repo chats)
        try:
            from .state import restore_hints
            lines += [c.clip(h, 400) for h in restore_hints(root, skip=oriented)]
        except Exception:
            pass
    if request and proj is not None:  # before routing and recall, so the byte budget never cuts it
        lines += open_work_lines(request, lines, proj)
    if request:
        try:
            from . import route
            r = route.classify(request, c.load_manifest(proj) if proj and c.is_managed(proj) else None)
            names = {0: "0 answer", 1: "1 small task", 2: "2 project", 3: "3 programme"}
            lines.append(f"size: {names.get(r['tier'], r['tier'])} · {r.get('family') or family or '-'} · {r.get('task_class', '-')} · {c.clip(r.get('reason', ''), 90)}")
            family = family or r.get("family")
            tier = r["tier"]
            from . import timebox
            box = timebox.for_size(tier, r.get("task_class", ""), r.get("family") or family or "")
            if box:
                lines.append(f"timebox: aim for {box['target']:g} min, stop at {box['stop']:g} min ({box['basis']}); "
                             "at the stop, deliver what is there or re-size and say why")
            elif tier in (2, 3):
                lines.append("timebox: give each plan item a target in minutes; twice it is its stop")
        except Exception:  # routing is optional at boot; never block orientation
            tier = None
        if tier != 0:
            try:
                from . import recall
                hits = recall.recall(request, family=family, k=3, budget_tokens=260, project=proj if proj and c.is_managed(proj) else None, brain_root=root)
                for h in hits:
                    lines.append(f"recall [{h['id']}] {c.clip(h['text'], 170)}")
            except Exception:
                pass
    # Keep within the byte budget: orientation must stay cheap.
    out, size = [], 0
    for l in lines:
        size += len(l.encode()) + 1
        if size > BOOT_LIMIT:
            break
        out.append(l)
    return out


OPEN_MARKS = ("next failing", "bring in", "restored:", "NOT restored", "not restored", "from an earlier chat", "unsaved work", "Unsaved work")


def is_continue(request: str) -> bool:
    """A bare continue trigger ("Continue", "sigue", "keep going")."""
    try:
        from . import route
        r = route.classify(request, None)
        return r.get("task_class") == "resume" and len(request.split()) <= 4
    except Exception:
        return False


def open_work_lines(request: str, lines: list[str], proj: Path) -> list[str]:
    """On a bare Continue with no open work in sight, say so. A chat that
    found the last request already done invented new work from the owner's
    ideas list and edited his notes (T1 trial, 5 Dec): Continue means finish
    open work, not start new work."""
    if not is_continue(request) or any(m in l for l in lines for m in OPEN_MARKS):
        return []
    feats = (proj / ".brain" / "features.json").is_file()
    if feats:
        return ["open work: none, every feature passes and nothing earlier is unsaved. Say where things stand and "
                "release if main lacks it; start nothing new unless he asks."]
    return ["open work: no feature list. Check the last request against the code: if it is met, say so (release "
            "if main lacks it) and start nothing new unless he asks; otherwise finish it."]


def brain_work_lines(root: Path) -> list[str]:
    """With only the brain attached, the work is the brain itself: its open
    tickets are the position, and docs/NEXT_SESSION.md is the handover."""
    data = c.read_json(root / "docs" / "plan" / "tickets.json", {}) or {}
    tickets = [t for t in data.get("tickets", []) if isinstance(t, dict)]
    done = {t.get("id") for t in tickets if t.get("status") == "done"}
    todo = [t for t in tickets if t.get("status") != "done"]
    if not todo:
        return []
    ready = [t for t in todo if all(d in done for d in t.get("deps", []) or [])]
    first = (ready or todo)[0]
    out = [f"brain work: {len(todo)} open ticket(s) in docs/plan/tickets.json · next: {first.get('id')} {c.clip(str(first.get('title', '')), 70)}"]
    if (root / "docs" / "NEXT_SESSION.md").is_file():
        out.append("handover: read docs/NEXT_SESSION.md first, then `brain plan schedule docs/plan/tickets.json`")
    return out


RADAR_EVERY_HOURS = 24


def radar_at_boot() -> bool:
    """True only when BRAIN_RADAR asks for the radar at session start."""
    return os.environ.get("BRAIN_RADAR", "").strip().lower() in ("1", "true", "yes", "on")


def radar_due(root: Path) -> bool:
    """True when no source has been checked in the last day."""
    # Check times live in the untracked checks file since M20; read them the
    # way the radar writes them (final review 2026-11-11, D4).
    from . import radar
    sources = radar.load_state(root)
    stamps = [v.get("last_checked", "") for v in sources.values() if isinstance(v, dict)]
    if not stamps:
        return True
    import datetime as dt
    try:
        newest = max(dt.datetime.fromisoformat(x.replace("Z", "+00:00")) for x in stamps if x)
    except ValueError:
        return True
    return (c.now() - newest).total_seconds() > RADAR_EVERY_HOURS * 3600


def orient_targets(root: Path, proj: Path | None, mode: str) -> list[Path]:
    """Projects that get a continue block: the managed project, else the git
    projects beside the brain (or the one named), at most two."""
    if mode in ("brain-only", "stale-brain"):
        return []
    if proj is not None and c.is_managed(proj):
        return [proj]
    cands = [proj] if proj is not None else []
    try:
        from .state import _work_repos
        cands += [p for p in _work_repos(root) if proj is None or p.resolve() != proj.resolve()]
    except Exception:
        pass
    return [p for p in cands if p is not None and (p / ".git").exists()][:2]


def session_start_lines(root: Path, project: Path | None, skip_branches: bool = False) -> list[str]:
    """Extra orientation that depends on optional modules. Every part is
    guarded: a failure here must never cost the session its start."""
    out: list[str] = []
    if project is not None:
        try:  # an earlier session that never ran `close`: record it now
            from . import ledger
            previous = ledger.mark_open(project)
            if previous:
                out.append("earlier session was not closed: " + c.clip(ledger.repair_unclosed(project, previous), 150))
        except Exception:
            pass
    if project is not None:
        try:  # work an earlier session saved but never committed or released
            from .state import wip_snapshots, chat_branches
            for b in ([] if skip_branches else chat_branches(project)):
                out.append(c.clip(f"work from an earlier chat on branch {b}; see it with `git log --oneline HEAD..{b.split(' ')[0]}`, "
                                  f"bring it in with `git merge {b.split(' ')[0]}`", 300))
            snaps = wip_snapshots(project)
            if snaps:
                out.append(c.clip("unsaved work from an earlier session: " + ", ".join(snaps)
                                  + "; compare with `git diff HEAD <ref> --stat`, restore with `git checkout <ref> -- .`", 300))
        except Exception:
            pass
    try:  # a model update or a bad lesson shows up as a shift in the numbers
        from . import mlearn
        cfg = c.read_json(root / "memory" / "ml_config.json", {}) or {}
        out += [c.clip("alarm: " + a, 180) for a in mlearn.alarms(mlearn.load(root), cfg)[:2]]
    except Exception:
        pass
    # Official news about the models or Claude Code, at most once a day, and
    # only when asked for: the radar uses the network and writes radar state
    # and an inbox file into the brain, which dirtied the brain repository in
    # every working session (2026-12-05 decision). `brain radar` runs it on
    # demand; BRAIN_RADAR=1 brings it back at boot.
    try:
        if radar_at_boot() and radar_due(root):
            from . import radar
            out += [c.clip("news: " + l, 220) for l in radar.due_lines(max_seconds=4, max_lines=2, trust="official", brain_root=root)]
    except Exception:
        pass
    return out


def cmd_detect(args) -> int:
    d = detect(named=args.name, explicit=getattr(args, "project", None))
    if args.json:
        import json
        print(json.dumps(d, indent=2))
    else:
        print(f"mode: {d['mode']}" + (f" · project: {Path(d['project']).name}" if d.get("project") else ""))
        for s in d["siblings"]:
            print(f"  {Path(s['path']).name}: {s['kind']}")
    return 0


HOOKS_OFF = "hooks: off (two-repository chat?) — fallbacks on: checkpoint pushes, close records"


def save_rule(root: Path | None = None) -> str:
    """The one rule that keeps a cut chat's work: each call that writes files
    saves them. Hooks do not cover it: the Stop hook runs at the end of a
    turn, and a chat cut mid-turn (turn limit, closed tab, lost container)
    never gets there (T1 trials, 5 Dec: lost in both arms)."""
    brain = Path(root or c.BRAIN_ROOT) / "bin" / "brain"
    return (f"A chat can be cut at any call: end every call that writes project files with "
            f"`&& python3 {brain} save` (pushes them to a side branch)")


def hooks_off_line(root: Path | None = None) -> str:
    return HOOKS_OFF + ". " + save_rule(root)


def _chat_start(sid: str) -> float | None:
    """When this chat began (its transcript's creation time, a minute early),
    so a project created during it counts as new; None when unknown."""
    try:
        main, _ = c.transcript_paths(sid)
        if main is not None and main.is_file():
            return main.stat().st_ctime - 60
    except OSError:
        pass
    return None


EARLIER_CHAT_HOURS = 24


def owner_messages(sid: str, last: int = 5) -> list[str]:
    """The last few messages the owner typed, oldest first: this chat's, and
    before them those of earlier chats in the same folder whose transcripts
    are still on disk (changed in the last day). A chat cut in its first turns
    never ran boot, so the next chat recovers its request from its transcript
    (e21, 5 Dec: the hookless arm lost the request in 2 of 3 cut chats)."""
    try:
        import time
        from . import learn
        main, _ = c.transcript_paths(sid)
        if main is None:
            return []
        files = []
        if main.parent.is_dir():
            cutoff = time.time() - EARLIER_CHAT_HOURS * 3600
            files = sorted((f for f in main.parent.glob("*.jsonl") if f != main and f.stat().st_mtime >= cutoff),
                           key=lambda f: f.stat().st_mtime)
        if main.is_file():
            files.append(main)
        msgs = [t.strip() for f in files for _ts, t in learn.owner_turns(f) if t.strip()]
        return msgs[-last:]
    except Exception:
        return []


def boot_fallbacks(request: str | None, root: Path | None = None, sid: str | None = None) -> list[str]:
    """What the hooks would have done, done by boot when they did not run.

    Two-repository chats load no repository hooks, so boot itself: says
    whether hooks ran in this chat; saves the request to the project's
    `.brain/REQUESTS.md` and pushes the wip branch (unless the request hook
    already saved this session's message); and marks a new project's session
    open, repairing an earlier one that never ran `close`. Never raises."""
    from . import hookstate
    root = Path(root or c.BRAIN_ROOT)
    sid = sid or c.session_id()
    out: list[str] = []
    on = hookstate.active(sid)
    out.append("hooks: on (" + ", ".join(on) + "). " + save_rule(root) if on else hooks_off_line(root))
    since = _chat_start(sid)
    if (request or owner_messages(sid)) and "UserPromptSubmit" not in on:
        try:
            # The owner's own words from this chat's transcript, when it is on
            # disk: the text Claude passes to boot is often a one-line summary,
            # and a summary is not enough to continue a cut chat (e21 pilot,
            # 5 Dec: 1/3 with the summary). The argument is the fallback.
            msgs = owner_messages(sid)
            done: list = []
            for text in msgs or [request]:
                done += [p for p in st_mod.save_request(root, text, sid, since=since, via="boot") if p not in done]
            if done:
                out.append("request saved: " + ", ".join(f"{p.name}/.brain/REQUESTS.md" for p in done)
                           + " (and the wip branch pushed where a remote exists)")
        except Exception as e:
            out.append(f"request not saved ({type(e).__name__})")
    try:  # managed projects are handled in session_start_lines; new ones here
        from . import ledger
        for p in st_mod._request_targets(root, since):
            if c.is_managed(p) or not (p / ".brain").is_dir():
                continue
            previous = ledger.mark_open(p, sid)
            if previous:
                out.append("earlier session was not closed: " + c.clip(ledger.repair_unclosed(p, previous, root), 150))
    except Exception:
        pass
    return out


def cmd_boot(args) -> int:
    proj = getattr(args, "project", None)
    # Restore first: the request boot saves below is a new file that would
    # block merging an earlier chat's branch that holds the same file.
    restored = restore_all(named=args.name, project=proj) if getattr(args, "restore", False) else []
    fallbacks = boot_fallbacks(args.request)  # before the lines, so "last request:" below shows what it saved
    for l in boot_lines(args.request, named=args.name, project=proj, restored=restored):
        print(l)
    for l in fallbacks:
        print(l)
    return 0


def register(sub) -> None:
    p = sub.add_parser("detect", help="which project is beside the brain and in what state")
    p.add_argument("--name", help="project named by the owner, when several are attached")
    p.add_argument("--project", help="project path (default: BRAIN_PROJECT, the current repository, then the folders beside the brain)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_detect)
    p = sub.add_parser("boot", help="short orientation for the start of a session")
    p.add_argument("request", nargs="?", help="the owner's request, to size it and recall relevant memory")
    p.add_argument("--name")
    p.add_argument("--project", help="project path (default: BRAIN_PROJECT, the current repository, then the folders beside the brain)")
    p.add_argument("--restore", action="store_true", help="first merge the earlier chats' branches into the checked-out branch (clean tree only, never forced)")
    p.set_defaults(func=cmd_boot)
