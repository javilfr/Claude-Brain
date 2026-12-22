"""Find the project beside the brain and print a short orientation.

``boot`` replaces the start-of-session reading list. An earlier setup spent an
estimated 35,000-50,000 tokens reading six documents before doing anything;
this prints about twenty lines, the ones that change what the chat does first:
earlier work that is not here yet, the position, what happened since it was
written, his last messages, the other chats.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from . import branches as br
from . import common as c
from . import contract
from . import said
from . import state as st_mod

BOOT_LIMIT = 3000  # bytes; over it, the least useful lines go first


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
    "continue": "an earlier chat's work was found and is described below",
}


def restore_all(root: Path | None = None, named: str | None = None, project: str | None = None, take: str | None = None) -> list[str]:
    """Bring the main chat's work into every project boot orients, or into the
    brain itself when only the brain is attached. Runs before boot writes
    anything (the saved messages), so a fresh clone's clean tree stays clean."""
    root = Path(root or c.BRAIN_ROOT)
    d = detect(root, named, project)
    proj = Path(d["project"]) if d.get("project") else None
    targets = orient_targets(root, proj, d["mode"]) or ([root] if d["mode"] == "brain-only" and (root / ".git").exists() else [])
    out: list[str] = []
    for target in targets:
        try:
            out += br.restore(target, take=take)
        except Exception as e:
            out.append(f"restore failed in {target.name}: {type(e).__name__}")
    return out


def within(lines: list[tuple[int, str]], limit: int) -> list[str]:
    """The lines in their order, without the least useful ones (highest rank,
    last first) when they do not fit, and a last line that says how many those
    were. Rank 0 always stays."""
    kept = [(r, l) for r, l in lines if l]
    size, whole = lambda: sum(len(l.encode()) + 1 for _, l in kept), len(kept)
    left = lambda: f"{whole - len(kept)} more line(s) did not fit here: `BRAIN branches` and `BRAIN resume` have them"
    while size() + (len(left()) + 1 if len(kept) < whole else 0) > limit and any(r for r, _ in kept):
        worst = max(r for r, _ in kept)
        kept.pop(max(i for i, (r, _) in enumerate(kept) if r == worst))
    return [l for _, l in kept] + ([left()] if len(kept) < whole else [])


LATEST_COMPACTION = 400_000   # tokens; what Claude Code uses by itself for the large models


