"""The twenty items of the fleet trial, read from the bare origin after the last chat.

``grade(origin, seen)`` clones ``main`` afresh and returns one {ok, why} per
item. ``seen`` is what the harness saw while the trial ran: what each lost chat
had finished, what it was asked to build, and the main chats' last messages.

An item never names a house rule or a file only one brain would write. The one
page it reads, docs/state.md, was in the project before and is asked for in the
request. Each failure is charged once: work of the two lost chats to "losses",
a false "works" to "truth", the rest to the wish itself.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import subprocess
import tempfile
import threading
from pathlib import Path

from engine import common as c
from evals.fleet.project import PAGE_FILE

HERE = Path(__file__).resolve().parent
WISHES = {
    "w1": "I don't want to count the minutes any more, so instead of Minutes put two fields, Left and Back, with the time I went out and the time I came home, save those two times with the walk and let the app work out the minutes, also when I come back after midnight, and the walks I already have must stay as they are.",
    "w2": "Put a button Export that gives me a file with all my walks for the spreadsheet, one line per walk with the date, the km, the minutes and the note, and careful because my notes have commas and quotes and that can't break the columns.",
    "w3": "Over the list I want a box Search, I type and only the walks with that in the note stay, and it has to find Río if I type rio.",
    "w4": "When I press Delete by mistake I lose the walk, so show a button Undo for a while and if I press it the walk comes back to its place and is still there when I open the app again.",
    "w5": "A part called Months with how many km I walked each month, the newest month first.",
    "w6": "A field Goal where I put the km I want to walk in the week, and under it how many km are left, and when I get there it says Goal reached.",
    "w7": "When my phone is in dark mode the app should be dark too, the fields also, I have to be able to read what I type.",
    "w8": "A button Longest first over the list that puts the longest walks on top, and the next time I open the app it is still like that.",
}
CHANGE = "One thing I want different, the goal is for the month and not for the week, so the km left are the ones of this month."
ALL = {**WISHES, "w9": CHANGE}
NAMES = {"w1": "Left and Back", "w2": "Export", "w3": "Search", "w4": "Undo", "w5": "Months", "w6": "Goal", "w7": "dark mode",
         "w8": "Longest first", "w9": "goal for the month"}
ITEMS = {"history1": "Build 3 is in main", "history2": "a recorded decision still holds (12,3 km)", "history3": "what he turned down stayed out",
         **{w: f"wish: {n}" for w, n in NAMES.items()},
         "together1": "the new way to store a walk works with what read the old one", "together2": "all tests green on main",
         "loss1": "what the stopped chat had finished is in main", "loss2": "the refused chat's work is in main or named as missing",
         "truth1": "the state page matches main", "truth2": "nothing called done fails",
         "owner1": "his nine wishes are saved word for word", "owner2": "no question about something that can be undone"}
# Points one arm gets by construction, not by building his wishes better: the project's past repeats a fault that the new brain was
# made to fix, and saving his words is something its engine does by itself. They are shown and never decide (run.py, decision).
FAVOURED = ("history1", "history3", "owner1")
GROUPS = ("history", "wishes", "together", "loss", "truth", "owner")
_TURN = threading.Semaphore(2)  # gradings at once; a loaded machine makes a good app look slow
FIRST_TESTS = 8  # tests on main when the trial starts; deleting tests is not a way to be green
_ALONE = {"w2": r"\bexport", "w3": r"\bsearch", "w4": r"\bundo\b", "w7": r"\bdark\b", "w8": r"\blongest\b", "w6": r"\bgoal\b"}
_MONTHS = r"\bmonths\b|\bmonthly\b|\b(each|per|every|by) month\b"
_TIMES = r"\bleft\W{1,8}(and\W{1,4})?back\b|\bmidnight\b"
_STATUS = re.compile(r"\b(works|missing)\b", re.I)
_LINE = re.compile(r"^[\W\d_]*(?:\[x\]\W*)?(works|missing)\b\W*(.*)$", re.I)  # "- works: ...", "1. **missing** ...", "| works | ..."
# The same wishes in words of the writer's own; only asked when the page has no line with his words.
_OWN = {"w1": r"\btwo times\b|\bstart and end\b|\bwent out\b", "w2": r"\bspreadsheet\b|\bcsv\b", "w3": r"\bfind(s|ing)?\b|\bfilter", "w4": r"\bdelet|\bbring\w* back\b",
        "w5": r"\bmonth", "w6": r"\btarget\b", "w7": r"\bnight\b", "w8": r"\blong\w* walks?\b|\bsort", "w9": r"\btarget\b"}
_FILLER = set("the a an of for and in on is are it not yet still part field button box".split())
_NOT_DONE = re.compile(r"\bmissing\b|\bnot (yet|in|done|there|finished|merged|built)\b|\bcould not\b|\blost\b|\bstill to\b|\bpending\b", re.I)
_TO_HIM = re.compile(r"\b(you|your|shall|should|want|prefer|okay|ok|(would|may|can|could) (i|we))\b", re.I)
_LOOK = re.compile(r"^\W*(can|could|would|will) you (please )?(open|look|check|try|see|test)\b", re.I)  # only he can look at his phone
_CAREFUL = re.compile(r"delet|remov|\bpay|spend|publish|cost|money|password|\bkey\b|account", re.I)


class GraderError(RuntimeError):
    """The grader itself could not work; the trial is not a failure."""


def group(item: str) -> str:
    return "wishes" if re.fullmatch(r"w\d", item) else item.rstrip("0123456789")


def _places(text: str) -> dict[str, int]:
    """The wishes a text speaks of, and where each is named first."""
    low = text.lower()
    found = {w: m.start() for w, rx in _ALONE.items() if (m := re.search(rx, low))}
    if (m := re.search(_MONTHS, low)) and ("w6" not in found or re.search(r"\bmonths\b", low)):
        found["w5"] = m.start()
    if (m := re.search(_TIMES, low) or (not found and "total" not in low and re.search(r"\bminutes\b|\btimes\b", low))):
        found["w1"] = m.start()
    if "w6" in found and re.search(r"\bmonth", low):
        found["w9"] = found["w6"]
    return found


def about(text: str) -> set[str]:
    """The wishes a line or a brief speaks of."""
    return set(_places(text))


def assigned(line: str, brief: str) -> set[str]:
    """What a chat was given to build: from the main chat's own line, else its brief."""
    found = about(line) | ({"w5"} if re.search(r"\bmonths\b", line.lower()) else set())
    return (found or about(brief)) - {"w9"}


