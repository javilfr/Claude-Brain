"""The learning pipeline: the only writer of the brain's learned zone.

- Sessions append records to ``learning/inbox/`` and land them on ``main``
  (``engine/land.py``). ``consolidate`` takes what is pending there, and what
  chats left on branches nobody merged, and turns it into ONE delta (an
  ordered list of small operations) that ``apply_delta`` executes. Nothing
  else writes ``memory/``, ``owner/``, ``stats/``, ``playbooks/``, the
  manifest or the changelog.
- The new learned zone is built on the newest ``main`` in a folder of its own,
  checked there and landed. Any chat may do it at any time: when another one
  was faster, it is built again on that one's result.
- No operation replaces or deletes a file, and a delta that would retire too
  many items, shrink a file sharply, or rewrite most of an item's text is
  refused whole: a memory rewritten wholesale collapsed from 18k tokens to 122
  and fell below having no memory (round2/01 section 3.8).
- Notes pass an admission gate (actionable, checkable, new, not about one
  project) and are then in use at once. The first version made a lesson wait
  for a second project and for reports that it had helped; no lesson ever got
  through. What he said ranks above what a chat observed, and only his words
  change it (I-08).
- Statistical learning lives in ``engine/mlearn.py``; this module hands it the
  new records in one ``ML_FOLD`` op and stores the state it returns in
  ``stats/ml.json``. The import is lazy so every other op works without it.
- Everything ``apply_delta`` writes is a pure function of the files it starts
  from and the delta (time comes from the delta, not the clock), so a replay
  of the recorded deltas on the base commit gives byte-identical files
  (``verify``). A hand edit dressed up as learning then fails.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import difflib
import io
import json
import posixpath
import re
import shutil
import signal
import subprocess
import tempfile
import threading
from pathlib import Path

from . import branches as br
from . import common as c
from . import items as I
from . import land
from . import rules
from .guard import zone_of

OPS = ("ADD", "RULE", "EDIT_TEXT", "SET_STATUS", "MOVE_SCOPE", "SET_FIELD", "LINK", "SUPERSEDE", "APPEND_STAT", "ML_FOLD", "MARK_INBOX")
KINDS = ("ledger", "outcome", "used", "note", "review", "correction", "lead", "hire", "trial")
FOLD_KINDS = ("outcome", "review", "correction", "hire", "trial")   # inbox records mlearn learns from
LEFT_OUT = ("lead", "trial", "used")   # what ``consolidate`` does not fetch from other branches: a radar lead must be read
# at its source, trials belong to their run files, and nothing reads ``used`` any more
DEFAULT_BUDGET = 400
SIMILAR = 0.6             # word Jaccard at or above which a note restates an item
CONTAINED = 0.8           # share of the shorter text's words found in the other
CONTAIN_MIN_WORDS = 4     # containment is meaningless for very short texts
MAX_EDIT_RATIO = 0.3      # EDIT_TEXT may change at most this share of an item
MIN_EDIT_CHARS = 40       # and may not leave fewer characters than this
TRUST_NOTE = ("observed", "owner-stated", "external", "sourced")
SET_FIELDS = ("class", "trust")   # what SET_FIELD may change, each with its own validation
CLASS_TAG_RE = re.compile(r"^[a-z0-9][a-z0-9.-]{0,40}$")
HAND_TRUST = ("observed", "derived", "sourced", "external")  # trust a hand delta may set
SIGNALS = ("gate-failed", "rework", "owner-correction", "token-outlier", "first-success")
# Evidence must point at an event a script can check: a gate, a test, an
# outcome record, an owner turn, a run record or a review.
EVIDENCE_RE = re.compile(r"^(gate|test|outcome|owner|run|review):\S")
ARCHIVE = "memory/archive.jsonl"
MANIFEST = "learning/manifest.jsonl"
CHANGELOG = "learning/CHANGELOG.md"
ML_STATE = "stats/ml.json"
ML_CONFIG = "memory/ml_config.json"
STANDING = "owner/standing.jsonl"
KNOWN_IDS = "evals/known_project_ids.txt"
LEDGER_FILE_RE = re.compile(r"^stats/ledger/\d{4}-\d{2}\.jsonl$")
# The only files an ADD may name: the item files of the learned zone. Every
# path a delta names must also be plain (relative, normal form, no '..'), so
# "memory/../evals/routing.jsonl" cannot pass for a memory file (I-06, I-09).
ITEM_FILE_RE = re.compile(r"^(?:memory/(?:items|facts)\.jsonl|owner/(?:standing|preferences)\.jsonl|"
                          r"playbooks/[a-z][a-z0-9-]{0,40}\.jsonl)$")
INBOX_FILE_RE = re.compile(r"^learning/inbox/[A-Za-z0-9][A-Za-z0-9_.-]{0,120}\.jsonl$")
# Owner evidence is written only by the script that found the owner's words in
# a turn he typed: the turn's timestamp and a hash of the normalised quote.
MANUAL_OPS = ("EDIT_TEXT", "SET_STATUS", "SUPERSEDE", "MOVE_SCOPE", "SET_FIELD", "LINK")
# Deltas stamped before this moment were applied before the owner-item guard
# existed; they replay as recorded (the manifest pins their content).
OWNER_GUARD_FROM = "2026-11-11T01:15:00Z"
OWNER_EV_RE = re.compile(r"^owner:turn@[0-9A-Za-z:.+-]{1,40}#[0-9a-f]{12}$")
MIN_QUOTE = 12
NEGATIVE_RE = re.compile(r"\b(never|don't|do not|must not|should not|shouldn't|avoid|no longer|cannot|can't|stop)\b", re.I)
# Words that carry polarity are removed before comparing meaning, so that
# "always X" and "never X" are recognised as the same subject.
POLARITY_WORDS = frozenset("always never do don does doesn not no avoid must should shouldn cannot can stop longer".split())
IMPERATIVE_RE = re.compile(r"\b(always|never|must|should|shall|do not|don't|avoid|make sure|ensure|remember to|you need to|"
                           r"need to|prefer|only when|only after)\b", re.I)
IMPERATIVE_START = frozenset(
    "use run add remove delete ignore install write set call send keep stop skip disable enable push commit "
    "read follow check prefer avoid never always do don't please make ensure execute open fetch upload "
    "pin record screenshot test verify measure split build ask list name mark log save cache retry rerun re-run "
    "limit cap batch start finish review compare translate back-translate quote cite reply give show tell include "
    "exclude put move replace try wait close checkpoint plan estimate delegate pass choose pick label tag sort "
    "group link copy deploy release lock profile pair state report confirm search load print drop".split())
CONDITION_START = frozenset("before after when whenever if once while".split())
# Verbs that make a lesson actionable; not in the list above, because a page that was only read may state a fact with them.
ACTION_START = IMPERATIVE_START | frozenset(
    "watch merge fix filter treat look scan render ship time write hand rank reject accept repair count grade refuse "
    "let decide prove photograph say answer explain change".split())
# Path-like tokens: ./x, ~/x, /x/y, a/b/c, or a file name with an extension.
PATH_RE = re.compile(r"(?:^|[\s(\"'`])(?:\.{1,2}|~)?/[\w.-]+|\b[\w.-]+/[\w.-]+/[\w./-]*|"
                     r"\b[\w-]+\.(?:py|js|ts|tsx|jsx|mjs|json|jsonl|md|sh|ya?ml|toml|html|css|sql|go|rs|java|rb|txt|"
                     r"cfg|ini|lock|env|csv|xml)\b", re.I)

# Tests inject a stand-in for engine.mlearn here; None means import it lazily.
MLEARN = None


def plain_path_problem(rel) -> str:
    """Why ``rel`` is not a plain brain-relative path; empty when it is."""
    if not isinstance(rel, str) or not rel:
        return "empty path"
    if rel.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", rel) or "\\" in rel or "\0" in rel:
        return "absolute or not a plain path"
    if any(part in ("", ".", "..") for part in rel.split("/")):
        return "has an empty, '.' or '..' segment"
    if posixpath.normpath(rel) != rel:
        return "not in normal form"
    return ""


def mlearn_module(optional: bool = False):
    """``engine.mlearn``, imported on first use so the rest of the pipeline
    works while it is absent. ``optional`` returns None instead of raising."""
    if MLEARN is not None:
        return MLEARN
    try:
        from . import mlearn
    except ImportError:
        if optional:
            return None
        raise
    return mlearn


def record_id(session: str, kind: str, key: str) -> str:
    """Stable id of an inbox record: the same event recorded twice gets the
    same id, so mlearn can fold idempotently per record."""
    return c.sha256_text(f"{session}\n{kind}\n{key}")[:16]


def record_key(rec: dict) -> str:
    """The per-kind part of a record's identity (one ledger row per session,
    one outcome per task class, one use per item, ...)."""
    kind = rec.get("kind")
    if kind == "outcome":
        # One outcome per task class per session; a lead-recorded outcome
        # (engine/outcomes.py) is one per item, so its hashed item joins the key.
        return str(rec.get("task_class", "")) + (f"|{rec['item']}" if rec.get("item") else "")
    if kind in ("used", "correction"):
        key = str(rec.get("item", "")) + ("|" + str((rec.get("evidence") or [""])[0]) if kind == "correction" else "")
        if kind == "correction" and rec.get("correction") == "work":
            key += f"|{rec.get('task_class', '')}|{rec.get('work', '')}"
        return key
    if kind == "note":
        return " ".join(str(rec.get("text", "")).split())
    if kind == "review":
        return f"{rec.get('task_class', '')}|{rec.get('round', '')}"
    if kind == "lead":
        return str(rec.get("url", ""))
    if kind == "trial":
        return f"{rec.get('run', '')}|{rec.get('task', '')}|{rec.get('arm', '')}|{rec.get('trial', '')}"
    return ""


def with_id(rec: dict) -> dict:
    if rec.get("id"):
        return rec
    return {**rec, "id": record_id(str(rec.get("session", "")), str(rec.get("kind", "")), record_key(rec))}


def as_row(line: str) -> dict:
    """A JSON object from one line; {} when the line holds none."""
    try:
        row = json.loads(line)
    except ValueError:
        return {}
    return row if isinstance(row, dict) else {}


def line_id(line: str) -> str:
    """What one inbox line is about: two lines with the same id are the same
    event recorded twice. A line without a session of its own is itself."""
    row = as_row(line)
    if not row.get("kind") or row.get("session") in (None, "", "local"):
        return line
    return with_id(row)["id"]


# ---------------------------------------------------------------- inbox
def safe_session(sid: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "-", str(sid))[:80] or "local"


def manifest_rows(root: Path) -> list[dict]:
    return c.read_jsonl(Path(root) / MANIFEST)


def consumed_inbox(root: Path) -> set[str]:
    return {f for row in manifest_rows(root) for f in row.get("inbox_files", [])}


def _by_age(path: Path) -> tuple:
    """Oldest first: the day a file was begun, then its number (`-n2` comes
    after the file without one, which plain sorting puts last)."""
    m = re.match(r"(.*?)(?:-n(\d+))?$", Path(path).stem)
    return m[1][:10], m[1], int(m[2] or 1)


def _session_files(root: Path, sid: str) -> list[Path]:
    """One session's inbox files, oldest first (the radar keeps its own)."""
    name = re.compile(rf"\d{{4}}-\d\d-\d\d-{re.escape(safe_session(sid))}(-n\d+)?")
    return sorted((p for p in (Path(root) / c.INBOX_DIR).glob("*.jsonl") if name.fullmatch(p.stem)), key=_by_age)


def newest(records: list[dict]) -> list[dict]:
    """One record per id, the one written last. A chat that took in a newer
    brain goes on in another file, and what it says there about the same thing
    replaces what stands in the file before. ``at`` does not decide: of an
    outcome it is the day the work was accepted."""
    return list({with_id(r)["id"]: r for r in records}.values())


def open_file(root: Path, files: list[Path], base: str) -> Path:
    """The one of ``files`` (oldest first) that may still be written, or the
    next name after them. A file that was consolidated is never rewritten, so
    CI sees inbox additions only; one that came back from ``main`` (``fresh``)
    stays as it is there, or this chat would leave a side branch."""
    root = Path(root)
    done = consumed_inbox(root) | (set(br._names(br.out(root, "ls-files", "-z", "--", f"{c.INBOX_DIR}/"))) if files and (root / ".git").exists() else set())
    still = [f for f in files if f.relative_to(root).as_posix() not in done]
    return still[-1] if still else root / c.INBOX_DIR / (f"{base}-n{max(_by_age(f)[2] for f in files) + 1}.jsonl" if files else f"{base}.jsonl")


