"""Shared helpers for every engine module. Standard library only.

Conventions every module follows:
- expose ``register(sub)`` that adds argparse sub-commands and sets ``func``;
- ``func(args) -> int`` (process exit code); print short output only;
- find the brain from this file's location, never from environment variables;
- all writes go through ``write_text``/``write_json``/``append_jsonl`` (atomic).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable, Iterator

BRAIN_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_VERSION = 1

# Learned zone: changed only by the learning pipeline (engine/learn.py).
LEARNED_ZONE = ("memory/", "owner/", "stats/", "playbooks/", "learning/")
# Inside the learned zone, sessions may only append here.
INBOX_DIR = "learning/inbox/"

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-/+]{20,}"),
]
# Shapes that are keys whatever stands around them. One list for every writer:
# the snapshots, the saved requests, the ledger of requirements and the lessons.
SECRET_SHAPES = [
    re.compile(r"\b(?:sk|pk|rk)-(?=[A-Za-z0-9_\-]*\d)[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\b(?:wk|sk|pk|rk|whsec|re)_(?:(?:live|test|prod)_[A-Za-z0-9]{8,}|[A-Za-z0-9]{16,})\b"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat|glpat|vcp|vck|vca|vci|sbp|npm|dop_v1|hf|xai|gsk|pplx)[_\-][A-Za-z0-9_\-]{10,}"),
    re.compile(r"\bxox[abeprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"),
    re.compile(r"\b[a-z][a-z0-9+.\-]*://[^\s/:@]+:[^\s/@]{3,}@"),  # user:password@host
]
# Long random strings: a key without a known shape. Not used on files, where
# hashes and lock files are full of them.
_RANDOM = [
    re.compile(r"\b[0-9a-fA-F]{32,}\b"),
    re.compile(r"(?<![A-Za-z0-9+/=_\-])(?=[A-Za-z0-9+/_\-]*\d)(?=[A-Za-z0-9+/_\-]*[A-Za-z])[A-Za-z0-9+/_\-]{40,}={0,2}"),
]
_SAID = re.compile(
    r"(?i)(?<!\[)\b((?:pass(?:word|code|phrase|wd)?|contrase\u00f1a|clave|secret|token|api[ _-]?key|pin(?: code)?|auth code)\b"
    r"[^\n.:=]{0,24}?(?:\bis\b|\bes\b|:|=|->|\u2192)\s*)"
    r"(?:[\"'`\u201c]([^\"'`\u201d\n]{4,80})[\"'`\u201d]|([^\s\"'`\u201c\u201d,;]{4,}))")
_NOT_A_SECRET = frozenset(
    "about after again already also always blank both checked correct displayed done empty entered fine for from gone good hashed "
    "hidden incorrect invalid just kept left like missing must needed never none not now null only optional over read removed "
    "required right saved sent set shown still stored that the there this too true false typed under unset used valid visible what "
    "when where which with without working wrong yours necesaria necesario correcta incorrecta para que una".split())


def secret_shapes(text: str) -> bool:
    """True when text holds something with the shape of a key or token."""
    return any(p.search(text or "") for p in SECRET_SHAPES)


def strip_secrets(text: str) -> str:
    """Replace keys, tokens and passwords said in a sentence with
    ``[secret removed]``. Every file the brain writes his words to uses this."""
    for pat in (*SECRET_SHAPES, *_RANDOM):
        text = pat.sub("[secret removed]", text)

    def said(m: re.Match) -> str:
        if m.group(2):  # in quotes: the whole of it
            return m.group(0) if m.group(2).startswith("[secret") else m.group(1) + "[secret removed]"
        value = m.group(3).rstrip(".!?)")
        plain = value.lower() in _NOT_A_SECRET or value.startswith(("[secret", "process.env", "os.environ", "$"))
        # "the secret to good design is patience": only a password may be a plain word
        word = value.isalpha() and not re.match(r"(?i)pass|contrase|clave", m.group(1))
        return m.group(0) if plain or word else m.group(1) + "[secret removed]" + m.group(3)[len(value):]
    return _SAID.sub(said, text)


EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


# ---------------------------------------------------------------- time
def now() -> _dt.datetime:
    """Current UTC time; ``BRAIN_NOW`` (ISO) overrides it for tests."""
    fixed = os.environ.get("BRAIN_NOW")
    if fixed:
        d = _dt.datetime.fromisoformat(fixed.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)
    return _dt.datetime.now(_dt.timezone.utc)


def now_iso() -> str:
    return now().strftime("%Y-%m-%dT%H:%M:%SZ")


def today() -> str:
    return now().strftime("%Y-%m-%d")


def days_since(date_str: str) -> int:
    """Days from an ISO date/datetime to now; a large number if unparsable."""
    try:
        d = _dt.datetime.fromisoformat(str(date_str).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return 10 ** 6
    if d.tzinfo is None:
        d = d.replace(tzinfo=_dt.timezone.utc)
    return max(0, (now() - d).days)


# ---------------------------------------------------------------- files
def read_text(path: Path | str, default: str = "") -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except (FileNotFoundError, IsADirectoryError, UnicodeDecodeError):
        return default


def write_text(path: Path | str, text: str) -> None:
    """Atomic write: temp file in the same directory, then rename."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, p)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def read_json(path: Path | str, default: Any = None) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
        return default