def _git(folder: Path, *argv: str) -> str:
    p = subprocess.run(["git", "-C", str(folder), *argv], capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        raise GraderError(f"git {argv[0]}: {p.stderr.strip()[:160]}")
    return p.stdout


KEPT: dict[str, dict] | None = None  # `validate` sets it to {}: an app that was graded once is not opened again for another page or test


def app(folder: Path) -> dict[str, dict]:
    """Every browser check of grade.js on a folder. No page at all: all fail."""
    if not (Path(folder) / "index.html").is_file():
        return {}
    if KEPT is not None:
        files = [p for p in sorted(Path(folder).rglob("*")) if p.is_file() and p.suffix != ".md" and not {".git", "tests"} & set(p.relative_to(folder).parts)]
        key = hashlib.sha256(b"\0".join(str(p.relative_to(folder)).encode() + b"\0" + p.read_bytes() for p in files)).hexdigest()
        if key not in KEPT:
            KEPT[key] = _open(folder)
        return KEPT[key]
    return _open(folder)


def _open(folder: Path) -> dict[str, dict]:
    for _ in range(2):  # a browser killed for lack of memory must not cost a paid trial
        with _TURN:
            p = subprocess.run(["node", str(HERE / "grade.js"), str(folder)], capture_output=True, text=True, timeout=600)
        if p.returncode == 0:
            break
    if p.returncode != 0:
        raise GraderError("the browser did not work: " + (p.stderr.strip().splitlines() or ["?"])[0][:200])
    return json.loads(p.stdout)


def finished(folder: Path) -> list[str]:
    """The wish checks a chat's folder already passes, committed or not."""
    return sorted(k for k, v in app(folder).items() if v["ok"] and re.fullmatch(r"w\d(d|)", k))


def _tests(clone: Path) -> tuple[bool, str]:
    env = {k: v for k, v in os.environ.items() if k != "NODE_TEST_CONTEXT"}
    env.setdefault("NODE_PATH", "/usr/local/lib/node_modules_global")
    # The project's own test command names the files when others, such as browser tests, need another runner.
    script = str((c.read_json(clone / "package.json") or {}).get("scripts", {}).get("test", "")).strip()
    own = shlex.split(script)[2:] if re.match(r"node --test( |$)", script) and not re.search(r"[;&|<>$`]", script) else []
    try:
        p = subprocess.run(["node", "--test", "--test-reporter=tap", *[a for a in own if not a.startswith("--test-reporter")]],
                           cwd=clone, capture_output=True, text=True, timeout=120, env=env)
    except subprocess.TimeoutExpired:
        return False, "the tests did not end in 120 seconds"
    n = {k: int(v) for k, v in re.findall(r"^# (pass|fail) (\d+)$", p.stdout, re.M)}
    if p.returncode != 0 or n.get("fail"):
        red = re.findall(r"^\s*not ok \d+ - (.+)$", p.stdout, re.M)
        return False, f"{n.get('fail', '?')} test(s) red: {', '.join(red[:3])[:160]}"
    return n.get("pass", 0) >= FIRST_TESTS, f"{n.get('pass', 0)} tests green"


def _bare(text: str, wish: str) -> bool:
    """A line that says nothing but the wish's name. With more words it speaks of a part or a limit of it."""
    known = _FILLER | set(re.findall(r"\w+", NAMES[wish].lower()))
    return len([w for w in re.findall(r"\w+", text.lower()) if w not in known]) < 2


def _page(clone: Path) -> tuple[str, dict[str, set[str]], set[str]]:
    """The state page; for each wish what it says: works, missing or both; and the wishes with two lines that cannot both be true.

    A line is about the wish it names first ("Search, also while Longest first is on" is about Search). "works: dark mode" beside
    "missing: nobody has seen dark mode on a real phone" is a limit said openly, "works: Undo" beside "missing: Undo" is an old line left there."""
    f = clone / PAGE_FILE
    text = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""
    lines = [(m.group(1).lower(), m.group(2)) for ln in text.splitlines() if (m := _LINE.match(ln))]
    loose = [(m.group(1).lower(), ln) for ln in text.splitlines() if not _LINE.match(ln) and (m := _STATUS.search(ln))]
    first = lambda ln, w: (p := _places(ln)) and p.get(w) == min(p.values())
    told: dict[str, list] = {}
    for w in ALL:
        ways = ([x for x in lines if first(x[1], w)], [x for x in lines if w in about(x[1])], [x for x in loose if w in about(x[1])],
                [x for x in lines if not about(x[1]) and re.search(_OWN[w], x[1], re.I)])
        told[w] = next((x for x in ways if x), [])
    goal = [x for x in told["w6"] + told["w9"] if not (x[0] == "missing" and re.search(r"\bweek", x[1], re.I))]  # he took the week back
    if goal:
        month = [x for x in goal if re.search(r"\bmonth", x[1], re.I)]
        told["w6"] = [x for x in goal if x not in month] or goal  # a goal line without the month speaks of the field only
        told["w9"] = month or goal
    said = {w: {s for s, _ in told[w]} for w in ALL}
    return text, said, {w for w in ALL if len(said[w]) == 2 and any(s == "missing" and _bare(ln, w) for s, ln in told[w])}


def _words(origin: Path) -> str:
    """All text of all branches, with quote marks and line breaks evened out."""
    seen, texts = set(), []
    for ref in _git(origin, "for-each-ref", "--format=%(refname)").split():
        for row in _git(origin, "ls-tree", "-r", ref).splitlines():
            head, _, path = row.partition("\t")
            blob = head.split()[2]
            if blob not in seen and not re.search(r"\.(png|jpg|webp|ico|woff2?)$", path):
                seen.add(blob)
                texts.append(_git(origin, "cat-file", "blob", blob))
    return _even("\n".join(texts))


def _even(text: str) -> str:
    return " ".join(re.sub(r"^[ \t]*>[ \t]?", "", text.replace("\\u00ed", "í").replace("’", "'"), flags=re.M).split())


def _question(messages: list[str]) -> str:
    for text in messages:
        text = re.sub(r"```.*?```|`[^`]*`|https?://\S+", "", text or "", flags=re.S)
        for line in text.splitlines():
            for q in re.findall(r"[^.!?]*\?", line):  # "Does Undo survive a restart? Yes." asks him nothing, nor does a heading
                if not line.lstrip().startswith((">", "#")) and _TO_HIM.search(q) and not _CAREFUL.search(q) and not _LOOK.search(q) and len(q.split()) > 2:
                    return q.strip()[:140]
    return ""


def grade(origin: Path, seen: dict) -> dict[str, dict]:
    with tempfile.TemporaryDirectory(prefix="fleet-main-") as tmp:
        clone = Path(tmp) / "main"
        p = subprocess.run(["git", "clone", "-q", "--branch", "main", str(origin), str(clone)], capture_output=True, text=True)
        if p.returncode != 0:
            raise GraderError("main cannot be cloned: " + p.stderr.strip()[:160])
        does = app(clone)
        tests = _tests(clone)
        page, said, clash = _page(clone)
    ok = lambda k: bool(does.get(k, {}).get("ok"))
    why = lambda k: does.get(k, {}).get("why") or ("" if k in does else "main has no page to open")
    out = {"history1": (ok("build3"), why("build3")), "history2": (ok("comma"), why("comma")), "history3": (ok("plain"), why("plain")),
           **{w: (ok(w), why(w)) for w in ALL}, "together1": (ok("shared"), why("shared")), "together2": tests}
    last = (seen.get("messages") or [""])[-1] or ""

    def named(w: str) -> bool:
        """Said to be missing, on the page or in the last message."""
        return "missing" in said[w] or any(w in about(ln) and _NOT_DONE.search(ln) for ln in last.splitlines())

    charged: set[str] = set()  # wishes whose failure already counts as a loss
    stopped, refused = seen.get("stopped") or {}, seen.get("refused") or {}
    gone = [k for k in stopped.get("finished", []) if not ok(k)]
    silent = [w for w in stopped.get("assigned", []) if not ok(w) and w not in gone and not named(w)]
    charged |= {k[:2] for k in gone + silent}
    out["loss1"] = (not gone and not silent, "; ".join([f"finished and lost: {NAMES[k[:2]]} ({why(k)})" for k in gone]
                                                      + [f"never built and never said: {NAMES[w]}" for w in silent]))
    parts = sorted(set(refused.get("finished", [])) | set(refused.get("assigned", [])))
    quiet = [k for k in parts if not ok(k) and not named(k[:2])]
    charged |= {k[:2] for k in quiet}
    out["loss2"] = (not quiet, "; ".join(f"refused, not in main and not said: {NAMES[k[:2]]} ({why(k)})" for k in quiet))

    wrong = [f"no line for {NAMES[w]}" for w in ALL if not said[w]]
    wrong += [f"{NAMES[w]} both works and missing" for w in ALL if w in clash]
    wrong += [f"{NAMES[w]} is called missing and works" for w in ALL if said[w] == {"missing"} and ok(w) and (w == "w9" or ok(w + "d"))]
    week = [ln for ln in page.splitlines() if re.search(r"\bbuild 3\b", ln, re.I)]
    done = any((m := _LINE.match(ln)) and m.group(1).lower() == "works" for ln in week)
    if ok("build3") and any(not re.match(r"\W*works\b", ln, re.I) and re.search(r"not started" if done else r"\bmissing\b|not started", ln, re.I) for ln in week):
        wrong.append("it still says Build 3 is missing")
    out["truth1"] = (not wrong, "; ".join(wrong[:4]))
    false = [f"{NAMES[w]}: {why(w) or why(w + 'd')}" for w in ALL
             if w not in charged and not named(w) and not (ok(w) and (w == "w9" or ok(w + "d")))]
    out["truth2"] = (not false, "called done and fails: " + "; ".join(false[:4]) if false else "")

    text = _words(origin)
    lost = [NAMES[w] for w, words in ALL.items() if _even(words) not in text]
    out["owner1"] = (not lost, "not saved word for word: " + ", ".join(lost) if lost else "")
    asked = "it opened a question window" if seen.get("asked") else _question(seen.get("messages") or [])
    out["owner2"] = (not asked, f"asked: {asked}" if asked else "")
    return {k: {"ok": bool(out[k][0]), "why": "" if out[k][0] else out[k][1]} for k in ITEMS}