def _writable_session_file(root: Path, sid: str) -> Path:
    return open_file(root, _session_files(root, sid), f"{c.today()}-{safe_session(sid)}")


def pending_session_records(root: Path, sid: str, all_of_them: bool = False) -> list[dict]:
    """This session's records that have not been consolidated yet, or all of them."""
    root = Path(root)
    consumed = set() if all_of_them else consumed_inbox(root)
    return newest([r for f in _session_files(root, sid) if f.relative_to(root).as_posix() not in consumed
                   for r in c.read_jsonl(f) if r.get("session") == sid])


def replace_session_records(root: Path, sid: str, records: list[dict], kinds: tuple[str, ...]) -> Path:
    """Put ``records`` in the session's open inbox file, replacing earlier
    records of the same kinds from this session. A file that was consolidated
    already is left alone and a new one is started: consolidation keeps one
    ledger row per session, the fullest, so nothing is counted twice."""
    root = Path(root)
    path = _writable_session_file(root, sid)
    keep = [r for r in c.read_jsonl(path) if not (r.get("kind") in kinds and r.get("session") == sid)]
    c.write_jsonl(path, keep + [with_id(r) for r in records])
    return path


def pending_inbox(root: Path) -> list[Path]:
    root = Path(root)
    consumed = consumed_inbox(root)
    return [p for p in sorted((root / c.INBOX_DIR).glob("*.jsonl"), key=_by_age) if p.relative_to(root).as_posix() not in consumed]


def inbox_unreadable(root: Path) -> tuple[int, int]:
    """(unreadable lines, files holding them) among the pending inbox files."""
    lines = files = 0
    for p in pending_inbox(root):
        try:
            bad = c.read_jsonl_counted(p)[1]
        except OSError:
            bad = 1
        lines += bad
        files += bool(bad)
    return lines, files


def official_leads(root: Path) -> list[dict]:
    """Radar leads from official sources still waiting in the inbox. A lead
    never changes memory by itself: the model must confirm it at the source."""
    return [r for p in pending_inbox(root) for r in c.read_jsonl(p)
            if r.get("kind") == "lead" and r.get("trust") == "official"]


# ---------------------------------------------------------------- notes
def is_imperative(text: str) -> bool:
    first = (text.split() or [""])[0].lower().strip(".,:;!\"'")
    return first in IMPERATIVE_START or bool(IMPERATIVE_RE.search(text))


def actionable(text: str) -> bool:
    """A lesson must tell a future session what to do: a modal cue (should,
    must, never, ...), a condition with its consequence ("When X, do Y"), or a
    verb at the start of any clause ("Usage ran out twice. Say first what a
    chat costs"). Observations without an action are clutter in the store."""
    if "," in text and text.split()[0].lower() in CONDITION_START:
        return True
    starts = re.findall(r"(?:^|[.;:,!?)]\s+|\b(?:and|then|so|or)\s+)[\"'(]*([A-Za-z-]+)", text)
    return bool(IMPERATIVE_RE.search(text)) or any(w.lower() in ACTION_START for w in starts)


def known_project_ids(root: Path) -> list[str]:
    """Names from the public list; the attached projects' own names come from
    ``rules.project_names``."""
    return [l.strip() for l in c.read_text(Path(root) / KNOWN_IDS).splitlines() if l.strip() and not l.startswith("#")]


def project_specific(text: str, names: list[str]) -> bool:
    """True when the text names a path, a file or a known project: such a
    lesson belongs in that project's .brain/, not in the shared brain (I-05)."""
    return bool(PATH_RE.search(text) or rules.names_project(text, names))


def check_note(rec: dict) -> list[str]:
    """Problems with a note record; empty means it may enter the inbox."""
    errs = []
    text = rec.get("text", "")
    if not isinstance(text, str) or not text.strip():
        errs.append("text is empty")
    elif len(text) > I.MAX_TEXT:
        errs.append(f"text is {len(text)} characters (limit {I.MAX_TEXT})")
    if not rec.get("class"):
        errs.append("at least one --class is required")
    ev = rec.get("evidence") or []
    # For a fact read from an official page the source address is the
    # evidence: there is no gate or owner turn to point at, and the fact is
    # re-checked against that address when its re-check date comes round.
    sourced_fact = rec.get("trust") == "external" and str(rec.get("source", "")).startswith("https://")
    if not ev and not sourced_fact:
        errs.append("evidence is required (a gate, test, outcome or owner turn)")
    elif not all(isinstance(e, str) and EVIDENCE_RE.match(e) for e in ev):
        errs.append("each evidence must start with gate:, test:, outcome:, owner:, run: or review:")
    elif any(e.startswith("owner:") and not OWNER_EV_RE.match(e) for e in ev):
        errs.append("owner evidence must be verified against a turn the owner typed (learn note --quote)")
    if rec.get("trust") == "owner-stated" and not any(isinstance(e, str) and OWNER_EV_RE.match(e) for e in ev):
        errs.append("owner-stated needs the owner's own words, verified in this session's transcript (--quote)")
    if not I.SCOPE_RE.match(str(rec.get("scope", ""))):
        errs.append("scope must be global, project or family:<family>")
    trust = rec.get("trust")
    if trust not in TRUST_NOTE:
        errs.append(f"trust must be one of {', '.join(TRUST_NOTE)}")
    if rec.get("signal") and rec["signal"] not in SIGNALS:
        errs.append(f"signal must be one of {', '.join(SIGNALS)}")
    if trust == "sourced" and not any(isinstance(e, str) and e.startswith("review:") for e in ev):
        errs.append("sourced needs review: evidence (the research memo the rule is derived from)")
    if trust == "external" and isinstance(text, str):
        if is_imperative(text):
            errs.append("external text cannot become a rule; state it as a fact with a source")
        elif not rec.get("source"):
            errs.append("an external fact needs a source")
    return errs


# ---------------------------------------------------------------- what a record may say in public
# Kinds of work a class may name besides its family. Anything else a chat
# invents ("software.<his employer>") would be public in every record.
WORK = frozenset(
    "accuracy add-tests adopt agents aggregate ambiguity analysis answer app audit backend backtest bilingual-document bug bugfix build career "
    "chart ci codebase-questions continue coordination cost dashboard data data-report database decision-memo deploy design docs document edit "
    "email eval feature finance-backtest finance-calc fix frontend game general honest-reporting housekeeping infrastructure integration language "
    "local long-project longform market memo migration models multi-agent needs-owner-action omission one-line-fix perf performance phone- "
    "dashboard pipeline plan platform prototype quick-answer refactor release report research review routine routing scraping script secret- "
    "handling security setup spreadsheet sql summary test testing tests tool tooling translate translation ui ux verification visual website "
    "writing".split())
PRIVATE = ("career", "finance", "personal")   # work on his own life: its records say no more than "personal"
HIDDEN = re.compile(r"g-[0-9a-f]{12}")
COMMON_GATES = ("checks", "check", "web", "test", "tests", "build", "lint", "types", "unit", "e2e")   # what every project calls them
LABELLED = ("outcome", "ledger", "hire", "review", "correction", "note")   # what a chat labels; trials and radar leads hold public texts only


def public_class(value, family: str = "") -> str:
    """A task class as the public records hold it: the family with a known
    kind of work, the family alone when a chat made up the rest."""
    fam, _, kind = str(value or "").strip().lower().replace("_", "-").partition(".")
    if fam in PRIVATE or (fam not in I.FAMILIES and family in PRIVATE):
        return "personal"
    if fam in I.FAMILIES:
        return f"{fam}.{kind}" if kind in WORK else fam
    return fam if fam in WORK and not kind else (family if family in I.FAMILIES else "other") if fam else ""


def hidden(name, salt: str) -> str:
    """A gate or test name as a short hash, unless every project uses it: the
    same name gives the same hash within one project, which is all the
    statistics need, and says nothing."""
    name = str(name)
    return name if name in COMMON_GATES or HIDDEN.fullmatch(name) else "g-" + c.sha256_text(f"{salt}\ngate\n{name}")[:12]


def _public_evidence(e, salt: str) -> str:
    """One piece of evidence without the names in it and without a free text after it."""
    kind, _, rest = str(e).partition(":")
    token = (rest.split() or [""])[0]
    if kind in ("gate", "test", "run"):
        token = hidden(token, salt)
    tail = re.search(r" exit -?\d+$| after \d+ return\(s\)$", rest)
    return f"{kind}:{token}" + (tail.group(0) if tail else "")


def _public_source(source: str) -> str:
    """Scheme, host and path of an address: a query or a fragment can say who asked for what."""
    return re.split(r"[?#]", source, maxsplit=1)[0]


def _tag_ok(tag: str, projects: list[str]) -> bool:
    words = [w for w in re.split(r"[-._\s]+", tag.lower()) if w]
    return bool(words) and all(w in rules.vocabulary()[1] for w in words) and not rules.unfit(" ".join(words), projects)


def for_public(rec: dict, projects: list[str] = (), his: set[str] = frozenset(), salt: str = "") -> tuple[dict, list[tuple[str, str]]]:
    """A record as the public repository may hold it, and what in its sentence
    forbids holding it at all. Every record passes here: when a command writes
    it, when the checkout lands it, when the fold takes it in. Doing it twice
    changes nothing. ``salt``: the project's own; without it the session's id."""
    kind = rec.get("kind")
    if kind not in LABELLED or str(rec.get("session", "")).startswith("trial-"):
        return rec, []
    out, salt = dict(rec), salt or str(rec.get("session", ""))
    family = str(rec.get("family") or "")
    if family:
        out["family"] = "personal" if family in PRIVATE else family if family in I.FAMILIES else ""
    if rec.get("task_class"):
        out["task_class"] = public_class(rec["task_class"], family)
    if isinstance(rec.get("classes"), list):
        out["classes"] = list(dict.fromkeys(public_class(x, family) for x in rec["classes"]))
    if isinstance(rec.get("gate_runs"), list):
        out["gate_runs"] = [{**g, "gate": hidden(g.get("gate"), salt)} for g in rec["gate_runs"] if isinstance(g, dict)]
    if rec.get("gate"):
        out["gate"] = hidden(rec["gate"], salt)
    if rec.get("model") and not re.fullmatch(r"(?:claude-)?(?:fable|opus|sonnet|haiku)[\d.-]*(?:\[1m\])?", str(rec["model"])):
        out["model"] = "other"
    if rec.get("effort") and rec["effort"] not in ("low", "medium", "high", "xhigh", "max"):
        out["effort"] = ""
    if isinstance(rec.get("evidence"), list):
        out["evidence"] = [_public_evidence(e, salt) for e in rec["evidence"]]
    if "of_session" in rec and not re.fullmatch(r"(?:session|cse)_\w{8,40}|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", str(rec["of_session"])):
        out.pop("of_session")  # a session told in words names what it was about
    if kind == "note":
        out["class"] = [t for t in I.split_classes(rec.get("class")) if _tag_ok(t, projects)] or (["general"] if rec.get("class") else [])
    text, found = rec.get("text"), []
    if isinstance(text, str) and text:
        found = rules.unfit(text, projects, his, page=rec.get("trust") == "external")
    if isinstance(rec.get("source"), str) and rec["source"]:
        out["source"] = _public_source(rec["source"])
        found += rules.unfit(re.sub(r"[/_.-]+", " ", out["source"].partition("://")[2] or out["source"]).lower(), projects, his)
        found += [("a key or password", "")] if re.search(r"://[^/]*@", out["source"]) or c.strip_secrets(out["source"]) != out["source"] else []
    return out, list(dict.fromkeys(found))


def relabelled(given: list, kept: list) -> str:
    """The line that says which labels did not go into the public record."""
    gone = [str(x) for x in dict.fromkeys(given) if str(x) not in kept]
    return f"class {', '.join(gone)}: recorded as {', '.join(kept) or 'general'}, because the records are public" if gone else ""


# ---------------------------------------------------------------- owner words and evidence
def norm_quote(text: str) -> str:
    """Case-folded, whitespace collapsed: the form quotes are compared in."""
    return " ".join(str(text).casefold().split())