def write_json(path: Path | str, data: Any) -> None:
    write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def read_jsonl_counted(path: Path | str) -> tuple[list[dict], int]:
    """(objects, unreadable line count) of a JSONL file. Each line is decoded
    on its own with ``errors="replace"``, so one bad byte costs one line, not
    the whole file. A line is unreadable when it is not valid UTF-8 or not a
    JSON object; blank lines are not counted. A missing file is ([], 0)."""
    try:
        raw = Path(path).read_bytes()
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
        return [], 0
    out: list[dict] = []
    bad = 0
    for bline in raw.splitlines():
        if not bline.strip():
            continue
        try:
            line = bline.decode("utf-8")
        except UnicodeDecodeError:
            bad += 1
            line = bline.decode("utf-8", "replace")
            # A line with a replaced byte may still be a record (inside a
            # string); it is kept, but the line is counted as damaged.
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                out.append(obj)
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if isinstance(obj, dict):
            out.append(obj)
        else:
            bad += 1
    return out, bad


def read_jsonl(path: Path | str) -> list[dict]:
    """Read a JSONL file; blank and malformed lines are skipped (decoding is
    per line, so an undecodable byte loses only its own line)."""
    return read_jsonl_counted(path)[0]


def dump_jsonl(rows: Iterable[dict]) -> str:
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)


def write_jsonl(path: Path | str, rows: Iterable[dict]) -> None:
    write_text(path, dump_jsonl(rows))


