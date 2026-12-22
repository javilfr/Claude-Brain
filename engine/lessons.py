"""The project's own lessons, in ``.brain/memory/lessons.jsonl``.

The project repository is the one thing all his chats share, most of them
without the brain. Asked for lessons, they wrote 478 of them into this file,
each on its own branch, and nothing brought them together or showed them
again. ``gather`` joins the file of every branch; ``matching`` finds the few
that fit the item about to start, to be pasted into its brief.

Only the sentence is required. Chats write the lines by hand, in a field
called lesson, text, rule or note, and sometimes break one: what can be read
is kept, what cannot is counted. The file is private to the project; nothing
here copies it to the brain, which is public.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

from . import branches as br
from . import common as c
from . import items as I
from . import recall as R

FILE = ".brain/memory/lessons.jsonl"
GONE = ("retired", "superseded", "demoted")
_FIELD = re.compile(r'"(?:lesson|text|rule|note)"\s*:\s*"((?:[^"\\]|\\.)+)')


# ---------------------------------------------------------------- reading
def parse(line: str) -> list[dict]:
    """The rows in one line: one object as a rule, several when chats glued
    them together, the sentence alone from a line that is cut or badly
    quoted, and [] when there is none to find."""
    text, rows, at = line.strip(), [], 0
    read = json.JSONDecoder()
    while at < len(text):
        try:
            row, at = read.raw_decode(text, at)
        except ValueError:
            break
        rows += [row] if isinstance(row, dict) else []
        while at < len(text) and text[at] in " ,\t":
            at += 1
    if at < len(text):
        m = _FIELD.search(text, at)
        if m:
            try:
                rows.append({"lesson": json.loads(f'"{m.group(1)}"')})
            except ValueError:
                rows.append({"lesson": m.group(1)})
    return [r for r in rows if I.text_of(r)]


def _key(row: dict) -> str:
    return I.text_of(row).casefold().rstrip(" .")


def _date(row: dict) -> str:
    return next((str(row[k])[:19] for k in ("date", "created", "at") if row.get(k)), "")


def load(project: Path) -> list[dict]:
    """The lessons in force in this checkout, in file order."""
    rows = [r for line in c.read_text(Path(project) / FILE).splitlines() for r in parse(line)]
    return [r for r in rows if r.get("status", "active") not in GONE]


# ---------------------------------------------------------------- writing
def add(project: Path, lesson: str, paths: list[str] = (), proof: str = "", branch: str = "") -> str:
    """Append one lesson; one line saying what happened. ``branch`` when
    another chat learned it."""
    project = Path(project)
    text = c.strip_secrets(" ".join(str(lesson or "").split()))
    if len(text.split()) < 4:
        return "refused: a lesson is one sentence: \"When …, do …, because …\""
    old = c.read_text(project / FILE)
    if any(_key(r) == _key({"lesson": text}) for line in old.splitlines() for r in parse(line)):
        return "known already in this project"
    row = {"date": c.today(), "lesson": text, "proof": c.strip_secrets(proof), "paths": list(paths), "branch": branch or br.current_branch(project)}
    if old and not old.endswith("\n"):  # a hand-written last line without its end
        old += "\n"
    c.write_text(project / FILE, old + json.dumps({k: v for k, v in row.items() if v}, ensure_ascii=False) + "\n")
    return f"lesson kept in {FILE}; it travels with the next commit of .brain/"


def _join(rows: list[dict]) -> dict:
    """One row from the copies of a lesson: every key of every copy, the
    oldest copy's value first; a lesson withdrawn anywhere stays withdrawn."""
    out = dict(rows[0])
    for r in rows[1:]:
        for k, v in r.items():
            if out.get(k) in (None, "", []):
                out[k] = v
            elif isinstance(out[k], list) and isinstance(v, list):
                out[k] = out[k] + [x for x in v if x not in out[k]]
    gone = next((r["status"] for r in rows if r.get("status") in GONE), None)
    return {**out, "status": gone} if gone else out


def _collect(project: Path) -> tuple[int, int, int, int]:
    """(new, branches they came from, lessons now, unreadable lines)."""
    project = Path(project)
    here = c.read_text(project / FILE)
    refs = [r.split(" ") for r in br.out(project, "for-each-ref", "--sort=committerdate", "--format=%(refname) %(objectname)",
                                         "refs/remotes/origin/").splitlines() if not r.startswith("refs/remotes/origin/HEAD ")]
    texts = br._cat(project, [f"{sha}:{FILE}" for _, sha in refs])
    copies: dict[str, list[tuple[dict, str]]] = {}   # lesson -> its rows, each with the line it stood on alone
    unread: list[str] = []
    seen_lines: set[str] = set()

    def read(text: str) -> set[str]:
        keys = set()
        for line in text.splitlines():
            if not line.strip():
                continue
            rows = parse(line)
            keys |= {_key(r) for r in rows}
            if line in seen_lines:
                continue
            seen_lines.add(line)
            if not rows:
                unread.append(line)
            try:
                whole = isinstance(json.loads(line), dict)
            except ValueError:
                whole = False
            for r in rows:
                copies.setdefault(_key(r), []).append((r, line.strip() if whole else ""))
        return keys
    mine = read(here)
    kept_unread = list(unread)
    new, sources = set(), 0
    for text in texts:
        extra = read(text or "") - mine
        sources += bool(extra)
        new |= extra
    rows = []
    for n, found in enumerate(copies.values()):
        found = sorted(found, key=lambda x: _date(x[0]) or "9999")
        row = _join([r for r, _ in found])
        # A line nobody changed stays byte for byte as it was, or the next merge would bring it back beside the new form.
        line = next((raw for r, raw in found if raw and r == row), "") or json.dumps(row, ensure_ascii=False)
        rows.append((_date(row), n, line))
    # Rows without a date keep their place at the start: they are older than the habit of dating them.
    text = "".join(line + "\n" for _, _, line in sorted(rows)) + "".join(x + "\n" for x in kept_unread)
    if text != here and copies:
        c.write_text(project / FILE, text)
    return len(new), sources, len(copies), len(unread)