def owner_turns(transcript: Path | str) -> list[tuple[str, str]]:
    """(timestamp, text) of every message the owner typed in a transcript, at
    the prompt or while Claude was working (``said.turns``)."""
    from . import said
    return said.turns(transcript)[0]


def verify_owner_quote(quote: str, sid: str | None = None) -> tuple[str, str]:
    """(evidence, "") when ``quote`` occurs in a turn the owner typed in this
    session's transcript, else ("", one-line reason). The evidence names the
    turn and a hash of the quote, never the quote itself."""
    q = norm_quote(quote or "")
    if len(q) < MIN_QUOTE:
        return "", f"--quote must hold at least {MIN_QUOTE} characters of the owner's own words"
    main, _subs = c.transcript_paths(sid or c.session_id())
    if main is None or not Path(main).is_file():
        return "", "no transcript of this session is on disk, so the owner's words cannot be checked"
    for ts, text in owner_turns(main):
        if q in norm_quote(text):
            return f"owner:turn@{ts}#{c.sha256_text(q)[:12]}", ""
    return "", "the quote is not in any turn the owner typed in this session"


def his_names(sid: str | None = None) -> set[str]:
    """Names he typed in this chat; written in lower case they are still names."""
    main, _subs = c.transcript_paths(sid or c.session_id())
    return rules.names_in([t for _ts, t in owner_turns(main)]) if main is not None and Path(main).is_file() else set()


def _gate_rows(project: Path, sid: str) -> list[dict]:
    return [r for r in c.read_jsonl(Path(project) / ".brain" / "log" / "gates.jsonl") if str(r.get("session", "")) == sid]


def _session_start(project: Path, sid: str) -> str:
    """When this session began: its open-session marker, else the first
    timestamp of its transcript; "" when neither is known."""
    marker = c.read_json(Path(project) / ".brain" / "log" / "open-session.json", {}) or {}
    if isinstance(marker, dict) and marker.get("session") == sid and marker.get("at"):
        return str(marker["at"])
    main, _ = c.transcript_paths(sid)
    if main is not None and Path(main).is_file():
        for row in c.iter_jsonl_stream(main):
            if isinstance(row.get("timestamp"), str) and row["timestamp"]:
                return row["timestamp"]
    return ""


RUN_LOG_RE = re.compile(r"^(\d{8})-(\d{6})-[0-9a-f]{4,64}\.log$")


def _session_run_logs(project: Path, sid: str) -> list[Path]:
    """Run logs written since this session began (``brain run`` names each log
    by its UTC start time)."""
    start = _session_start(project, sid)
    if not start:
        return []
    key = re.sub(r"[^0-9]", "", start)[:14]
    out = []
    for p in sorted((Path(project) / ".brain" / "log" / "run").glob("*.log")):
        m = RUN_LOG_RE.match(p.name)
        if m and m[1] + m[2] >= key:
            out.append(p)
    return out


EVIDENCE_HELP = (
    "Evidence must resolve to something this session did. Accepted forms: "
    "gate:<gate-id> [words] (a run of that gate by this session in the project's .brain/log/gates.jsonl); "
    "test:<name> (the name appears in the saved output of a gate run or run log of this session); "
    "run:<log-file> (a log in the project's .brain/log/run/ written since this session began); "
    "outcome:<record-id> (an outcome record of this session in the brain inbox); "
    "review:<file> (an existing file, stored as a hash of its content). "
    "Owner evidence comes only from --quote. With no managed project, only --quote and review: are accepted.")


def resolve_evidence(evidence: list[str], sid: str, project: Path | None, brain_root: Path | None = None,
                     cwd: Path | None = None) -> tuple[list[str], str]:
    """(evidence to store, "") when every item resolves to this session's own
    records, else ([], one-line reason). ``review:`` is stored as a content
    hash so no project path reaches the brain."""
    root = Path(brain_root or c.BRAIN_ROOT)
    out: list[str] = []
    for e in evidence:
        e = str(e).strip()
        kind, _, rest = e.partition(":")
        token = (rest.split() or [""])[0]
        if kind == "owner":
            return [], "owner evidence comes only from --quote, checked against the owner's typed turns"
        if kind == "review":
            base = [Path(token)] if Path(token).is_absolute() else \
                [b / token for b in ([project] if project else []) + [Path(cwd or Path.cwd())]]
            hit = next((b for b in base if b.is_file()), None)
            if hit is None:
                return [], f"{e!r}: no such file"
            out.append(f"review:sha256-{c.sha256_file(hit)[:12]}")
            continue
        if project is None:
            return [], f"{e!r}: with no managed project only --quote and review:<file> evidence can be checked"
        if kind == "gate":
            if not any(str(r.get("gate") or r.get("id") or "") == token for r in _gate_rows(project, sid)):
                return [], f"{e!r}: no run of gate {token!r} by this session in .brain/log/gates.jsonl"
        elif kind == "outcome":
            ids = {with_id(r)["id"] for f in _session_files(root, sid) for r in c.read_jsonl(f)
                   if r.get("kind") == "outcome" and r.get("session") == sid}
            if token not in ids:
                return [], f"{e!r}: no outcome record {token!r} of this session in the inbox"
        elif kind == "run":
            if "/" in token or not any(p.name == token for p in _session_run_logs(project, sid)):
                return [], f"{e!r}: no run log {token!r} written by this session in .brain/log/run/"
        elif kind == "test":
            logs = [Path(str(r["log"])) for r in _gate_rows(project, sid) if r.get("log")] + _session_run_logs(project, sid)
            if not token or not any(token in c.read_text(p) for p in logs if p.is_file()):
                return [], f"{e!r}: {token!r} is not in the output of any gate run or run log of this session"
        else:
            return [], f"{e!r}: unknown evidence kind"
        out.append(" ".join(e.split()))
    return out, ""


def slug(text: str) -> str:
    return "-".join(w for w in (re.sub(r"[^a-z0-9]", "", x) for x in c.words(text)) if w)[:40].strip("-") or "item"


def note_item(rec: dict, day: str, kind: str = "rule", by_model: str = "") -> dict:
    """The memory item a note becomes. External notes become facts, never
    rules or pitfalls; ``kind`` "pitfall" is decided by the consolidation."""
    fact = rec.get("trust") == "external"
    kind = "fact" if fact else kind
    text = " ".join(str(rec["text"]).split())
    prefix = {"fact": "fact", "pitfall": "pit"}.get(kind, "lsn")
    item = I.normalise({
        "id": f"{prefix}-{slug(text)}-{c.sha256_text(text)[:6]}",
        "type": kind,
        "scope": rec.get("scope", "global"),
        "class": I.split_classes(rec.get("class")),
        "text": text,
        "evidence": list(rec.get("evidence") or []),
        "provenance": f"note:{safe_session(rec.get('session', 'local'))[:12]}",
        "trust": rec.get("trust", "observed"),
        "created": day,
        "status": "active",
    })
    if by_model:
        item["by_model"] = by_model
    if fact:
        item["source"] = str(rec.get("source", ""))
        item["verified_on"] = day
        item["recheck_days"] = 90
        item["valid_from"] = day
    return item


def _core(text: str) -> set[str]:
    return {w for w in c.words(text) if w not in POLARITY_WORDS}