def append_jsonl(path: Path | str, row: dict) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def iter_jsonl_stream(path: Path | str) -> Iterator[dict]:
    """Stream large JSONL (session transcripts) without loading it whole."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(obj, dict):
                    yield obj
    except FileNotFoundError:
        return


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 16), b""):
                h.update(chunk)
    except FileNotFoundError:
        return ""
    return h.hexdigest()


# ---------------------------------------------------------------- text
def est_tokens(text: str) -> int:
    """Cheap token estimate (about 4 characters per token)."""
    return int(math.ceil(len(text) / 4)) if text else 0


def clip(text: str, limit: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: max(0, limit - 1)].rstrip() + "…"


_WORD = re.compile(r"[a-záéíóúüñ0-9][a-záéíóúüñ0-9_+#.-]*", re.IGNORECASE)
STOPWORDS = frozenset(
    "a an and are as at be by for from has have i in is it its me my of on or our so "
    "that the their them then there these this to was we were will with you your "
    "el la los las un una y o de del en que por para con es al lo se su".split()
)


def words(text: str) -> list[str]:
    """Lower-case content words (English and Spanish stop-words removed)."""
    return [w.strip(".-").lower() for w in _WORD.findall(text or "") if w.lower() not in STOPWORDS and len(w.strip(".-")) > 1]


def find_secrets(text: str) -> list[str]:
    """Names of secret patterns found in text (never the secret itself)."""
    hits = []
    for i, pat in enumerate(SECRET_PATTERNS):
        if pat.search(text or ""):
            hits.append(f"secret-pattern-{i}")
    return hits


# ---------------------------------------------------------------- projects
def is_managed(path: Path) -> bool:
    try:
        return (path / ".brain" / "project.json").is_file()
    except OSError:  # an unreadable folder beside the brain (seen in CI: /tmp/snap-private-tmp) is not a project
        return False


def is_empty_repo(path: Path) -> bool:
    """A repository with nothing but git data, a README, a licence or .gitignore."""
    allowed = {".git", "readme.md", "readme", "license", "license.md", ".gitignore", ".gitattributes"}
    try:
        names = [n.name.lower() for n in path.iterdir()]
    except OSError:
        return False
    if ".brain" in names:  # only the saved request (hook or boot) and logs: still a new project
        try:
            inside = {n.name for n in (path / ".brain").iterdir()}
        except OSError:
            return False
        if not inside <= {"REQUESTS.md", "log"}:
            return False
        names = [n for n in names if n != ".brain"]
    return all(n in allowed for n in names)


def sibling_dirs(brain_root: Path | None = None) -> list[Path]:
    root = Path(brain_root or BRAIN_ROOT)
    out = []
    try:
        entries = sorted(root.parent.iterdir())
    except OSError:
        return out
    for p in entries:
        try:
            if p.is_dir() and p.resolve() != root.resolve() and not p.name.startswith("."):
                out.append(p)
        except OSError:  # one unreadable entry must not hide the others
            continue
    return out


NO_PROJECT = ("none", "-")


def resolve_project(explicit: str | None = None, brain_root: Path | None = None) -> Path | None:
    """The project to act on: --project, then BRAIN_PROJECT, then the current
    directory (or a parent) if managed, then the single managed sibling."""
    for cand in (explicit, os.environ.get("BRAIN_PROJECT")):
        if cand in NO_PROJECT:
            return None  # said outright: act on no project (tests, brain-only work)
        if cand:
            return Path(cand).expanduser().resolve()
    cur = Path.cwd().resolve()
    root = Path(brain_root or BRAIN_ROOT).resolve()
    for p in (cur, *cur.parents):
        if p == root:
            break
        if is_managed(p):
            return p
    managed = [p for p in sibling_dirs(root) if is_managed(p)]
    if len(managed) == 1:
        return managed[0].resolve()
    return None


def load_manifest(project: Path) -> dict:
    m = read_json(Path(project) / ".brain" / "project.json", {})
    return m if isinstance(m, dict) else {}


def manifest_problem(project: Path) -> str:
    """One line when the manifest exists but cannot be used, else "". A broken
    manifest must be said out loud: silently treating it as empty would make
    gates and release rules disappear."""
    path = Path(project) / ".brain" / "project.json"
    if not path.is_file():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return f".brain/project.json is not valid JSON ({clip(str(e), 60)}); fix it or restore it from git before anything else"
    if not isinstance(data, dict) or not isinstance(data.get("contract"), int):
        return ".brain/project.json has no integer 'contract'; fix it or restore it from git before anything else"
    return ""


# ---------------------------------------------------------------- sessions
def session_id() -> str:
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("BRAIN_SESSION_ID") or "local"


def transcript_paths(sid: str | None = None, home: Path | None = None) -> tuple[Path | None, list[Path]]:
    """(main transcript, helper transcripts) for a session, if on disk.

    Claude Code stores them under ~/.claude/projects/<cwd-slug>/<session>.jsonl
    and <session>/subagents/agent-*.jsonl; agents of a workflow are deeper, in
    subagents/workflows/<run>/, beside a journal that holds no usage.
    ``BRAIN_TRANSCRIPT`` overrides the main path (used by tests and by hooks
    that receive ``transcript_path``).
    """
    sid = sid or session_id()
    override = os.environ.get("BRAIN_TRANSCRIPT")
    main: Path | None = Path(override) if override else None
    if main is None:
        base = Path(home or Path.home()) / ".claude" / "projects"
        hits = sorted(base.glob(f"*/{sid}.jsonl")) if base.is_dir() else []
        main = hits[0] if hits else None
    subs: list[Path] = []
    if main is not None:
        subdir = main.parent / main.stem / "subagents"
        if subdir.is_dir():
            subs = sorted(subdir.rglob("agent-*.jsonl"))
    return main, subs


# ---------------------------------------------------------------- models
def role(name: str, brain_root: Path | None = None) -> dict:
    """{"model": full id, "effort": level} of a role in memory/models.json, the
    one table that decides what a chat or a helper runs on. An unknown role is
    an error: a silent default would start work on a model nobody chose."""
    path = Path(brain_root or BRAIN_ROOT) / "memory" / "models.json"
    cfg = read_json(path, {}) or {}
    roles = cfg.get("roles") or {}
    r = roles.get(name)
    if not isinstance(r, dict) or not r.get("model") or not r.get("effort"):
        raise ValueError(f"unknown role '{name}' ({path.name} has: {', '.join(roles) or 'no roles'})")
    return {"model": (cfg.get("default") or {}).get(r["model"], r["model"]), "effort": r["effort"]}


# ---------------------------------------------------------------- cli
def add_project_arg(p) -> None:
    p.add_argument("--project", help="project path (default: detected)")


def need_project(args) -> Path | None:
    proj = resolve_project(getattr(args, "project", None))
    if proj is None or not is_managed(proj):
        print("no managed project found (attach one, or run: brain init <path>)")
        return None
    problem = manifest_problem(proj)
    if problem:
        print(problem)
        return None
    return proj
