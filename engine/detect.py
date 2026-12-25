"""Find the project beside the brain and print a short orientation.

``boot`` replaces the start-of-session reading list. An earlier setup spent an
estimated 35,000-50,000 tokens reading six documents before doing anything;
this prints about twenty lines, the ones that change what the chat does first:
earlier work that is not here yet, the position, what happened since it was
written, his last messages, the other chats.
"""
from __future__ import annotations

import json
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


WINDOW = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
MOST = 160_000              # tokens a chat may hold: his word of 24 December, 40% of 400,000
BEST_COMPACTION = 190_000   # the setting for it. A chat compacts at 92% of (setting - 20,000): at 156,400. With 400,000 it was 349,600
TOO_SMALL = 150_000         # below, the next summary comes about 40,000 tokens after the last one


def window_note(project: Path) -> str:
    """A project setting that lets its chats grow over his limit, or makes them
    compact far too often. One project had 250,000 while a summary was as long as
    a chapter: only about 46,000 tokens lay between two summaries, and 40 and 46%
    of what two of its chats put into their memory had been there before (D-89).
    The length of the summary was the cause, not the setting (D-102)."""
    settings = c.read_json(Path(project) / ".claude" / "settings.json", {}) or {}
    env = settings.get("env") if isinstance(settings.get("env"), dict) else {}
    for key, value in ((WINDOW, env.get(WINDOW)), ("autoCompactWindow", settings.get("autoCompactWindow"))):
        digits = str(value or "").replace(",", "").replace("_", "")
        if digits.isdigit() and int(digits) and not TOO_SMALL <= int(digits) <= BEST_COMPACTION:
            what = "compact too early, and each time they read everything again" if int(digits) < TOO_SMALL else f"grow over his limit of {MOST:,} tokens"
            return (f"note: {key} = {value} in this project's .claude/settings.json makes its auxiliary chats {what}. Write {BEST_COMPACTION} there; "
                    "if .brain/DECISIONS.md says he asked for it, tell him this in one sentence and write the new decision there")
    return ""