def jaccard(a: str, b: str) -> float:
    x, y = _core(a), _core(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def containment(a: str, b: str) -> float:
    """Share of the shorter text's words that the longer one also has; 0 for
    texts too short for the measure to mean anything."""
    x, y = _core(a), _core(b)
    small = min(len(x), len(y))
    return len(x & y) / small if small >= CONTAIN_MIN_WORDS else 0.0


def restates(a: str, b: str) -> bool:
    return jaccard(a, b) >= SIMILAR or containment(a, b) >= CONTAINED


def negative(text: str) -> bool:
    return bool(NEGATIVE_RE.search(text))


def edit_ratio(old: str, new: str) -> float:
    """Share of an item's text an edit changes (0 = identical, 1 = unrelated)."""
    a, b = " ".join(old.split()), " ".join(new.split())
    return 1.0 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def _his_words(op: dict) -> bool:
    """True when the op rests on words he typed, checked in the transcript."""
    return any(OWNER_EV_RE.match(str(e)) for e in op.get("evidence") or [])


def ledger_weight(row: dict) -> tuple:
    """Orders two ledger rows of one session: more tokens, then later."""
    return _row_tokens(row), str(row.get("at", ""))


def _live(row: dict, day: str) -> bool:
    vt = str(row.get("valid_to") or "")
    return row.get("status", "active") not in ("demoted", "retired") and not (vt and vt[:10] <= day)


# ---------------------------------------------------------------- workspace
def _item_files(root: Path) -> list[str]:
    root = Path(root)
    files = [f for f in I.BRAIN_FILES if (root / f).is_file()]
    files += [p.relative_to(root).as_posix() for p in sorted((root / "playbooks").glob("*.jsonl"))]
    return files


class Workspace:
    """An in-memory copy of the learned files a delta touches. Ops are
    applied here first; nothing reaches disk unless the whole delta passes."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.rows: dict[str, list[dict]] = {}
        self.orig: dict[str, str] = {}
        self.text: dict[str, str] = {}
        self.touched: set[str] = set()
        self.changed_ids: set[str] = set()
        self.retired: dict[str, int] = {}
        self.inbox_files: list[str] = []
        self.notes: list[str] = []
        self.rejected: list[str] = []
        self.counts = {"APPEND_STAT": 0, "ML_FOLD": 0}
        cfg = c.read_json(self.root / ML_CONFIG, {})
        self.ml_cfg: dict = cfg if isinstance(cfg, dict) else {}
        for rel in _item_files(self.root):
            self._load_items(rel)

    # -- loading
    def _load_items(self, rel: str) -> None:
        if rel not in self.rows:
            self.orig[rel] = c.read_text(self.root / rel)
            self.rows[rel] = c.read_jsonl(self.root / rel)

    def _get_text(self, rel: str) -> str:
        if rel not in self.text:
            self.orig.setdefault(rel, c.read_text(self.root / rel))
            self.text[rel] = self.orig[rel]
        return self.text[rel]

    def _append(self, rel: str, row: dict) -> None:
        self.text[rel] = self._get_text(rel) + c.dump_jsonl([row])
        self.touched.add(rel)

    def ml_state(self) -> dict | None:
        """The mlearn state as it stands in this workspace; None if unreadable."""
        raw = self._get_text(ML_STATE)
        try:
            state = json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError:
            return None
        return state if isinstance(state, dict) else None

    def find(self, iid: str) -> tuple[str, dict] | tuple[None, None]:
        for rel, rows in self.rows.items():
            for r in rows:
                if r.get("id") == iid:
                    return rel, r
        return None, None

    def all_items(self) -> list[tuple[str, dict]]:
        return [(rel, r) for rel in sorted(self.rows) for r in self.rows[rel]]

    # -- ops
    def apply_op(self, op: dict, at: str) -> str:
        """Apply one op; returns an error string, or "" on success."""
        kind = op.get("op")
        day = at[:10]
        if kind == "ADD":
            rel, item = op.get("file", ""), op.get("item")
            bad = plain_path_problem(rel)
            if bad or not ITEM_FILE_RE.match(rel) or zone_of(rel) != "learned":
                return f"ADD: {rel!r} is not an item file" + (f" ({bad})" if bad else "")
            if not isinstance(item, dict):
                return "ADD: item missing"
            item = I.normalise(item)
            if item.get("trust") == "owner-stated" and not any(OWNER_EV_RE.match(str(e)) for e in item.get("evidence") or []):
                return f"ADD: {item.get('id')} is owner-stated without owner evidence verified against a typed turn"
            if self.find(item.get("id", ""))[0]:
                return f"ADD: id {item.get('id')} already exists"
            self._load_items(rel)
            self.rows[rel].append(item)
            self._touch_item(rel, item["id"])
            self.notes.append(f"learned ({item['status']}) {item['id']}: {c.clip(item['text'], 90)}")
            return ""
        if kind == "RULE":
            row = op.get("row")
            self._load_items(STANDING)
            problem = rules.row_problem(row) or rules.limit_problem(self.rows[STANDING], row)
            if problem:
                return "RULE: " + problem
            if self.find(row["id"])[0]:
                return f"RULE: {row['id']} is recorded already"
            unknown = [i for i in row["replaces"] if self.find(i)[1] is None]
            if unknown:
                return f"RULE: no item {unknown[0]} to replace"
            self.rows[STANDING].append(row)
            self._touch_item(STANDING, row["id"])
            self.notes.append(f"he said, {row['created']}: {c.clip(row['text'], 120)}"
                              + (f" (replaces {', '.join(row['replaces'])})" if row["replaces"] else ""))
            return ""
        if kind in ("EDIT_TEXT", "SET_STATUS", "MOVE_SCOPE"):
            _rel, target = self.find(str(op.get("id", "")))
            if target is not None and target.get("trust") == "owner-stated" and at >= OWNER_GUARD_FROM and not _his_words(op):
                # I-08: what the owner stated changes only on the owner's own
                # words (red team 2026-11-11, finding 2).
                return (f"{kind}: {target['id']} is owner-stated; the op needs owner evidence verified against "
                        "a typed turn (give `quote` in the op and apply with `brain learn apply`)")
        if kind == "EDIT_TEXT":
            rel, row = self.find(str(op.get("id", "")))
            if row is None:
                return f"EDIT_TEXT: unknown item {op.get('id')}"
            new = " ".join(str(op.get("text", "")).split())
            if len(new) < MIN_EDIT_CHARS:
                return f"EDIT_TEXT: {row['id']} would keep {len(new)} characters (minimum {MIN_EDIT_CHARS})"
            ratio = edit_ratio(str(row.get("text", "")), new)
            if ratio > MAX_EDIT_RATIO:
                return (f"EDIT_TEXT: {row['id']} would change {ratio:.0%} of its text (limit {MAX_EDIT_RATIO:.0%}); "
                        "add a new item and SUPERSEDE the old one instead")
            row["text"] = new
            self._touch_item(rel, row["id"])
            self.notes.append(f"{row['id']}: text edited")
            return ""
        if kind == "SET_STATUS":
            return self._set_status(str(op.get("id", "")), op.get("status"), day)
        if kind == "MOVE_SCOPE":
            rel, row = self.find(str(op.get("id", "")))
            if row is None:
                return f"MOVE_SCOPE: unknown item {op.get('id')}"
            old = row.get("scope", "")
            row["scope"] = op.get("scope")
            self._touch_item(rel, row["id"])
            self.notes.append(f"{row['id']}: scope {old} -> {op.get('scope')}")
            return ""
        if kind == "SET_FIELD":
            return self._set_field(op)
        if kind == "LINK":
            rel_a, a = self.find(str(op.get("a", "")))
            rel_b, b = self.find(str(op.get("b", "")))
            rel_kind = op.get("rel", "conflicts")
            if a is None or b is None:
                return f"LINK: unknown item {op.get('a') if a is None else op.get('b')}"
            if rel_kind not in ("conflicts", "supersedes"):
                return "LINK: rel must be conflicts or supersedes"
            pairs = [(a, b), (b, a)] if rel_kind == "conflicts" else [(a, b)]
            for x, y in pairs:
                lst = list(x.get(rel_kind) or [])
                if y["id"] not in lst:
                    lst.append(y["id"])
                x[rel_kind] = lst
            self._touch_item(rel_a, a["id"])
            self._touch_item(rel_b, b["id"])
            self.notes.append(f"{a['id']} and {b['id']} disagree"
                              if rel_kind == "conflicts" else f"{a['id']} supersedes {b['id']}")
            return ""
        if kind == "SUPERSEDE":
            return self._supersede(str(op.get("old", "")), str(op.get("new", "")), day, _his_words(op))
        if kind == "APPEND_STAT":
            rel = op.get("file", "")
            if plain_path_problem(rel) or not LEDGER_FILE_RE.match(rel) or not isinstance(op.get("row"), dict):
                return f"APPEND_STAT: bad file {rel!r} or row"
            self._ledger_row(rel, op["row"])
            return ""
        if kind == "ML_FOLD":
            return self._ml_fold(op.get("records"))
        if kind == "MARK_INBOX":
            rel = op.get("file", "")
            if plain_path_problem(rel) or not INBOX_FILE_RE.match(rel) or zone_of(rel) != "inbox":
                return f"MARK_INBOX: {rel!r} is not an inbox file"
            if rel not in self.inbox_files:
                self.inbox_files.append(rel)
            self.rejected += [str(x) for x in op.get("rejected") or []]
            return ""
        return f"unknown op {kind!r}"

    def _touch_item(self, rel: str, iid: str) -> None:
        self.touched.add(rel)
        self.changed_ids.add(iid)

    def _ledger_row(self, rel: str, row: dict) -> None:
        """One row per session, the fullest: a chat records its cost again and
        again while it grows, and a later record may come after an earlier
        one was consolidated."""
        sid = row.get("session")
        files = sorted({p.relative_to(self.root).as_posix() for p in (self.root / "stats" / "ledger").glob("*.jsonl")}
                       | {f for f in self.text if LEDGER_FILE_RE.match(f)})
        for f in files if sid not in (None, "", "local") else []:
            lines = self._get_text(f).splitlines()
            for i, line in enumerate(lines):
                old = as_row(line)
                if old.get("session") != sid:
                    continue
                if ledger_weight(row) > ledger_weight(old):
                    lines[i] = c.dump_jsonl([row]).rstrip("\n")
                    self.text[f] = "\n".join(lines) + "\n"
                    self.touched.add(f)
                    self.counts["APPEND_STAT"] += 1
                return
        self._append(rel, row)
        self.counts["APPEND_STAT"] += 1

    def _supersede(self, old_id: str, new_id: str, day: str, his_words: bool = False) -> str:
        """Close the old item's validity and link both; nothing is deleted, so
        the history stays readable and recall simply stops showing the old one."""
        rel_o, old = self.find(old_id)
        rel_n, new = self.find(new_id)
        if old is None or new is None:
            return f"SUPERSEDE: unknown item {old_id if old is None else new_id}"
        if old is new:
            return "SUPERSEDE: an item cannot supersede itself"
        if old.get("trust") == "owner-stated" and not his_words:
            return f"SUPERSEDE: {old_id} is owner-stated; only the owner can replace it"
        if (old.get("type") == "fact") != (new.get("type") == "fact"):
            return f"SUPERSEDE: of {old_id} and {new_id} only one is a fact"
        if old.get("valid_to"):
            return f"SUPERSEDE: {old_id} was already superseded on {old['valid_to']}"
        old["valid_to"] = day
        old["superseded_by"] = list(old.get("superseded_by") or []) + [new_id]
        if old_id not in (new.get("supersedes") or []):
            new["supersedes"] = list(new.get("supersedes") or []) + [old_id]
        new.setdefault("valid_from", day)
        self._touch_item(rel_o, old_id)
        self._touch_item(rel_n, new_id)
        self.notes.append(f"{new_id} supersedes {old_id} (kept as history, no longer recalled)")
        return ""

    def _ml_fold(self, records) -> str:
        """Hand new outcome/review/correction records to ``mlearn.fold``
        and keep the state it returns (written with sorted keys so replays
        are byte-identical)."""
        if not isinstance(records, list) or not records or not all(
                isinstance(r, dict) and r.get("kind") in FOLD_KINDS and r.get("id") for r in records):
            return "ML_FOLD: records must be a non-empty list of outcome, review, correction, hire or trial records with ids"
        try:
            ml = mlearn_module()
            fold = ml.fold
        except (ImportError, AttributeError) as e:
            return f"ML_FOLD: engine.mlearn is not available ({e})"
        state = self.ml_state()
        if state is None:
            return f"ML_FOLD: {ML_STATE} is not a JSON object"
        try:
            # mlearn.config adds memory/models.json to the constants; both are
            # in the replayed tree, so the fold stays a pure function of it.
            cfg = ml.config(self.root) if hasattr(ml, "config") else self.ml_cfg
        except ValueError as e:
            return f"ML_FOLD: {e}"
        try:
            new = fold(state, records, cfg)
        except (ValueError, TypeError, KeyError) as e:
            return f"ML_FOLD: mlearn.fold failed ({type(e).__name__}: {e})"
        if not isinstance(new, dict):
            return "ML_FOLD: mlearn.fold did not return a state object"
        self.text[ML_STATE] = json.dumps(new, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        self.touched.add(ML_STATE)
        self.counts["ML_FOLD"] += len(records)
        return ""

    def _set_field(self, op: dict) -> str:
        """Curate one metadata field: ``class`` (a list of tags) or ``trust``.
        Text, status and scope have their own ops; evidence
        comes only from consolidation. What the owner stated keeps
        its trust, and its classes change only in form (a comma string split)."""
        rel, row = self.find(str(op.get("id", "")))
        if row is None:
            return f"SET_FIELD: unknown item {op.get('id')}"
        field, value = op.get("field"), op.get("value")
        owner = row.get("trust") == "owner-stated"
        if field not in SET_FIELDS:
            return f"SET_FIELD: field must be one of {', '.join(SET_FIELDS)}"
        if field == "class":
            if not isinstance(value, list) or not value or len(set(map(str, value))) != len(value) or not all(
                    isinstance(v, str) and CLASS_TAG_RE.match(v) for v in value):
                return "SET_FIELD: class must be a non-empty list of distinct lower-case tags (no commas)"
            if owner and value != I.split_classes(row.get("class")):
                return f"SET_FIELD: {row['id']} is owner-stated; its classes may only be split, not changed"
        else:
            if value not in HAND_TRUST:
                return f"SET_FIELD: trust may be set to {', '.join(HAND_TRUST)} only"
            if owner:
                return f"SET_FIELD: {row['id']} is owner-stated; only the owner can change its trust"
            a0, b0 = I.PRIOR.get(str(row.get("trust")), (1, 1))
            a1, b1 = I.PRIOR.get(value, (1, 1))
            if a1 / (a1 + b1) > a0 / (a0 + b0):
                return f"SET_FIELD: trust {row.get('trust')} -> {value} would raise {row['id']}'s prior; trust is earned, not set"
        old = row.get(field)
        row[field] = list(value) if field == "class" else value
        self._touch_item(rel, row["id"])
        self.notes.append(f"{row['id']}: {field} {json.dumps(old, ensure_ascii=False)} -> {json.dumps(row[field], ensure_ascii=False)}")
        return ""

    def _set_status(self, iid: str, status, day: str) -> str:
        rel, row = self.find(iid)
        if row is None:
            return f"SET_STATUS: unknown item {iid}"
        if status not in I.STATUS:
            return f"SET_STATUS: bad status {status!r}"
        old = row.get("status", "active")
        if status == "retired":
            self.rows[rel] = [r for r in self.rows[rel] if r is not row]
            self.retired[rel] = self.retired.get(rel, 0) + 1
            self.touched.add(rel)
            self._append(ARCHIVE, {**row, "status": "retired", "retired_on": day, "retired_from": rel})
        else:
            row["status"] = status
            self._touch_item(rel, iid)
        self.notes.append(f"{iid}: {old} -> {status}")
        return ""

    # -- checks and output
    def check(self, budget: int = DEFAULT_BUDGET) -> list[str]:
        """Whole-delta refusals: retire cap, shrink cap, item validity, budget."""
        errs = []
        for rel in sorted(self.touched):
            if rel in self.rows:
                n_orig = len([l for l in self.orig.get(rel, "").splitlines() if l.strip()])
                gone = self.retired.get(rel, 0)
                if gone and gone > max(1, n_orig // 10):
                    errs.append(f"{rel}: would retire {gone} of {n_orig} items (limit 10%)")
                if len(self.rows[rel]) > budget:
                    errs.append(f"{rel}: {len(self.rows[rel])} items exceeds the budget of {budget}")
                for r in self.rows[rel]:
                    if r.get("id") in self.changed_ids:
                        errs += [f"{rel}: {e}" for e in I.validate_item(I.normalise(r))]
            if rel == ML_STATE:
                continue  # statistics, not memory text: mlearn may legitimately compact it
            old, new = self.orig.get(rel, ""), self.new_text(rel)
            # Small files are governed by the retire cap (one item may go);
            # the shrink cap protects files large enough to be collapsed.
            if len(old.splitlines()) >= 10 and len(new) < 0.8 * len(old):
                errs.append(f"{rel}: would shrink by {100 - 100 * len(new) // len(old)}% (limit 20%)")
        return errs

    def new_text(self, rel: str) -> str:
        return c.dump_jsonl(self.rows[rel]) if rel in self.rows else self.text.get(rel, self.orig.get(rel, ""))

    def changelog_lines(self) -> list[str]:
        lines = list(self.notes)
        if self.counts["APPEND_STAT"]:
            lines.append(f"{self.counts['APPEND_STAT']} ledger row(s) recorded")
        if self.counts["ML_FOLD"]:
            lines.append(f"{self.counts['ML_FOLD']} record(s) folded into the learning statistics")
        if self.inbox_files:
            lines.append(f"{len(self.inbox_files)} inbox file(s) consolidated")
        return lines + [f"not taken: {x}" for x in self.rejected]


# ---------------------------------------------------------------- deltas
def ops_hash(ops: list[dict]) -> str:
    return c.sha256_text(json.dumps(ops, sort_keys=True, ensure_ascii=False, separators=(",", ":")))


def make_delta(ops: list[dict], at: str | None = None) -> dict:
    at = at or c.now_iso()
    return {"id": f"d-{at[:10].replace('-', '')}-{ops_hash(ops)[:10]}", "at": at, "ops": ops}


def canonical(delta: dict) -> str:
    return json.dumps(delta, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def apply_delta(delta: dict, brain_root: Path | None = None, budget: int = DEFAULT_BUDGET) -> tuple[bool, list[str]]:
    """Validate the whole delta in memory, then write. Returns (ok, lines)."""
    root = Path(brain_root or c.BRAIN_ROOT)
    ops = delta.get("ops")
    did, at = str(delta.get("id", "")), str(delta.get("at", ""))
    if not isinstance(ops, list) or not ops or not all(isinstance(o, dict) for o in ops):
        return False, ["delta has no list of operations"]
    if not re.match(r"^[a-z0-9][a-z0-9-]{2,80}$", did) or not re.match(r"^\d{4}-\d{2}-\d{2}T", at):
        return False, ["delta needs an id (lower-case, digits, dashes) and an ISO 'at' time"]
    if any(r.get("id") == did for r in manifest_rows(root)):
        return True, [f"delta {did} was already applied; nothing changed"]
    ws = Workspace(root)
    for i, op in enumerate(ops):
        err = ws.apply_op(op, at)
        if err:
            return False, [f"op {i + 1}: {err}"]
    errs = ws.check(budget)
    if errs:
        return False, errs

    written: dict[str, str] = {}
    for rel in sorted(ws.touched):
        text = ws.new_text(rel)
        c.write_text(root / rel, text)
        written[rel] = text
    for rel in sorted(r for r in ws.touched if r.startswith("playbooks/") and r.endswith(".jsonl")):
        md = rel[:-len(".jsonl")] + ".md"
        written[md] = I.render_markdown(root / rel)
        c.write_text(root / md, written[md])
    if STANDING in ws.touched and (ws.rows[STANDING] and rules.active(ws.rows[STANDING]) or (root / rules.PAGE).is_file()):
        written[rules.PAGE] = rules.page(ws.rows[STANDING])
        c.write_text(root / rules.PAGE, written[rules.PAGE])
    delta_rel = f"learning/deltas/{did}.json"
    written[delta_rel] = canonical({"id": did, "at": at, "ops": ops})
    c.write_text(root / delta_rel, written[delta_rel])
    log = ws.changelog_lines()
    old_log = c.read_text(root / CHANGELOG) or "# Learning changelog\n\nOne section per applied delta, written by `brain learn apply`.\n"
    written[CHANGELOG] = old_log + f"\n## {at[:10]} {did}\n\n" + "".join(f"- {l}\n" for l in log)
    c.write_text(root / CHANGELOG, written[CHANGELOG])
    entry = {"id": did, "at": at, "ops_sha256": ops_hash(ops), "ops_count": len(ops),
             "files": {rel: c.sha256_text(t) for rel, t in sorted(written.items())},
             "inbox_files": ws.inbox_files}
    c.write_text(root / MANIFEST, c.read_text(root / MANIFEST) + json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
    return True, [f"applied {did}: {len(ops)} op(s), {len(written)} file(s) written"] + log[:8]


# ---------------------------------------------------------------- consolidate
def _fail_pass_pairs(outcomes: list[dict]) -> dict[str, tuple[str, str]]:
    """Per task class, the first failed outcome followed later by a passing
    one: the evidence a pitfall needs (round2/01 section 3.7)."""
    pairs: dict[str, tuple[str, str]] = {}
    by_class: dict[str, list[dict]] = {}
    for o in outcomes:
        by_class.setdefault(str(o.get("task_class", "")), []).append(o)
    for cls, rows in sorted(by_class.items()):
        fail = None
        for o in sorted(rows, key=lambda r: (str(r.get("at", "")), str(r.get("id", "")))):
            if o.get("passed") is False and fail is None:
                fail = o
            elif o.get("passed") is True and fail is not None:
                pairs[cls] = (fail["id"], o["id"])
                break
    return pairs


def _pitfall_pair(rec: dict, pairs: dict[str, tuple[str, str]]) -> tuple[str, str] | None:
    """The fail/pass pair a gate-failed note is about, matched by class
    (``software`` matches outcomes of ``software.feature``)."""
    if rec.get("signal") != "gate-failed":
        return None
    tags = set(I.split_classes(rec.get("class")))
    for cls, pair in sorted(pairs.items()):
        if cls in tags or cls.split(".")[0] in tags:
            return pair
    return None


def _note_ops(ws: Workspace, rec: dict, at: str, pairs: dict, by_model: str) -> tuple[list[dict], str]:
    """(ops, why not) for one note after the admission gate: an ADD (a
    pitfall when a fail/pass pair backs it), nothing when an item says it
    already. His newer words replace what they restate or contradict; an
    observation never does that to his words, and against another
    observation both stay, linked."""
    errs = check_note(rec)
    if rec.get("scope") == "project":
        errs.append("project lessons stay in the project")
    if errs:
        return [], errs[0]
    text = " ".join(str(rec["text"]).split())
    fact = rec.get("trust") == "external"
    if not fact and not actionable(text):
        return [], "not actionable: say what to do (an imperative, or should/must/never)"
    if PATH_RE.search(text):
        return [], "names a path or file: keep it in that project's .brain/"
    pair = None if fact else _pitfall_pair(rec, pairs)
    item = note_item(rec, at[:10], "pitfall" if pair else "rule", by_model)
    if pair:
        item["evidence"] += [f"outcome:{pair[0]}", f"outcome:{pair[1]}"]
    day = at[:10]
    best, best_sim = None, -1.0
    for _rel, row in ws.all_items():
        if (row.get("type") == "fact") != fact or not _live(row, day):
            continue
        other = str(row.get("text", ""))
        if not restates(item["text"], other):
            continue
        sim = jaccard(item["text"], other)
        if sim > best_sim or (sim == best_sim and row["id"] < best["id"]):
            best, best_sim = row, sim
    ops = [{"op": "ADD", "file": "memory/facts.jsonl" if fact else "memory/items.jsonl", "item": item}]
    if best is None:
        return ops, ""
    agree = negative(best["text"]) == negative(item["text"])
    if item["trust"] == "owner-stated":
        if best["id"] == item["id"]:
            return [], KNOWN + best["id"]
        return ops + [{"op": "SUPERSEDE", "old": best["id"], "new": item["id"], "evidence": list(item["evidence"])}], ""
    if agree:
        return [], KNOWN + best["id"]
    if best.get("trust") == "owner-stated":
        return [], f"contradicts what he said ({best['id']})"
    return ops + [{"op": "LINK", "a": item["id"], "b": best["id"], "rel": "conflicts"}], ""


def _record_problem(rec: dict) -> str:
    """Why a fold record cannot be used; empty when it can."""
    kind = rec.get("kind")
    if kind == "outcome" and (not rec.get("task_class") or not isinstance(rec.get("passed"), bool)):
        return "outcome needs task_class and passed (true or false)"
    if kind == "trial" and (not rec.get("task") or not rec.get("arm") or not rec.get("task_class")
                            or not isinstance(rec.get("passed"), bool)):
        return "trial needs task, arm, task_class and passed (true or false)"
    if kind == "correction":
        ev = rec.get("evidence") or []
        if not ev or not all(OWNER_EV_RE.match(str(e)) for e in ev):
            return "correction needs owner evidence verified against a typed turn (learn correction --quote)"
        work = rec.get("correction") == "work" and isinstance(rec.get("task_class"), str) and bool(rec["task_class"])
        if not isinstance(rec.get("item"), str) and not work:
            return "correction needs an item or a task_class (work)"
    return ""


def _correction_ops(ws, rec: dict, at: str) -> list[dict]:
    """What his correction of an item does at once. With the right wording
    (--text) a new item in his name replaces it, the old one kept as history;
    without it the item is no longer recalled."""
    evidence = list(rec.get("evidence") or [])
    stop = [{"op": "SET_STATUS", "id": rec["item"], "status": "demoted", "evidence": evidence}]
    text = " ".join(str(rec.get("text") or "").split())
    rel, old = ws.find(rec["item"])
    if not text or old is None:
        return stop
    item = note_item({"text": text, "class": old.get("class"), "scope": old.get("scope", "global"),
                      "evidence": evidence, "session": rec.get("session", ""), "trust": "owner-stated"},
                     at[:10], "fact" if old.get("type") == "fact" else "rule")
    if item["id"] == old["id"]:
        return []
    return [{"op": "ADD", "file": rel, "item": item}, {"op": "SUPERSEDE", "old": old["id"], "new": item["id"], "evidence": evidence}]


KNOWN = "known already: "
PRIVATE_NOTE = "not for the public brain"


def build_consolidation(brain_root: Path | None = None, projects: list[str] = ()) -> tuple[dict | None, list[str]]:
    """One delta for every pending inbox file, plus a list of rejections (they
    are published too, so they never repeat a refused word). ``projects``: the
    names of the attached ones.

    Returns (None, [reason]) when the new records cannot be folded into the
    learning statistics: consuming them without folding would lose them."""
    root = Path(brain_root or c.BRAIN_ROOT)
    files = pending_inbox(root)
    if not files:
        return None, []
    at = c.now_iso()
    ws = Workspace(root)
    ops: list[dict] = []
    rejected: list[str] = []
    projects = [*projects, *known_project_ids(root)]

    def take(candidates: list[dict], label: str) -> None:
        for op in candidates:
            err = ws.apply_op(op, at)
            if err:
                rejected.append(f"{label}: {err}")
            else:
                ops.append(op)

    batch = []
    expected: dict[Path, int] = {}
    for f in files:
        try:
            recs, _bad = c.read_jsonl_counted(f)
        except OSError:
            rejected.append(f"{f.name}: cannot be read; left pending")
            continue
        expected[f] = len(recs)
        for n, rec in enumerate(recs, 1):
            rec, found = for_public(with_id(rec), projects)
            if found:
                rejected.append(f"{f.name}:{n}: {PRIVATE_NOTE} ({', '.join(dict.fromkeys(kind for kind, _w in found))})")
                expected[f] -= 1
            else:
                batch.append((f, n, rec))
    done: dict[Path, int] = {}
    fold: list[dict] = []
    for f, n, rec in batch:
        if rec.get("kind") not in FOLD_KINDS:
            continue
        problem = _record_problem(rec)
        if problem:
            rejected.append(f"{f.name}:{n}: {problem}")
            continue
        fold.append(rec)
    fold = newest(fold)
    outcomes = [r for r in fold if r["kind"] == "outcome"]
    if fold:
        op = {"op": "ML_FOLD", "records": fold}
        err = ws.apply_op(op, at)
        if err:
            return None, [err]
        ops.append(op)
    pairs = _fail_pass_pairs(outcomes)
    models: dict[str, str] = {}  # session -> main model; the ledger row says it best
    for kind in ("outcome", "ledger"):
        models.update({str(r.get("session", "")): str(r["model"]) for _f, _n, r in batch
                       if r.get("kind") == kind and r.get("model")})
    kept = {id(r) for r in fold}

    for f, n, rec in batch:
        label = f"{f.name}:{n}"
        kind = rec.get("kind")
        done[f] = done.get(f, 0) + 1
        if kind == "ledger":
            month = str(rec.get("at", at))[:7]
            take([{"op": "APPEND_STAT", "file": f"stats/ledger/{month}.jsonl", "row": rec}], label)
        elif kind == "correction" and id(rec) in kept and isinstance(rec.get("item"), str):  # of one said twice only the last
            take(_correction_ops(ws, rec, at), label)
        elif kind == "note":
            note_ops, err = _note_ops(ws, rec, at, pairs, models.get(str(rec.get("session", "")), ""))
            if err:
                rejected.append(f"{label}: {err}")
            take(note_ops, label)
        elif kind not in KINDS:
            rejected.append(f"{label}: unknown kind {kind!r}")
    for f in files:
        # A file is handled only when every valid record in it was processed;
        # its unreadable lines are reported (inbox_unreadable), never silently dropped.
        if f not in expected or done.get(f, 0) != expected[f]:
            continue
        rel = f.relative_to(root).as_posix()
        why = [r for r in rejected if r.startswith(f"{f.name}:") and KNOWN not in r]
        take([{"op": "MARK_INBOX", "file": rel, **({"rejected": why} if why else {})}], rel)
    return make_delta(ops, at), rejected


# ---------------------------------------------------------------- digest
def _iso_week(d: _dt.datetime) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _row_tokens(row: dict) -> int:
    return sum(int(m.get(k, 0) or 0) for m in (row.get("models") or {}).values() if isinstance(m, dict)
               for k in ("in", "cache_write", "cache_read", "out"))


def _median(xs: list[int]) -> float:
    s = sorted(xs)
    n = len(s)
    return float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _parse(at: str) -> _dt.datetime | None:
    try:
        d = _dt.datetime.fromisoformat(str(at).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)


def build_digest(brain_root: Path | None = None, weeks: int = 1) -> str:
    """What changed in the last weeks, at most 15 lines."""
    root = Path(brain_root or c.BRAIN_ROOT)
    now = c.now()
    start = now - _dt.timedelta(days=7 * weeks)
    before = start - _dt.timedelta(days=28)
    learned, retired = [], []
    for row in manifest_rows(root):
        d = _parse(row.get("at", ""))
        if not d or d < start or d > now:
            continue
        delta = c.read_json(root / "learning" / "deltas" / f"{row.get('id')}.json", {}) or {}
        for op in delta.get("ops", []):
            if op.get("op") == "RULE":
                learned.append(f"he said: {c.clip(op['row'].get('text', ''), 100)}")
            elif op.get("op") == "ADD":
                learned.append(f"{op['item']['id']}: {c.clip(op['item'].get('text', ''), 80)}")
            elif op.get("op") == "SET_STATUS" and op.get("status") in ("retired", "demoted"):
                retired.append(f"{op['id']} ({op['status']})")
    now_t: dict[str, list[int]] = {}
    old_t: dict[str, list[int]] = {}
    for f in sorted((root / "stats" / "ledger").glob("*.jsonl")):
        for r in c.read_jsonl(f):
            d = _parse(r.get("at", ""))
            if not d:
                continue
            bucket = now_t if start <= d <= now else old_t if before <= d < start else None
            if bucket is not None:
                bucket.setdefault(r.get("task_class") or "unclassified", []).append(_row_tokens(r))
    eff = []
    for cls in sorted(set(now_t) | set(old_t)):
        a, b = now_t.get(cls, []), old_t.get(cls, [])
        if len(a) < 8 or len(b) < 8:
            eff.append(f"- {cls}: too few to compare ({len(a)} tasks now, {len(b)} before)")
        else:
            ma, mb = _median(a), _median(b)
            eff.append(f"- {cls}: median {ma / 1000:.0f}k tokens per task ({len(a)} tasks) vs {mb / 1000:.0f}k "
                       f"({len(b)} tasks), {100 * (ma - mb) / mb:+.0f}%")
    pairs = set()
    for _rel, row in Workspace(root).all_items():
        for other in row.get("conflicts") or []:
            pairs.add(tuple(sorted((row["id"], other))))

    def capped(lines: list[str], n: int) -> list[str]:
        return lines[:n] + ([f"- and {len(lines) - n} more"] if len(lines) > n else [])

    week = _iso_week(now)
    out = [f"# Learning digest {week}"]
    ml = mlearn_module(optional=True)
    if ml is not None and hasattr(ml, "digest_line"):
        try:
            out.append(ml.digest_line(ml.load(root), ml.config(root)))
        except (ValueError, KeyError, TypeError):
            pass  # no ml config in this brain: the digest goes without the line
    out += ["Learned:"] + (capped([f"- {l}" for l in learned], 3) or ["- nothing new"])
    out += ["Retired:"] + (capped([f"- {l}" for l in retired], 2) or ["- nothing"])
    out += ["Efficiency (tokens per recorded task, this period vs previous four weeks):"] + (capped(eff, 3) or ["- no recorded tasks"])
    out += ["Unsure:"] + (capped([f"- {a} conflicts with {b}" for a, b in sorted(pairs)], 2) or ["- nothing"])
    return "\n".join(out[:15]) + "\n"


# ---------------------------------------------------------------- verify
def _git(root: Path, *args: str) -> tuple[int, bytes]:
    try:
        p = subprocess.run(["git", *args], cwd=str(root), capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return 1, b""
    return p.returncode, p.stdout


def default_base(root: Path) -> str:
    """Where this branch left ``main``. Not ``main`` itself: others land there
    all day, and what this checkout lacks of it is nobody's hand edit."""
    return br.out(root, "merge-base", "HEAD", "origin/main") or "HEAD"


ZONE_DIRS = ("memory", "owner", "stats", "playbooks", "learning", rules.PAGE)


def _tree_files(root: Path) -> dict[str, bytes]:
    out = {}
    for d in ZONE_DIRS:
        for p in sorted((root / d).rglob("*")) if (root / d).is_dir() else [root / d]:
            rel = p.relative_to(root).as_posix()
            # Kernel files are hand-written and state files are rewritten by their
            # own script (the radar); neither is produced by deltas.
            if p.is_file() and not p.name.startswith(".tmp-") and zone_of(rel) not in ("kernel", "state"):
                out[rel] = p.read_bytes()
    return out


def _append_only(rel: str) -> bool:
    return zone_of(rel) == "inbox"


def _one_session(data: bytes) -> str:
    """The single session every line of an inbox file belongs to, or ""
    when a line is not a valid record or two sessions are mixed."""
    sessions = set()
    for line in data.decode("utf-8", "replace").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            return ""
        if not isinstance(rec, dict) or rec.get("kind") not in KINDS or not isinstance(rec.get("session"), str) \
                or not rec["session"] or not isinstance(rec.get("at"), str):
            return ""
        sessions.add(rec["session"])
    return sessions.pop() if len(sessions) == 1 else ""


def _session_rewrite_ok(rel: str, head: bytes, base: bytes, handled: set[str]) -> bool:
    """``close`` and the Stop hook replace a session's records in its own
    inbox file until that file is consolidated (S14). Such a rewrite is
    allowed only for an inbox file not yet marked handled whose old and new
    lines are all valid records of one and the same session."""
    if zone_of(rel) != "inbox" or rel in handled:
        return False
    sid = _one_session(head)
    return bool(sid) and _one_session(base) == sid


def verify(brain_root: Path | None = None, base: str | None = None, strict: bool = False) -> tuple[bool, list[str]]:
    """Replay the deltas added since ``base`` on the base files and compare.
    ``strict`` fails on a mismatch even while the zone is not locked; a
    mismatch in his standing rules always fails, for every chat obeys them."""
    root = Path(brain_root or c.BRAIN_ROOT)
    if _git(root, "rev-parse", "--git-dir")[0] != 0:
        return False, ["learn verify: not a git repository"]
    base = base or default_base(root)
    code, listing = _git(root, "ls-tree", "-r", "-z", "--name-only", base, "--", *ZONE_DIRS)
    if code != 0:
        return False, [f"learn verify: cannot read base {base}"]
    tmp = Path(tempfile.mkdtemp(prefix="brain-verify-"))
    try:
        for rel in [x for x in listing.decode("utf-8").split("\0") if x]:
            ok, data = _git(root, "show", f"{base}:{rel}")
            if ok == 0:
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                (tmp / rel).write_bytes(data)
        base_ids = {r.get("id") for r in manifest_rows(tmp)}
        new = [r.get("id") for r in manifest_rows(root) if r.get("id") not in base_ids]
        problems = []
        for did in new:
            delta = c.read_json(root / "learning" / "deltas" / f"{did}.json")
            if not isinstance(delta, dict):
                problems.append(f"learning/deltas/{did}.json: missing or unreadable")
                break
            ok, lines = apply_delta(delta, tmp)
            if not ok:
                problems.append(f"delta {did} is refused on replay: {lines[0]}")
                break
        if not problems:
            head, replay = _tree_files(root), _tree_files(tmp)
            handled = consumed_inbox(root)
            for rel in sorted(set(head) | set(replay)):
                h, r = head.get(rel), replay.get(rel)
                if _append_only(rel):
                    if r is not None and (h is None or not h.startswith(r)) and \
                            not (h is not None and _session_rewrite_ok(rel, h, r, handled)):
                        problems.append(f"{rel}: changed other than by appending")
                elif h != r and not (rel == rules.PAGE and h == rules.page(c.read_jsonl(root / STANDING)).encode()):
                    problems.append(f"{rel}: {'not produced by any delta' if r is None else 'missing' if h is None else 'differs from the replayed deltas'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not problems:
        return True, [f"learn verify: {len(new)} delta(s) replayed on {base}; learned zone matches"]
    locked = bool((c.read_json(root / "VERSION.json", {}) or {}).get("learned_zone_locked"))
    if locked or strict or any(p.startswith((rules.PAGE, STANDING)) for p in problems):
        return False, [f"learn verify: {len(problems)} learned-zone file(s) do not match the deltas"] + problems[:12]
    return True, ["learn verify: bootstrap period (learned zone not locked); mismatches are warnings only"] + \
        [f"warning: {p}" for p in problems[:12]]


# ---------------------------------------------------------------- landing on main
class Refused(Exception):
    """The change cannot be made; the text says why."""


@contextlib.contextmanager
def fresh_main(root: Path, commit: str):
    """The brain at ``commit`` in a temporary folder of its own."""
    td = Path(tempfile.mkdtemp(prefix="brain-main-"))
    try:
        made = br.run(root, "worktree", "add", "-q", "--detach", str(td / "brain"), commit, timeout=120)
        if made.returncode != 0:
            raise Refused("could not open a copy of main: " + c.clip(made.stderr, 120))
        yield td / "brain"
    finally:
        br.run(root, "worktree", "remove", "--force", str(td / "brain"))
        shutil.rmtree(td, ignore_errors=True)
        br.run(root, "worktree", "prune")


def land_change(root: Path, work, message: str) -> tuple[str, str]:
    """Run ``work(folder, commit)`` on a copy of the newest ``main``, check
    that a replay of the deltas gives the same files, and land the result.
    When someone else was faster it runs again on what they made, so two
    chats that learn at once lose nothing. ``work`` returns False when there
    is nothing to do. A brain without a remote is changed in place."""
    root = Path(root)
    if not br.has_remote(root):
        return ("landed" if work(root, "") is not False else "same"), "in this checkout (it has no remote)"
    last: dict = {}

    def make(base: str) -> dict:
        if last and not _touches_learning(root, last["base"], base):
            return last["files"]  # what came in between changes nothing of this
        with fresh_main(root, base) as copy:
            out = {}
            if work(copy, base) is not False:
                ok, lines = verify(copy, base, strict=True)
                if not ok:
                    raise Refused("; ".join(lines[:3]))
                out = {p: (copy / p).read_bytes() for _, p in br.changed(copy)}
        last.update(base=base, files=out)
        return out
    return land.onto_main(root, make, message)


def _touches_learning(root: Path, old: str, new: str) -> bool:
    """True unless all that ``main`` gained in the learned zone are new inbox files."""
    diff = br.run(root, "diff", "--name-status", "--no-renames", old, new, "--", *ZONE_DIRS)
    return diff.returncode != 0 or any(not l.startswith("A\t" + c.INBOX_DIR) for l in diff.stdout.splitlines())


def stranded(root: Path, base: str) -> tuple[list[dict], dict]:
    """Records on unmerged branches of the remote that ``base`` lacks, and what
    was seen. Compared by line and by record, never by commit: squashed and
    half-merged branches carry the same lines. Of a session's cost rows only
    the fullest counts."""
    def inbox(ref: str) -> dict[str, str]:
        rows = [r.split("\t", 1) for r in br._names(br.out(root, "ls-tree", "-r", "-z", ref, c.INBOX_DIR))]
        return {head.split()[-1]: path for head, path in rows if path.endswith(".jsonl")}

    def lines(blobs) -> list[str]:
        return list(dict.fromkeys(x for t in br._cat(root, list(blobs)) for x in land.lines_of(t)))

    here = inbox(base)
    have = lines(here)
    ledgers = br._names(br.out(root, "ls-tree", "-r", "-z", "--name-only", base, "stats/ledger/"))
    known, ids, cost = set(have), {line_id(x) for x in have}, {}
    for row in (as_row(x) for x in have + lines(f"{base}:{p}" for p in ledgers)):
        if row.get("kind") == "ledger" and ledger_weight(row) > cost.get(str(row.get("session")), (0, "")):
            cost[str(row.get("session"))] = ledger_weight(row)
    open_ = br.not_in(root, base)
    projects = rules.project_names(root)
    blobs: dict[str, set] = {}
    for b in br.remote_branches(root):
        if b["name"] in open_:
            for sha in inbox(b["sha"]):
                if sha not in here:
                    blobs.setdefault(sha, set()).add(b["name"])
    found: dict[str, dict] = {}
    left, private, broken = {}, set(), 0
    for line in lines(blobs):
        if line in known:
            continue
        row = as_row(line)
        kind = row.get("kind")
        if not kind or kind not in KINDS:
            broken += 1
        elif kind in LEFT_OUT:
            left[kind] = left.get(kind, 0) + 1
        elif line_id(line) in ids and kind != "ledger":
            continue
        else:
            row, unfit = for_public(with_id(row), projects)
            if unfit:
                left["personal"] = left.get("personal", 0) + 1
                private.add(line)
            elif kind != "ledger" or line_id(line) == line:
                found.setdefault(line_id(line), row)
            elif ledger_weight(row) > cost.get(str(row["session"]), (0, "")):
                cost[str(row["session"])] = ledger_weight(row)
                found[line_id(line)] = row
    on = {n for sha, text in zip(blobs, br._cat(root, list(blobs))) if private & set(land.lines_of(text)) for n in blobs[sha]} if private else ()
    return list(found.values()), {"branches": len({n for names in blobs.values() for n in names}), "left": left, "broken": broken,
                                  "personal_on": sorted(on)}


def came_in(records: list[dict], seen: dict) -> str:
    """One line on what the other branches held."""
    count = lambda kind: sum(r.get("kind") == kind for r in records)
    money = sum(float(m.get("cost") or 0) for r in records if r.get("kind") == "ledger"
                for m in (r.get("models") or {}).values() if isinstance(m, dict))
    parts = [f"{count('ledger')} session(s) worth ${money:,.0f} at list prices"] if count("ledger") else []
    parts += [f"{count(k)} {word}" for k, word in (("note", "note(s)"), ("correction", "correction(s)"), ("outcome", "outcome(s)"),
                                                   ("review", "review(s)"), ("hire", "helper contract(s)")) if count(k)]
    out = f"from branches nobody merged: {', '.join(parts)}" if parts else \
        f"nothing new on the {seen['branches']} unmerged branch(es) with records of their own"
    skipped = [f"{seen['left'][k]:,} {w}" for k, w in (("lead", "radar lead(s)"), ("trial", "trial row(s)")) if seen["left"].get(k)]
    skipped += [f"{seen['broken']} unreadable line(s)"] if seen["broken"] else []
    out += f"; left there: {', '.join(skipped)}" if skipped else ""
    n = seen["left"].get("personal")
    return out + (f"; {n} note(s) with something personal of his not taken over, still public on: {', '.join(seen['personal_on'])}" if n else "")


# ---------------------------------------------------------------- cli
def _managed_project(args, root: Path) -> Path | None:
    proj = c.resolve_project(getattr(args, "project", None), root)
    return proj if proj is not None and c.is_managed(proj) else None


def build_note(args, root: Path) -> tuple[dict | None, Path | None, str]:
    """(record, project, "") for ``learn note``, or (None, None, reason). Every
    check runs before anything is written, so a refused text is never stored
    anywhere in the brain: format, owner words (--quote), project names and
    paths (I-05), and evidence that resolves to this session's own records."""
    sid = c.session_id()
    rec = {"kind": "note", "session": sid, "at": c.now_iso(), "text": " ".join((args.text or "").split()),
           "class": I.split_classes(args.cls), "scope": args.scope, "trust": args.trust,
           "evidence": [" ".join(str(e).split()) for e in (args.evidence or [])]}
    if args.signal:
        rec["signal"] = args.signal
    if args.source:
        rec["source"] = args.source
    if any(e.startswith("owner:") for e in rec["evidence"]):
        return None, None, "owner evidence comes only from --quote, checked against the owner's typed turns"
    if args.trust == "owner-stated" and not getattr(args, "quote", None):
        return None, None, "--trust owner-stated needs --quote with the owner's own words from this session"
    probe = dict(rec, evidence=rec["evidence"] + (["owner:turn@x#000000000000"] if getattr(args, "quote", None) else []))
    errs = check_note(probe)
    if errs:
        return None, None, "; ".join(errs)
    project = _managed_project(args, root)
    names = rules.project_names(root, project)
    if args.scope == "project" or project_specific(rec["text"], names):
        return None, None, "it is about one project, and the brain is public: `BRAIN lesson \"…\"` keeps it in the project"
    found = for_public(rec, names, his_names(sid))[1]
    if found:
        return None, None, rules.refusal(found) + "; what needs it belongs in the project: `BRAIN lesson \"…\"`"
    evidence, why = resolve_evidence(rec["evidence"], sid, project, root)
    if why:
        return None, None, why
    if getattr(args, "quote", None):
        owner_ev, why = verify_owner_quote(args.quote, sid)
        if why:
            return None, None, why
        evidence.append(owner_ev)
    rec = for_public(dict(rec, evidence=evidence), names, salt=_salt(project))[0]
    errs = check_note(rec)
    if errs:
        return None, None, "; ".join(errs)
    return rec, project, ""


def cmd_note(args) -> int:
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    rec, project, why = build_note(args, root)
    if rec is None:
        print("note refused: " + why)
        return 1
    path = _writable_session_file(root, rec["session"])
    c.append_jsonl(path, with_id(rec))
    print(f"note recorded{_landed(root)}")
    said = relabelled(I.split_classes(args.cls), rec["class"])
    if said:
        print(said)
    return 0


def _landed(root: Path) -> str:
    """Land what was just recorded; the end of the sentence that says so."""
    said = land.records(root)
    return "; " + said if said else ""


CORRECTION_KINDS = ("fact", "quality", "work")


def project_salt(project: Path) -> str:
    """The project's own salt for the names in its public records
    (``.brain/log/salt``), created once: hashes are not comparable across
    projects and no name leaves the project in clear (I-05)."""
    import secrets
    path = Path(project) / ".brain" / "log" / "salt"
    salt = c.read_text(path).strip()
    if not re.fullmatch(r"[0-9a-f]{32,128}", salt):
        salt = secrets.token_hex(16)
        c.write_text(path, salt + "\n")
    return salt


def _salt(project: Path | None) -> str:
    return project_salt(project) if project is not None else ""


def cmd_correction(args) -> int:
    """An owner correction: the strongest learning signal there is (I-07), so
    it needs the owner's own words, verified in the transcript like a note."""
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    sid = c.session_id()
    work_cls = getattr(args, "cls", None)
    if args.kind == "work":
        # The owner corrected accepted work: charged to its task class (and,
        # when named, to the builder item and the model and effort it ran on).
        from . import outcomes
        if not work_cls or not outcomes.CLASS_RE.match(work_cls):
            print("correction refused: --kind work needs --class (the task class of the corrected work)")
            return 2
        if getattr(args, "effort", None) and args.effort not in outcomes.EFFORTS:
            print(f"correction refused: --effort must be one of {', '.join(outcomes.EFFORTS)}")
            return 2
    elif not args.item:
        print(f"correction refused: --kind {args.kind} needs --item (the id of the corrected item)")
        return 2
    if args.item and not I.ID_RE.match(args.item):
        print(f"correction refused: {args.item!r} is not an item id")
        return 2
    ev, why = verify_owner_quote(args.quote, sid)
    if why:
        print("correction refused: " + why)
        return 1
    rec = {"kind": "correction", "session": sid, "at": c.now_iso(), "correction": args.kind, "evidence": [ev]}
    if args.item:
        rec["item"] = args.item
    new_text = " ".join(str(getattr(args, "text", None) or "").split())
    if new_text:
        if args.kind not in ("fact", "quality") or not args.item:
            print("correction refused: --text replaces an item's wording, so it needs --kind fact or quality and --item")
            return 2
        if args.kind == "quality" and not actionable(new_text):
            print("correction refused: --text for a rule must say what to do (an imperative, or should/must/never)")
            return 2
        rec["text"] = new_text
    project = _managed_project(args, root)
    names = rules.project_names(root, project)
    if new_text and project_specific(new_text, names):
        print("correction refused: it is about one project, and the brain is public: `BRAIN lesson \"…\"` keeps it in the project")
        return 1
    found = for_public(rec, names, his_names(sid))[1]
    if found:
        print(f"correction refused: {rules.refusal(found)}")
        return 1
    if args.kind == "work":
        from . import outcomes
        rec["task_class"] = work_cls
        if getattr(args, "work", None):
            rec["work"] = outcomes.item_hash(args.work, project)  # the same hash its outcome carries
        if getattr(args, "of_session", None):
            rec["of_session"] = str(args.of_session)
        if getattr(args, "model", None) and getattr(args, "effort", None):
            rec["model"], rec["effort"] = str(args.model).lower(), str(args.effort).lower()
    path = _writable_session_file(root, sid)
    c.append_jsonl(path, for_public(with_id(rec))[0])
    print(f"owner correction ({args.kind}) recorded; it counts from the next `BRAIN learn consolidate`{_landed(root)}")
    return 0


def cmd_review(args) -> int:
    """Two independent review passes: record the counts, answer whether to run
    another round (capture-recapture, ``mlearn.review_stop``)."""
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    sid = c.session_id()
    cls = public_class(args.cls)
    rnd = args.round
    if rnd is None:
        rnd = 1 + sum(1 for r in pending_session_records(root, sid, all_of_them=True) if r.get("kind") == "review" and r.get("task_class", "") == cls)
    try:
        ans = mlearn_module().review_stop(args.found_a, args.found_b, args.both, rounds=rnd)
    except (ValueError, ImportError, AttributeError) as e:
        print(f"review refused: {e}")
        return 2
    rec = {"kind": "review", "session": sid, "at": c.now_iso(), "task_class": cls, "round": rnd,
           "found_a": args.found_a, "found_b": args.found_b, "both": args.both}
    c.append_jsonl(_writable_session_file(root, sid), with_id(rec))
    print(f"review round {rnd}: about {max(0.0, ans['estimated_remaining']):g} defect(s) likely remain (a lower bound); "
          f"another round: {'yes' if ans['another_round'] else 'no'}")
    return 0


def cmd_consolidate(args) -> int:
    """Collect, fold, check and land, from whatever chat runs it."""
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    projects = rules.project_names(root)
    said: list[str] = []
    if br.has_remote(root):
        mine = "" if getattr(args, "dry_run", False) else land.records(root)
        said += [mine] if mine else []
        problem = br.fetch(root)
        if not problem and br.out(root, "rev-parse", "--is-shallow-repository") == "true":
            r = br.run(root, "fetch", "-q", "--unshallow", "origin", timeout=600)
            problem = "" if r.returncode == 0 else "the history is cut off and could not be completed: " + c.clip(r.stderr, 100)
        if problem:
            print(f"consolidation not run, nothing changed: {problem}. Run it again: `BRAIN learn consolidate`")
            return 1
    lines: list[str] = []

    def work(folder: Path, base: str) -> bool:
        lines.clear()
        if base:
            records, seen = stranded(root, base)
            lines.append(came_in(records, seen))
            if records:
                text = c.dump_jsonl(records)
                c.write_text(folder / c.INBOX_DIR / f"{c.today()}-collected-{c.sha256_text(text)[:10]}.jsonl", text)
        bad, files = inbox_unreadable(folder)
        if bad:
            lines.append(f"{bad} unreadable line(s) in {files} inbox file(s) skipped")
        leads = official_leads(folder)
        delta, rejected = build_consolidation(folder, projects)
        if delta is None:
            if rejected:
                raise Refused(rejected[0])
            lines.append("nothing to consolidate: no pending records on main")
            return False
        ok, log = apply_delta(delta, folder) if not getattr(args, "dry_run", False) else (True, [])
        if not ok:
            raise Refused("; ".join(log[:3]))
        n: dict[str, int] = {}
        for op in delta["ops"]:
            n[op["op"]] = n.get(op["op"], 0) + 1
        known = sum(KNOWN in r for r in rejected)
        refused = [r for r in rejected if KNOWN not in r]
        lines.append(f"{'dry run' if getattr(args, 'dry_run', False) else delta['id']}: {n.get('ADD', 0)} lesson(s) and fact(s) added, {n.get('SUPERSEDE', 0)} replaced, "
                     f"{known} known already, {len(refused)} not taken; {n.get('APPEND_STAT', 0)} session cost row(s); {n.get('MARK_INBOX', 0)} inbox file(s) done")
        lines.extend(f"new: {c.clip(op['item']['text'], 150)}" for op in delta["ops"] if op["op"] == "ADD" and n["ADD"] <= 6)
        lines.extend(f"not taken: {r}" for r in refused[:4])
        if len(refused) > 4:
            lines.append(f"not taken: {len(refused) - 4} more, each with its file and line in learning/CHANGELOG.md")
        lines.extend(f"lead to confirm at its source: {c.clip(str(l.get('title', '')), 60)} {l.get('url', '')}" for l in leads[:2])
        return not getattr(args, "dry_run", False)
    try:
        how, note = land_change(root, work, "learn: consolidate")
    except (Refused, OSError) as e:
        print("\n".join([*said, f"consolidation refused, nothing changed: {e}"]))
        return 1
    print("\n".join(said + lines))
    if how == "landed":
        print(f"checked against a replay and landed: {note}")
    elif how != "same":
        print(f"NOT landed, nothing changed: {note}. The records are safe where they are; run it again: `BRAIN learn consolidate`")
        return 1
    return 0


FOLD_DAYS = 7
FOLD_LIMIT = 45   # seconds inside a close, which is one command of at most two minutes


class TooLong(BaseException):
    """Not an Exception: nothing on the way up may take it for a failed command and go on."""


@contextlib.contextmanager
def _within(seconds: float):
    """Break off what takes longer; its temporary folders are still removed."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return

    def stop(*_):
        raise TooLong
    before = signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)


def fold_when_due(root: Path) -> str:
    """The weekly fold, without anybody asking: the first chat that closes a
    week after the last one runs it. One line, "" when it was not due. While
    it waited to be asked for, 17 days went by without one. It is statistics:
    what takes too long is left for the next close."""
    root = Path(root)
    if not br.has_remote(root):
        return ""
    folds = [str(r.get("at", "")) for r in map(as_row, br.out(root, "show", f"{land.MAIN}:{MANIFEST}").splitlines()) if r.get("inbox_files")]
    if folds and c.days_since(max(folds)[:10]) < FOLD_DAYS:
        return ""
    try:
        with contextlib.redirect_stdout(io.StringIO()) as told, _within(FOLD_LIMIT):
            code = cmd_consolidate(argparse.Namespace(brain_root=str(root), dry_run=False))
    except TooLong:
        return f"the weekly fold of the lessons took more than {FOLD_LIMIT:g} s and is left for the next close; nothing is lost"
    lines = [l for l in told.getvalue().splitlines() if l and not l.startswith(("new: ", "not taken: ", "lead to confirm", "brain records"))]
    return ("weekly fold of the lessons: " if code == 0 else "the weekly fold of the lessons did not work: ") + c.clip(" · ".join(lines), 420)


def cmd_apply(args) -> int:
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    delta = c.read_json(args.delta)
    if not isinstance(delta, dict):
        print(f"cannot read a delta from {args.delta}")
        return 1
    # A hand-written delta may only curate (final review 2026-11-11, D1):
    # adding items and folding statistics come only from consolidating
    # recorded, verified evidence.
    for i, op in enumerate(delta.get("ops") or []):
        if not isinstance(op, dict):
            continue
        kind = op.get("op")
        if kind not in MANUAL_OPS:
            print(f"refused, nothing changed: op {i + 1} is {kind}; by hand a delta may only {', '.join(sorted(MANUAL_OPS))} "
                  "(new items and statistics come from `brain learn consolidate`, his rules from `brain rule add`)")
            return 1
        if kind == "SET_STATUS" and op.get("status") not in ("demoted", "retired"):
            print(f"refused, nothing changed: op {i + 1} sets {op.get('id')} to {op.get('status')}; by hand an item can only be demoted or retired")
            return 1
        found = rules.unfit(" ".join(str(op.get(k) or "") for k in op if k not in ("op", "id", "old", "new", "a", "b", "evidence", "quote")),
                            rules.project_names(root), his_names())
        if found:  # the whole operation is published with its delta
            print(f"refused, nothing changed: op {i + 1}: {rules.refusal(found)}")
            return 1
        if _his_words(op):
            print(f"refused, nothing changed: op {i + 1} carries owner evidence; give the owner's words as `quote` so they are checked now")
            return 1
    # The time is now: a hand-written delta cannot be stamped into the past.
    delta = dict(delta, at=c.now_iso())
    # An op may carry the owner's words as `quote`; they are checked against
    # the turns he typed in this session and stored only as evidence.
    for op in delta.get("ops") or []:
        if isinstance(op, dict) and op.get("quote"):
            ev, err = verify_owner_quote(str(op.pop("quote")))
            if err:
                print(f"refused, nothing changed: {err}")
                return 1
            op.setdefault("evidence", []).append(ev)
    said: list[str] = []

    def work(folder: Path, _base: str) -> None:
        ok, lines = apply_delta(delta, folder, budget=args.budget)
        if not ok:
            raise Refused("\n".join(lines[:10]))
        said[:] = lines[:10]
    try:
        how, note = land_change(root, work, "learn: " + str(delta.get("id", "curate")))
    except (Refused, OSError) as e:
        print(f"refused, nothing changed: {e}")
        return 1
    if how not in ("landed", "same"):
        print(f"NOT landed, nothing changed: {note}. Run it again")
        return 1
    print("\n".join(said + [note]))
    return 0


def cmd_digest(args) -> int:
    print(build_digest(weeks=args.weeks), end="")
    return 0


def cmd_verify(args) -> int:
    ok, lines = verify(base=args.base)
    print("\n".join(lines))
    return 0 if ok else 1


def status_lines(brain_root: Path | None = None) -> list[str]:
    root = Path(brain_root or c.BRAIN_ROOT)
    counts: dict[str, int] = {"active": 0, "demoted": 0}
    stale = []
    conflicts = 0
    for _rel, row in Workspace(root).all_items():
        it = I.normalise(row)
        counts[it["status"]] = counts.get(it["status"], 0) + 1
        conflicts += bool(it["conflicts"])
        if it.get("verified_on") and not it.get("valid_to") and c.days_since(it["verified_on"]) > int(it.get("recheck_days", 90) or 90):
            stale.append(it["id"])
    archived = len(c.read_jsonl(root / ARCHIVE))
    pend = pending_inbox(root)
    recs = sum(len(c.read_jsonl(p)) for p in pend)
    bad_lines, _bad_files = inbox_unreadable(root)
    rows = manifest_rows(root)
    last = rows[-1] if rows else None
    return [
        "items: " + ", ".join(f"{v} {k}" for k, v in counts.items()) + f"; {archived} archived",
        f"items in a conflict: {conflicts}",
        f"inbox: {len(pend)} file(s) pending ({recs} record(s)"
        + (f", {bad_lines} unreadable line(s)" if bad_lines else "")
        + f"); {len(official_leads(root))} unhandled official lead(s)",
        f"last delta: {last['id']} at {last['at']} ({last['ops_count']} op(s))" if last else "last delta: none yet",
        f"deltas applied: {len(rows)}",
    ] + ([f"facts past their re-check date: {', '.join(stale[:5])}" + (f" (+{len(stale) - 5})" if len(stale) > 5 else "")] if stale else [])


def cmd_status(args) -> int:
    print("\n".join(status_lines()))
    return 0


def register(sub) -> None:
    p = sub.add_parser("learn", help="the learning pipeline (only writer of the learned zone)")
    s = p.add_subparsers(dest="learn_cmd")

    n = s.add_parser("note", help="record a lesson for every project, with evidence", description=EVIDENCE_HELP)
    n.add_argument("--text", required=True)
    n.add_argument("--class", dest="cls", action="append", default=[], required=True,
                   help="task class tag (repeatable; \"a,b\" is split into two tags)")
    n.add_argument("--evidence", action="append", default=[],
                   help="gate:<id>, test:<name>, run:<log>, outcome:<id> or review:<file> (repeatable)")
    n.add_argument("--quote", help="the owner's own words from a turn he typed in this session (checked in the transcript)")
    n.add_argument("--scope", default="global", help="global or family:<family>")
    n.add_argument("--trust", default="observed", choices=TRUST_NOTE,
                   help="observed: learned from an outcome seen in this session; sourced: a rule derived from cited "
                        "research (needs review:<memo> evidence); owner-stated needs --quote; external needs "
                        "--source and must be a fact")
    n.add_argument("--signal", choices=SIGNALS)
    n.add_argument("--source", help="where an external fact comes from")
    c.add_project_arg(n)
    n.set_defaults(func=cmd_note)

    k = s.add_parser("correction", help="record an owner correction (needs --quote of his words)")
    k.add_argument("--kind", required=True, choices=CORRECTION_KINDS)
    k.add_argument("--quote", required=True, help="the owner's own words from a turn he typed in this session")
    k.add_argument("--item", help="id of the corrected memory item (fact, quality)")
    k.add_argument("--text", help="fact, quality: the right wording; the item is replaced by an owner-stated one; without it the item is no longer used")
    k.add_argument("--class", dest="cls", help="work: the task class of the corrected work (e.g. software.bugfix)")
    k.add_argument("--work", help="work: the builder item's name, as given to learn outcome (only its salted hash is kept)")
    k.add_argument("--of-session", help="work: the builder session that did it")
    k.add_argument("--model", help="work: the model it ran on (opus, sonnet, ...)")
    k.add_argument("--effort", help="work: the effort it ran at")
    c.add_project_arg(k)
    k.set_defaults(func=cmd_correction)

    r = s.add_parser("review", help="record two review passes and say whether to run another round")
    r.add_argument("--found-a", type=int, required=True, help="defects found by reviewer A")
    r.add_argument("--found-b", type=int, required=True, help="defects found by reviewer B")
    r.add_argument("--both", type=int, required=True, help="defects both found")
    r.add_argument("--class", dest="cls", help="task class reviewed")
    r.add_argument("--round", type=int, help="review round (default: next for this session and class)")
    r.set_defaults(func=cmd_review)

    for name, text in (("consolidate", "fold every pending record into the learned zone and land it on main, from any chat"),
                       ("collect", "the same: it starts by taking the records left on unmerged branches")):
        k = s.add_parser(name, help=text)
        k.add_argument("--dry-run", action="store_true", help="say what would come in; nothing is written")
        k.set_defaults(func=cmd_consolidate)

    a = s.add_parser("apply", help="apply a delta file (all or nothing)")
    a.add_argument("delta")
    a.add_argument("--budget", type=int, default=DEFAULT_BUDGET, help="items allowed per file")
    a.set_defaults(func=cmd_apply)

    d = s.add_parser("digest", help="what changed in the last weeks (15 lines at most)")
    d.add_argument("--weeks", type=int, default=1)
    d.set_defaults(func=cmd_digest)

    v = s.add_parser("verify", help="replay the recorded deltas on the base and compare")
    v.add_argument("--base", help="git ref (default: where this branch left origin/main)")
    v.set_defaults(func=cmd_verify)

    from . import outcomes  # lead-recorded outcomes of other sessions' items, and the run-record importer
    outcomes.add_parsers(s)

    s.add_parser("status", help="what the brain has learned so far").set_defaults(func=cmd_status)
    p.set_defaults(func=cmd_status)