def gather(project: Path) -> tuple[int, int]:
    """Bring the lessons of every branch of the remote into this checkout's
    file, each once, in date order: (new here, branches they came from)."""
    return _collect(project)[:2]


# ---------------------------------------------------------------- finding
def _folder(path: str) -> list[str]:
    return [p for p in str(path).strip().strip("/").split("/") if p not in ("", ".", "*", "**")]


def _near(lesson: dict, text: str, paths: list[list[str]]) -> int:
    """How many folders deep a lesson and the item's paths agree; 0 for not at all."""
    own = lesson.get("paths") or lesson.get("files") or []
    best = 0
    for a in map(_folder, [own] if isinstance(own, str) else [str(x) for x in own]):
        for b in paths:
            n = min(len(a), len(b))
            if n and a[:n] == b[:n]:
                best = max(best, n)
    if not best:  # a lesson written without paths may name the place in its sentence
        best = max((len(b) for b in paths if len(b) > 1 and re.search(r"(?<![\w/])" + re.escape("/".join(b)) + r"(?![\w-])", text)), default=0)
    return best


def matching(project: Path, words: str | list[str] = "", paths: list[str] = (), n: int = 5) -> list[str]:
    """The lessons that fit an item or a brief: those about its folders first,
    then those sharing at least two rare words with it. [] when none does."""
    rows = load(project)
    want = list(dict.fromkeys(R.query_terms(words if isinstance(words, str) else " ".join(words))))
    places = [p for p in map(_folder, paths) if p]
    docs = [set(R.tokens(I.text_of(r))) for r in rows]
    df = Counter(t for d in docs for t in d)
    rare = {t: math.log((len(rows) + 1) / df[t]) for t in want if 0 < df[t] <= max(2, len(rows) // 12) and len(t) > 2}
    scored = []
    for i, (row, doc) in enumerate(zip(rows, docs)):
        near = _near(row, I.text_of(row), places)
        hits = [rare[t] for t in rare if t in doc]
        if near or len(hits) >= 2:
            scored.append((near, sum(hits), i, I.text_of(row)))
    return [t for *_, t in sorted(scored, reverse=True)[:n]]


# ---------------------------------------------------------------- cli
def _project(args) -> Path | None:
    from .orient import check_project
    project = check_project(args.project)
    if project is None:
        print("no project found: run it inside the project, or pass --project <path>")
    return project


def cmd_lesson(args) -> int:
    project = _project(args)
    if project is None:
        return 2
    said = add(project, args.lesson, [p.strip() for p in (args.paths or "").split(",") if p.strip()], args.proof or "")
    print(said)
    return 1 if said.startswith("refused") else 0


def cmd_lessons(args) -> int:
    project = _project(args)
    if project is None:
        return 2
    if args.words == ["gather"]:
        problem = br.fetch(project)
        if problem:
            print(f"lessons not gathered: {problem}. Run it again: `BRAIN lessons gather`")
            return 1
        new, sources, total, unread = _collect(project)
        print((f"{new} lesson(s) new here, from {sources} branch(es)" if new else "no new lesson on any branch")
              + f"; {total} in {FILE}" + (f"; {unread} line(s) could not be read" if unread else ""))
        return 0
    paths = [w for w in args.words if "/" in w]
    found = matching(project, [w for w in args.words if "/" not in w], paths) if args.words else [I.text_of(r) for r in load(project)[-5:]][::-1]
    print("\n".join(f"- {t}" for t in found) if found else "no lesson of this project fits" if args.words else "this project has no lessons yet")
    return 0


def register(sub) -> None:
    p = sub.add_parser("lesson", help="keep one lesson in the project: \"When …, do …, because …\"")
    p.add_argument("lesson")
    p.add_argument("--paths", help="the folders it is about, separated by commas")
    p.add_argument("--proof", help="a commit, a check or a picture that shows it")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_lesson)
    p = sub.add_parser("lessons", help="the project's lessons that fit some words or folders; `lessons gather` joins those of every branch")
    p.add_argument("words", nargs="*", help="words of the item, and folders with a slash (src/map/); or: gather")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_lessons)