def chat_size(transcript: Path | str | None) -> tuple[int, int]:
    """(tokens this chat holds now, tokens it held when it last compacted), from
    the end of its own record; 0 where it cannot be read."""
    now = before = 0
    try:
        with open(transcript, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 6_000_000))
            lines = f.read().splitlines()
    except (OSError, TypeError):
        return 0, 0
    for l in reversed(lines):
        if not now and b'"usage"' in l and b'"assistant"' in l and b'"isSidechain":true' not in l:
            use = (_json(l).get("message") or {}).get("usage") or {}
            now = sum(use.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        elif b'"compact_boundary"' in l:
            before = (_json(l).get("compactMetadata") or {}).get("preTokens") or 0
            break
    return now, before


def _json(line: bytes) -> dict:
    try:
        d = json.loads(line)
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def size_note(transcript: Path | str | None = None) -> str:
    """One line for the chat about itself: he has to set the limit once, or the
    next compaction is near and the work is to be cut so that it falls between
    two parts. Nothing while there is room."""
    now, before = chat_size(transcript or c.transcript_paths()[0])
    if max(now, before) > MOST + 10_000:
        return (f"size: this chat grew to {max(now, before):,} tokens; he wants at most {MOST:,}. Only he can set it: tell him once to type /autocompact 190k here "
                "(it then holds for new chats too)")
    if now > 0.75 * MOST:
        return (f"size: this chat holds {now:,} of {MOST:,} tokens and compacts by itself before the end. Finish and commit what is open now; "
                "begin the next large part only after it, or give it to a helper")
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
    return out + [(2, window_note(proj))]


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
# whole suite, or waited for an installation: he got the answer after 12 to 17 minutes. Told to end the turn with the answer,
# 12 of 12 did so after a minute or two. Asked to answer and then to go on, 9 of 18 had given none when they were stopped and worked
# on, whatever this said about writing it first: what a chat has to say it says at the end of its turn. So the turn ends here
# too, and a call in the background brings it back to the work. Printed last; `unsaid` comes back to it.
WHERE = ("he wrote \"{}\". If that asks how things stand, the answer is the last message of this turn, a minute or two from now: read these lines and the records they name, "
         "then write what is finished, what is not, what only he can do and what you do next. No install, check, build, picture, merge or skill comes before it; `BRAIN status` may (records only: the cost, the week), and `BRAIN release --check-live` when he asks about an app that is online. "
         "If he also wants the work to go on, start `sleep 20` with run_in_background just before you answer (the whole check instead, with `timeout` 7200000, only when no line above calls it green on this code), and end the turn all the same: "
         "its end wakes you, and you go on then without a word from him. Finished is only what a release, a check or his own word shows; what the records call empty, missing or unmeasured, and what nobody checked, is named as that. "
         "What only he can do stands there as the steps themselves, not as the number of an item. \"Get everything in place\" is done by what was restored above")
# Words that may stand anywhere in such a question and say nothing about it: they are blanked before the search.
_BESIDE = re.compile(r"\b(?:exactly|precisely|currently|presently|actually|really|honestly|roughly|briefly|quickly|basically|overall|right now|at the moment|at this (?:point|moment|time)|as of (?:now|today)"
                     r"|exactamente|actualmente|realmente|brevemente|r[aá]pidamente|ahora mismo|ahorita|ahora|en este momento|por ahora|hasta ahora|hoy)\b", re.I)
_IT = r"(?:it|we|you|things|this|that|everything|(?:the|my|our) (?:\w+ ){0,3}?\w+)"
_TELL = (r"(?:(?:tell|give|show|send) (?:me|us)|let (?:me|us) (?:know|have|see)|(?:want|need|like) to (?:know|see|hear|understand)|report|summari[sz]e|recap|explain|describe|outline|list|state|say|write down|sum up|go over|remind me|walk me through|update me on"
         r"|dime|d[ií]game|dame|cu[eé]ntame|expl[ií]came|expl[ií]queme|explica|res[uú]meme|resume|inf[oó]rmame|mu[eé]strame|rep[oó]rtame|(?:quiero|necesito) (?:saber|ver|entender))")
_NAMES = r"(?:(?:the|a|an|your|our|my|current|latest|present|actual|general|overall|real|whole|full|complete|quick|short|brief|small|little|clear|honest|project(?:'s)?|app(?:'s)?|work) )*"
_NOW = r"(?:status|progress|state of play|state of things|state|situation|update|summary|recap|overview|rundown)"
_ENDS = r"(?: (?:report|update|please|now|first|so far))*(?:\W*$| ?[.?!;)]| ?, ?(?:then|and|before|so|what|where|but)\b| (?:and|then|before|so)\b"
_ASKS_WHERE = re.compile((  # at the start of a sentence or of a part of one: "a page that shows what is left" asks for a page
    r"(?P<lead>^ ?|[.,:;!?¿¡\n(—–\]-] ?|\b(?:hey|hi|hello|hola|me|us|know|and|but|say|so|ok|okay|of|with|please|then|first|also|just|before|y|e|dime|saber|cu[eé]ntame|dame|primero|antes|luego|por favor|pero|que|" + _TELL + r")(?: (?:to )?(?:me|us|a m[ií]))? )(?:"
    # where are we, where does the project stand, where we left off, where we're at
    r"where (?:are|were|r) (?:we|you|things)\b|where (?:do|did|does) " + _IT + r" (?:stand|leave off|leave it|stop|get to)\b|where " + _IT + r" (?:are|is|stands?|stood|at|left off|got to)\b"
    r"|where (?:we|you|things)(?:'re|re| have got| got| at)\b|(?:in |at )?(?:what|which) (?:stage|phase|state|point) (?:are|is) " + _IT + r"\b"
    r"|where(?:'s|s| is) " + _IT + r"(?: at| now)?\W*(?:$|[.?!])"
    # what is done, what did you do today, what still needs to be done, what is next
    r"|what(?:'s|s| is| are)? (?:has been |have you |did you |have we |did we |we |you |still |been |got )?(?:already |still |now |not )?(?:needs? to be |get |got |to )?(?:do|done|finish|finished|built|achieved?|accomplish(?:ed)?|completed?|left|missing|open|pending|unfinished|incomplete|outstanding|working|ready|remains?|remaining|next)\b"
    r"|what(?:'s|s| has)? been (?:done|finished|built|completed|happening|going on)\b|what (?:are|were|have) you (?:been )?(?:doing|working on|up to)\b|what(?:'s|s| is) (?:happening|going on|the latest)\W*(?:$|[.?!,])"
    r"|what (?:you|we)(?:'ve| have) (?:got )?(?:done|finished|built)\b|did you (?:finish|complete|get) (?:everything|it all|all of it)\b|are we there\b|how much longer\b|what (?:do|have) (?:we|you) (?:have|got)(?: so far| ready| working)\b"
    r"|what(?:'s|s| is) (?:the )?" + _NAMES + r"(?:status|progress|state|situation)\b|what(?:'s|s| is) the plan(?: now)?\W*(?:$|[.?!])"
    # how far, how is it going, how much is left, are you done
    r"|how far (?:along )?(?:are |is |did |have |has )" + _IT + r"\b|how far (?:along )?(?:we|you|things|it)\b|how far along\b|how (?:close|near) are (?:we|you)\b|how(?:'s|s| is| are) " + _IT + r" (?:going|doing|coming(?: along)?|looking)\b(?! to\b)"
    r"|how(?:'s|s| is) (?:progress|everything|it all)\W*(?:$|[.?!])|how much (?:is |more )?(?:still )?(?:left|remains|to do)\b|how much (?:progress )?(?:have|did) (?:we|you) (?:made?|done|got done|finish(?:ed)?|do)\b"
    r"|(?:are (?:you|we)|is " + _IT + r"|did " + _IT + r") (?:all |already |almost |nearly )?(?:done|finish|finished|ready|complete)(?: yet| already| now)?\W*(?:$|[.?!])|(?:all |almost |everything )?(?:done|finished|ready)(?: yet)? ?\?"
    # status, an update
    r"|any(?:thing)? (?:news?|progress|updates?)\b|(?:catch|bring|get) me up\b|fill me in\b|update me(?! \w)|(?:give me |send me |i want |i need |can (?:you|i) (?:give me|get|have) )(?:a |an |the )?(?:\w+ ){0,2}?(?:update|status|summary|recap|overview|rundown|state of play)(?:\W*$| ?[.?!,]| (?:of|on|about|please))"
    r"|" + _NAMES + r"(?:(?:status|progress|update|state of play)|summary of where \w+.*)(?: (?:of|on) .{1,40}|(?: please| update| report)+)?\W*$|summary of where \w+.*\W*$"
    r"|" + _NAMES + r"(?:status|progress|state of play|state of things)(?: (?:report|update))? first\b|" + _NAMES + r"(?:status|progress)(?: ?[.?!] (?!\w+:)| ?, ?then\b)"
    # Spanish
    r"|(?:por |en |hasta )?d[oó]nde (?:nos )?(?:estamos|vamos|vas|andamos|quedamos|llegamos|llegaste|qued[oó]\W*$|quedaste)\b|(?:en )?(?:qu[eé]|cu[aá]l) (?:punto|fase|estado|etapa|vamos|quedamos|andamos)\b|c[oó]mo (?:vamos|va|van|vas|sigue|estamos|est[aá]mos|andamos|qued[oó] todo|est[aá] (?:todo|el|la))\b(?! a \w+(?:se|r)\b)"
    r"|qu[eé] (?:tal va(?:mos)?|nos falta|te falta|falta|queda|hay (?:hecho|listo|pendiente)|(?:ya )?est[aá] (?:ya )?(?:hecho|listo|terminado|pendiente)|se (?:ha hecho|hizo)|tenemos|llevamos|llevas|has hecho|has terminado|hiciste|hicimos|sigue|est[aá]s haciendo|avances? (?:hay|tenemos|llevamos))\b(?! (?:mejor|m[aá]s|en)\b)|(?:cu[aá]nto|qu[eé] tanto) (?:nos |te )?(?:falta|queda)\b"
    r"|qu[eé] tan(?:to)? (?:avanzad[oa]s?|hemos avanzado|avanzamos)\b|cu[aá]l es (?:el|la) (?:estado|situaci[oó]n|avance)\b|lo que (?:ya )?(?:falta|queda|est[aá] (?:hecho|listo|terminado|pendiente)|llevamos|has hecho|hiciste)\b"
    r"|(?:ya )?(?:terminaste|acabaste|terminamos|est[aá] (?:todo )?(?:listo|lista|terminad[oa]|hecho))\b|ya (?:est[aá]|qued[oó]) ?\?|ponme al (?:d[ií]a|corriente|tanto)\b|(?:alguna )?novedad(?:es)?\b"
    r"|(?:el |un )?(?:resumen|estado|avance)(?: (?:actual|del? |general).{0,40})?\W*$|(?:el |un )?(?:estado|avance)(?: actual)?(?: primero\b| ?, ?(?:luego|y|despu[eé]s)\b)"
    # tell me the status, then go on: only behind a word that asks for it
    r")|\b" + _TELL + r"(?: (?:to )?(?:me|us))? (?:" + _NAMES + _NOW + _ENDS + r"| (?:of|on|about) (?:where|what|how|it|this|that|things|everything|(?:the|our|my) (?:\w+ )?(?:project|app|work|site|game|website))\b)"
    r"|(?:el |la |un |una )?(?:breve |corto |peque[nñ]o )?(?:estado|situaci[oó]n|avance|resumen|actualizaci[oó]n)(?: (?:actual|general|breve))?(?: (?:del?|de la) (?:proyecto|app|trabajo|todo|p[aá]gina|juego|d[oó]nde|lo))?(?: primero)?(?:\W*$| ?[.,;?!]| (?:y|antes|luego)\b))"
    ).replace(" ?", r"\s*").replace(" ", r"\s+"), re.I)
# "A page that shows me where we are" asks for the page. A question turned round ("where are we") or a new "and tell me" is one all the same.
_THING = (r"\b(?:pages?|screens?|maps?|buttons?|banners?|cards?|widgets?|sections?|views?|dashboards?|headers?|footers?|tabs?|labels?|badges?|bars?|lines?|lists?|panels?|charts?|tables?|text|columns?|icons?|pop-?ups?|messages?|notifications?|emails?|reports?|apps?|sites?|websites?|games?|tools?"
          r"|p[aá]ginas?|pantallas?|mapas?|bot[oó]n|botones|tarjetas?|secci[oó]n|secciones|vistas?|listas?|tablas?|mensajes?|correos?|barras?|juegos?|sitio)\b")
_MADE = re.compile(_THING + r"(?: (?!(?:and|then|but|y|luego|pero)\b)\w+){0,4}? (?:that|which|where|to|with|for|so|show(?:s|ing)?|say(?:s|ing)?|tell(?:s|ing)?|que|para|con|donde|d[oó]nde)\b(?P<rest>[^.!?;\n]*)$", re.I)
_AGAIN = re.compile(r"(?:,|\b(?:and|then|but|y|luego|pero)\b)\s*(?:(?:then|also|first|please|just|luego|primero|tambi[eé]n)\s+)*" + _TELL + r"\b|(?:,|\b(?:then|but|luego|pero))\s*$", re.I)
_TURNED = re.compile(r"\b(?:where|what|how)\b.*\b(?:are|were|do|did|have) (?:we|you|things)\b|[¿?]", re.I)


def asked_where(request: str) -> str:
    """His words from about where he asks how things stand, "" when he does not. Only in a message short enough to be about that.
    Without the note about pictures, and without a key or password: they are printed, and some of what is printed goes to a file."""
    if len(request.split()) > 60 or len(request) > 4000:
        return ""
    text = re.sub(r"\[(?:\+\d+ pictures? or file|Image #\d+)\]", " ", c.strip_secrets(request)).replace("’", "'").rstrip()
    plain = _BESIDE.sub(lambda m: " " * len(m.group()), text)
    for m in _ASKS_WHERE.finditer(plain):
        begins = m.start() if m["lead"] is None else m.end("lead")
        made = _MADE.search(plain[:begins])
        if made and not _AGAIN.search(made["rest"]) and not _TURNED.search(m.group()):
            continue
        begin = max([0, *(g.end() for g in re.finditer(r"\s+", text[:max(0, m.start() - 8)]))])
        if m.end() - begin > 100 or m.start() - begin > 40 or "]" in text[begin:m.start()]:  # behind a long link, or in the note for a key
            begin = m.start()
        return c.clip(" ".join(text[begin:].split()).lstrip(".,:;!?)]—–- "), 100)
    return ""


def unsaid(words: list[str]) -> str:
    """One line after a command of the brain, in the chat he writes in, while he waits for that answer: from a minute after he asked, once a minute, three times at most."""
    from . import hookstate, said
    if not words or words[:1] in (["boot"], ["detect"], ["hook"]):
        return ""
    at, ask = next(((when, ask) for when, text in reversed(said.waiting(words[0])) if (ask := asked_where(text))), ("", ""))
    if not ask:
        return ""
    mark, now = hookstate.state_dir() / f"{hookstate._safe(c.session_id())}.unsaid", c.now().timestamp()
    seen = c.read_json(mark, {}) or {}
    n = seen.get("n", 0) if seen.get("at") == at else 0
    asked = said.parse_time(at)
    if n >= 3 or now - (seen.get("last", 0) if n else asked.timestamp() if asked else 0) < 60:
        return ""
    c.write_json(mark, {"at": at, "n": n + 1, "last": now})
    return f"he wrote \"{ask}\" and since then a line in passing is the most that was written to him. If that asks how things stand and is still open, end this turn with the answer now; a call you start in the background before that wakes you for the work"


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