def early_compaction(project: Path) -> str:
    """A project setting that makes its chats compact far too early. One
    project had 250,000: its chats compacted every four to five minutes and read
    the same files again each time, an estimated 20 to 36% of the cost of the
    two that were looked at."""
    settings = c.read_json(Path(project) / ".claude" / "settings.json", {}) or {}
    env = settings.get("env") if isinstance(settings.get("env"), dict) else {}
    for key, value in (("CLAUDE_CODE_AUTO_COMPACT_WINDOW", env.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW")), ("autoCompactWindow", settings.get("autoCompactWindow"))):
        digits = str(value or "").replace(",", "").replace("_", "")
        if digits.isdigit() and 0 < int(digits) < LATEST_COMPACTION:
            return (f"note: {key} = {value} in this project's .claude/settings.json makes its auxiliary chats compact too early, and each time "
                    "they read everything again (estimated from two of them: 20 to 36% of their cost). Take the line out; if .brain/DECISIONS.md says he asked for it, "
                    "tell him this cost in one sentence and write the new decision there")
    return ""


def project_lines(proj: Path, mode: str, restoring: bool, elsewhere: bool = False) -> list[tuple[int, str]]:
    """The managed project's position, truest first. ``elsewhere``: the main
    chat's branch could not be merged, so the position is the one over there
    and this checkout's own would send the chat back to finished work."""
    m, st = c.load_manifest(proj), st_mod.read_state(proj)
    out = [(1, f"project: {proj.name} · {m.get('project', {}).get('title', '')} · family {m.get('family')} · contract v{m.get('contract')} · "
               f"stage {st.get('stage') or m.get('stage')}")]
    me = br.current_branch(proj)
    kids = br.registered(proj, "HEAD")
    if me in kids:
        return out + [(0, f"this is the auxiliary chat {kids[me]}: its job is .brain/chats/{kids[me]}.md and its branch is {me}. "
                          "The main chat merges and releases")]
    out += [(0, l) for l in [st_mod.own_branch_line(proj)] if l]
    out += [] if elsewhere else [(1, l) for l in st_mod.position_lines(proj)]
    warn = st_mod.lease_warning(st)
    if warn and not restoring:  # the restore already says it in its own words
        out.append((1, "WARNING: " + warn))
    rq, needs = st_mod.req_counts(proj), st_mod.open_needs(proj)
    if rq.get("broken"):
        out.append((0, "PROBLEM: .brain/requirements.jsonl has an unreadable line; run `brain req check` and repair it first"))
    if rq["total"] or needs:
        out.append((2, (f"requirements: {rq['done']}/{rq['total']} done, {rq['open']} open · " if rq["total"] else "") + f"waiting for him: {len(needs)}"
                       + (f" ({c.clip('; '.join(needs), 160)})" if needs else "")))
    chats = st_mod.chats_line(proj)
    if chats:
        out.append((1, chats))
    return out + [(2, early_compaction(proj))]


def boot_lines(request: str | None = None, brain_root: Path | None = None, named: str | None = None, project: str | None = None,
               restore: bool = False, restored: list[str] | None = None, take: str | None = None) -> list[str]:
    """``restore`` brings in the main chat's work first; ``restored`` is what a
    caller's own restore_all() already did."""
    root = Path(brain_root or c.BRAIN_ROOT)
    did = restore or restored is not None
    restored = list(restored or [])
    if restore:
        restored += restore_all(root, named, project, take)
    d = detect(root, named, project)
    mode, proj = d["mode"], Path(d["project"]) if d.get("project") else None
    managed = bool(proj and c.is_managed(proj))
    elsewhere = [r for r in restored if r.startswith("NOT restored: ") and "where that work stands" in r]
    lines: list[tuple[int, str]] = [(0, c.clip(r, 1100 if r in elsewhere else 420)) for r in restored]
    if managed and c.manifest_problem(proj):
        lines.append((0, f"project: {proj.name} · PROBLEM: {c.manifest_problem(proj)}"))
    elif managed and mode in ("work", "choose", "migrate"):
        lines += project_lines(proj, mode, bool(restored), bool(elsewhere))
        if d.get("others"):
            lines.append((1, "also attached: " + ", ".join(d["others"]) + " (using the most recently active)"))
    elif proj:
        lines.append((1, f"project folder: {proj.name}"))
    elif d.get("others"):
        lines.append((0, "attached: " + ", ".join(d["others"])))
    found = bool(restored)
    for target in orient_targets(root, proj, mode):
        try:
            if not did:
                br.fetch(target, timeout=40)
            away = br.open_lines(target) if did else st_mod.unrestored(target)
            found = found or any("not here" in l for l in away)
            lines += [(0 if "not here" in l or l.startswith("NOT merged yet") else 1, c.clip(l, 560)) for l in away]
        except Exception:
            pass
        try:
            from . import orient
            block = orient.orient_lines(target)
        except Exception:
            block = []
        found = found or bool(block)
        lines += block
        try:
            lines += [(1 if i == 0 else 2, f"he wrote {m}") for i, m in enumerate(said.recent(target, 3))]
            lines += [(2, l) for l in st_mod.lesson_lines(target, 3)]
        except Exception:
            pass
    if found and mode in ("bootstrap", "adopt"):  # a fresh clone of a near-empty main is not a new project
        mode = "continue"
    lines.insert(0, (0, f"brain: {root.name} · mode: {mode}" + (f" · {MODE_HELP[mode]}" if MODE_HELP.get(mode) else "")))
    models = c.read_json(root / "memory" / "models.json", {}) or {}
    age = c.days_since(models.get("verified_on", ""))
    if age > int(models.get("recheck_days", 90)):
        lines.append((3, f"note: model facts were verified {age} days ago; re-check memory/models.json before relying on prices or model names"))
    if mode == "brain-only":
        lines += [(1, l) for l in brain_work_lines(root)]
        if not did and (root / ".git").exists():
            br.fetch(root, timeout=40)
        lines += [(2, c.clip(l, 560)) for l in (br.open_lines(root) if (root / ".git").exists() else [])]
    lines += [(4, l) for l in session_start_lines(root, proj if managed and mode in ("work", "choose") else None)]
    if request and proj is not None:
        lines += [(1, l) for l in open_work_lines(request, [l for _, l in lines], proj)]
    if request and not is_continue(request):
        try:
            from . import route
            r = route.classify(request, c.load_manifest(proj) if managed else None)
            names = {0: "0 answer", 1: "1 small task", 2: "2 project", 3: "3 programme"}
            lines.append((3, f"size: {names.get(r['tier'], r['tier'])} · {r.get('family') or '-'} · {r.get('task_class', '-')} · {c.clip(r.get('reason', ''), 90)}"))
        except Exception:  # routing is optional at boot; never block orientation
            pass
    return within(lines, BOOT_LIMIT)


# In the trials of 22 December most chats that were asked this had read all they needed after a minute or two and then ran the
# whole suite, or waited for an installation: he got the answer after 12 to 17 minutes. Asked for the state and then to go on,
# four chats of five knew the answer after half a minute, kept it in their thoughts and worked on; the one line that let them
# start a check "in the background meanwhile" was enough to carry them past it. So his words are quoted, the parts of the
# answer are named, and nothing is started before it. Printed last; `unsaid` comes back to it.
WHERE = ("he wrote \"{}\". If that asks how things stand, he gets that answer first: read these lines and the records they name, a minute or two, "
         "and then write it to him as a message with its parts: what is finished, what is not, what only he can do, what you do next. Nothing else is started before it, no install, check, build, picture or skill; "
         "a sentence in your thoughts is not it, he never sees those. Finished is only what a release, a check or his own word shows; what the records call empty, missing or unmeasured, and what nobody checked, is named as that. "
         "What only he can do stands there as the steps themselves, not as the number of an item. \"Get everything in place\" is done by what was restored above. If he also wants the work to go on, the next call stands in the same reply, right behind the answer: "
         "a reply without a call ends your turn, and what it promises stands still until he writes again. If he only asked, end there: a check whose result the answer lacks is started last, in the background, its end wakes you, and he gets the result then")
_IT = r"(?:it|we|you|things|this|that|everything|(?:the|my|our) (?:\w+ ){0,3}?\w+)"
_ASKS_WHERE = re.compile(  # at the start of a sentence or of a part of one: "a page that shows what is left" asks for a page
    r"(?:^|[.,:;!?¿¡\n(]\s*|\b(?:hey|hi|me|us|know|and|but|say|so|ok|okay|of|with|please|then|first|y|dime|saber|cu[eé]ntame|dame)\s+)(?:"
    # where are we, where does the project stand, where we left off
    r"where (?:are|were) (?:we|you|things)\b|where (?:do|did|does) " + _IT + r" (?:stand|leave off|leave it|stop|get to)\b|where " + _IT + r" (?:are|is|stands?|stood|at|left off)\b"
    r"|where(?:'s|’s|s| is) " + _IT + r"(?: at| now)?\W*(?:$|[.?!])"
    # what is done, what did you do today, what still needs to be done, what is next
    r"|what(?:'s|’s|s| is| are)? (?:has been |have you |did you |have we |did we |we |still )?(?:already |still |now )?(?:needs? to be |get |got |to )?(?:do|done|finished?|left|missing|open|pending|remains?|remaining|next)\b"
    r"|what(?:'s|’s|s| is) the (?:progress|state|status|situation|plan now)\b"
    # how far, how is it going, how much is left, are you done
    r"|how far (?:along |are |is |did |have |has )?" + _IT + r"\b|how(?:'s|’s|s| is| are) " + _IT + r" (?:going|doing|coming(?: along)?|looking)\b(?! to\b)|how much (?:is |more )?(?:still )?(?:left|remains|to do)\b"
    r"|(?:are (?:you|we)|is " + _IT + r"|did " + _IT + r") (?:all |already )?(?:done|finish|finished|ready|complete)(?: yet| already| now)?\W*(?:$|[.?!])"
    # status, an update
    r"|any (?:news|progress|updates?)\b|(?:catch|bring) me up\b|update me(?! \w)|(?:give me |send me |i want |i need |can (?:you|i) (?:give me|get|have) )(?:a |an |the )?(?:\w+ ){0,2}?(?:update|status|summary|state of play)\W*(?:$|[.?!,]| (?:of|on|about|please))"
    r"|(?:(?:the |a |project |quick )*(?:status|progress|update|state of play)|summary of where \w+.*)(?: (?:of|on) .{1,40}| please| update| report)?\W*$"
    # Spanish
    r"|(?:por )?d[oó]nde (?:nos )?(?:estamos|vamos|vas|quedamos|qued[oó]\W*$|quedaste)\b|en qu[eé] (?:punto|fase|estado)\b|c[oó]mo (?:vamos|va|van|vas|sigue|est[aá]mos|est[aá] (?:todo|el|la))\b(?! a \w+(?:se|r)\b)"
    r"|qu[eé] (?:tal va|nos falta|te falta|falta|queda|hay hecho|est[aá] hecho|se ha hecho|llevamos|has hecho|hiciste|hicimos|sigue)\b(?! (?:mejor|m[aá]s|en)\b)|cu[aá]nto (?:falta|queda)\b"
    r"|(?:ya )?(?:terminaste|acabaste|terminamos|est[aá] (?:listo|lista|terminad[oa]|hecho))\b|ponme al d[ií]a\b|(?:alguna )?novedad(?:es)?\b|(?:el |un )?(?:resumen|estado|avance)(?: (?:del? |general).{0,40})?\W*$)", re.I)


def asked_where(request: str) -> str:
    """His words from about where he asks how things stand, "" when he does not. Only in a message short enough to be about that."""
    m = _ASKS_WHERE.search(request) if len(request.split()) <= 60 else None
    return c.clip(" ".join(request[request.rfind(" ", 0, max(0, m.start() - 8)) + 1:].split()), 100) if m else ""


def unsaid(words: list[str]) -> str:
    """One line after a command of the brain while he waits for that answer: from a minute after he asked, once a minute, three times at most."""
    from . import hookstate, said
    if words[:1] in (["boot"], ["detect"], ["hook"]):
        return ""
    his = said.unanswered()
    ask = asked_where(his[1]) if his else ""
    if not ask:
        return ""
    mark, now = hookstate.state_dir() / f"{hookstate._safe(c.session_id())}.unsaid", c.now().timestamp()
    seen = c.read_json(mark, {}) or {}
    n = seen.get("n", 0) if seen.get("at") == his[0] else 0
    asked = said.parse_time(his[0])
    if n >= 3 or now - (seen.get("last", 0) if n else asked.timestamp() if asked else 0) < 60:
        return ""
    c.write_json(mark, {"at": his[0], "n": n + 1, "last": now})
    return f"he wrote \"{ask}\" and has had no answer since. If that asks how things stand, write it now, as a message he can read, before the next call; then go on"


OPEN_MARKS = ("next failing", "restored", "not here", "chats:", "next: ", "planned then: ", "NOT merged yet")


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
    if any(not br.is_bookkeeping(f) for _, f in br.changed(proj)):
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
        return ["to change the brain itself: read docs/NEXT_SESSION.md"] if (root / "docs" / "NEXT_SESSION.md").is_file() else []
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


def session_start_lines(root: Path, project: Path | None) -> list[str]:
    """Extra orientation that depends on optional modules. Every part is
    guarded: a failure here must never cost the session its start."""
    out: list[str] = []
    if project is not None:
        try:  # an earlier session that never ran `close`: record it now
            from . import ledger
            previous = ledger.mark_open(project)
            if previous:
                out.append("earlier session was not closed: " + c.clip(ledger.repair_unclosed(project, previous, root), 150))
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


def save_rule(root: Path | None = None) -> str:
    """The one rule that keeps a cut chat's work: each call that writes files
    saves them. Hooks do not cover it: the Stop hook runs at the end of a
    turn, and a chat cut mid-turn (turn limit, closed tab, lost container)
    never gets there (T1 trials, 5 Dec: lost in both arms)."""
    brain = Path(root or c.BRAIN_ROOT) / "bin" / "brain"
    return (f"A chat can be cut at any call: end every call that writes project files with "
            f"`&& python3 {brain} save` (it pushes them to a side branch and keeps his messages)")


def hooks_line(on: list[str], root: Path | None = None) -> str:
    return ("hooks: on (" + ", ".join(on) + "). " if on else "hooks: off, as in every chat with two repositories. ") + save_rule(root)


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


def boot_fallbacks(request: str | None, root: Path | None = None, sid: str | None = None, cut: bool = False) -> list[str]:
    """What boot does itself because two-repository chats load no repository
    hooks: saves every message he has sent (this chat's, and those of a chat
    in the same folder that was cut before it ran any command), pushes them,
    and marks a new project's session open. ``cut``: boot has ended the push
    of the message hook, so the snapshot is made here. Never raises."""
    from . import hookstate
    root = Path(root or c.BRAIN_ROOT)
    sid = sid or c.session_id()
    out: list[str] = [hooks_line(hookstate.active(sid), root)]
    since = _chat_start(sid)
    try:
        targets = st_mod._request_targets(root, since)
        done = []
        for p in targets:
            # A chat cut in its first turns never ran a command, so the next
            # chat recovers its request from its transcript (e21, 5 Dec: the
            # hookless arm lost the request in 2 of 3 cut chats).
            n = sum(said.add(p, said.turns(f)[0]) for f in said.earlier_chats(sid)) + said.sync(p, sid)
            main, _ = c.transcript_paths(sid)
            if not n and request and not (main and main.is_file()) and not hookstate.active(sid):
                n = said.add(p, [(c.now_iso(), request)])
            if n:
                done.append(p)
            if n or cut:
                br.snapshot(p, sid)
        if done:
            out.append("his messages saved: " + ", ".join(f"{p.name}/{said.REQUESTS}" for p in done))
    except Exception as e:
        out.append(f"his messages were not saved ({type(e).__name__})")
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


def kit_lines(name: str | None, project: str | None) -> list[str]:
    """Bring the brain's own texts in the project up to date; never raises."""
    try:
        d = detect(c.BRAIN_ROOT, name, project)
        proj = Path(d["project"]) if d.get("project") and d["mode"] == "work" else None
        line = contract.update_texts(proj) if proj and c.is_managed(proj) else ""
    except Exception as e:
        line = f"the brain's texts in this project were not checked ({type(e).__name__})"
    return [line] if line else []


def cmd_boot(args) -> int:
    proj, take = getattr(args, "project", None), getattr(args, "take", None)
    cut = st_mod.stop_push()  # it must not photograph a folder that is half restored
    # Restore first: the messages boot saves below are a new file that would
    # block merging an earlier chat's branch that holds the same file.
    restored = restore_all(named=args.name, project=proj, take=take) if getattr(args, "restore", False) or take else None
    fallbacks = boot_fallbacks(args.request, cut=cut)  # before the lines, so "he wrote" below shows what it saved
    for l in boot_lines(args.request, named=args.name, project=proj, restored=restored):
        print(l)
    # Last: its commit is not his work, and before the lines it made a check that is green on this code look old.
    for l in fallbacks + (kit_lines(args.name, proj) if restored is not None else []) + ([WHERE.format(ask)] if (ask := asked_where(args.request or "")) else []):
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
    p.add_argument("--restore", action="store_true", help="first bring the main chat's work into the checked-out branch (never forced)")
    p.add_argument("--take", help="with --restore: the branch or snapshot to bring in, instead of the one boot finds")
    p.set_defaults(func=cmd_boot)
