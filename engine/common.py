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
import select
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable, Iterator

BRAIN_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_VERSION = 1

# Learned zone: changed only by the learning pipeline (engine/learn.py).
LEARNED_ZONE = ("memory/", "owner/", "stats/", "playbooks/", "learning/")
# Inside the learned zone, sessions may only append here.
INBOX_DIR = "learning/inbox/"

# ---- what no file may hold: the same lines in engine/common.py and in .brain/hooks/chat.py, which runs without the brain (a test compares them)
GONE = "[secret removed]"
_REAL = r"(?![\w/\-]*(?i:your|example|xxxx|placeholder|change-?me))"  # "sk-ant-your-key-here" is no key
_DIGIT, _CODE = r"(?=[A-Za-z]*\d)[A-Za-z0-9]", r"(?=[a-z]*[A-Z\d])[A-Za-z0-9]"  # letters and digits, with at least one digit (or capital)
# Keys that show by their shape, whatever stands around them. A name is not a key: `npm_package_version`,
# `sk-circle10`, `npm-run-all2`. A key made to be public (pk_live_, sb_publishable_) is none either.
KEYS = [re.compile(p) for p in (
    r"(?:\b|(?<=\\[nrt]))(?:" + "|".join((  # at the start of a word, also after a line break written as \n
        rf"[sr]k-(?:ant|proj|or|svcacct|admin|lf)-{_REAL}[\w\-]{{16,}}",
        rf"sk-{_REAL}(?:{_DIGIT}{{16,}}|[A-Za-z]{{24,}})",
        r"(?:gh[opusr]|vc[aikpr]|npm|hf|gsk|ntn|r8|napi|lin_(?:api|oauth)|sbp(?:_v0)?|do[op]_v1|shp(?:at|ca|pa|ss)|cf(?:ut|at|ast|k)|[wsr]k|re)_"
        rf"{_REAL}(?:{_DIGIT}{{20,}}|[A-Za-z]{{30,}})[\w\-]*",
        rf"[wsr]k_(?:live|test|prod)_{_REAL}{_DIGIT}{{8,}}", rf"re_[A-Za-z0-9]{{6,12}}_{_REAL}{_CODE}{{18,}}",
        rf"npg_(?!(?i:x+)\b){_CODE}{{12,}}", r"pk_\d{5,}_[A-Z0-9]{20,}",
        r"(?:github_pat_|sb_secret_|figd_|dckr_[op]at_|gls?[ac]_|sntry[su]_|whsec_|gl(?:pat|dt|rt|ft|soat|oas|agent|ptt|cbt|imt)-|GOCSPX-|hvs\.|AQ\.)"
        rf"{_REAL}(?=[\w\-]*[A-Z\d])[\w\-]{{20,}}[\w+/\-]*=*",
        r"pypi-AgE[\w\-]{40,}", rf"tvly-(?:dev-|prod-)?{_DIGIT}{{20,}}", rf"(?:xai|pplx)-{_DIGIT}{{40,}}", r"fc-[0-9a-f]{32}\b",
        r"AGE-SECRET-KEY-1[A-Z0-9]{50,}", r"fm[12]_[\w+/=\-]{40,}", r"SK[0-9a-f]{32}\b", r"dapi[0-9a-f]{32}\b",
        r"xox[a-z]-(?=[\w\-]*\d)[\w\-]{10,}", r"xapp-\d-[\w\-]{20,}",
        r"A[KS]IA(?![0-9A-Z]*EXAMPLE)[0-9A-Z]{16}\b", r"AIza[\w\-]{30,}", r"ya29\.[\w\-]{30,}", r"(?<![+/=])1//0[\w\-]{40,}",
        r"eyJ[\w\-]{10,}\.[\w\-]{10,}\.[\w\-]{5,}", r"sk\.eyJ[\w\-]{20,}[\w\-.]*", r"pat[A-Za-z0-9]{14}\.[0-9a-f]{64}",
        r"\d{8,10}:AA[\w\-]{32,}", r"SG\.(?=[\w\-.]*\d)[\w\-]{16,}\.[\w\-]{20,}", r"[MNO][\w\-]{22,27}\.[\w\-]{6}\.(?=[\w\-]*\d)[\w\-]{27,}")) + ")",
    r"(?:hooks\.slack\.com/(?:services|workflows|triggers)|discord(?:app)?\.com/api/webhooks/\d+)/(?!\S*(?i:xxxx|your))[\w+/\-]{20,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----[\s\S]{0,200}?[A-Za-z0-9+/]{40,}[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY(?: BLOCK)?-----|\Z)",
    # user:password@host, but not the usual stand-ins, in his languages too, and not a database on the same machine
    r"\b[a-z][a-z0-9+.\-]{0,20}://[^\s/:@\"'`<>{}]*:"
    r"(?!(?i:pass(?:word|wd)?|pw|pwd|secret|postgres|mysql|root|admin|guest|redis|default|user|test|example|change-?me|(?:npg_)?x+|\*+|\.+|your[\w\-]*|"
    r"my[_\-]?(?:pass(?:word|wd)?|secret)|(?:mi[_\-]?)?(?:clave|contrase[\u00f1n]a)|usuario|benutzer|passwort|kennwort)@)"
    r"(?!\$[A-Za-z_({]|%[^0-9A-F]|[\[(*])[^\s/@\"'`<>{}?]{3,}@"
    r"(?!localhost|127\.|0\.0\.0\.0|\[::1|host\.docker\.internal|(?:db|database|postgres(?:ql)?|mysql|mariadb|mongo(?:db)?|redis|rabbitmq|cache)(?![\w.\-])|[\w.\-]*example\.)",
)]
_LINK = re.compile(r"(?i)[a-z][a-z0-9+.\-]*://|www\.|(?:[\w\-]+\.)+[a-z]{2,}/")
_IN_LINK = re.compile(r"(?i)([?&#](?:[\w\-]*(?:token|secret|passw|signature|auth)[\w\-]*|[\w\-]*key)=)[^&#\s]{8,}")
_SAID = re.compile(
    r"(?i)(?<![\[\w])((?:[\w\-]{0,40}[_\-])?(pass(?:word|code|phrase|wd)|contrase[\u00f1n]a|clave|pin(?: code)?|auth code|(?:api|access|secret|private)[ _\-]?key|secret|token|key|pass)\b)"
    r"((?:(?!pass|contrase|clave|secret|token|key\b|pin\b)[^\n.,;:=|`\"]){0,24}?)(\bis\b|\bes\b|:|=|->|\u2192|\s[\u2014\u2013\-](?=\s))(\s*)"
    r"(?:[\"'`\u201c]([^\"'`\u201d\n]{4,80})[\"'`\u201d]|([^\s\"'`\u201c\u201d,;]{4,}))")
# "the password page is…", "the token count is…": about a screen or a number, not the word itself
_ABOUT = re.compile(r"(?i)\b(page|field|box|label|title|button|screen|form|input|message|error|hint|icon|text|count|limit|length|size|budget|price|cost|usage|rule|check)s?\b")
_PLAIN = frozenset(
    "about after again already also always blank both broken checked correct different displayed done easy empty enough entered fine for from gone good "
    "hashed here hidden incorrect insecure invalid just kept left like long missing must needed never none not nothing now null only optional over "
    "read removed required right safe same saved sent set short shown simple somewhere still stored strong that the there this too true false typed "
    "under unknown unset used useless valid visible weak what when where which with without working wrong yours falta igual larga corta mala "
    "necesaria necesario correcta incorrecta para que una".split())


def _density(s):
    """How often the kind of character changes inside a word: about 0.1 in names, 0.45 in random text."""
    return (len(re.findall(r"[A-Z]?[a-z]+|[A-Z]+|\d+", s)) - len(re.findall(r"[A-Za-z0-9]+", s))) / max(1, sum(ch.isalnum() for ch in s))


def _random(m):
    """One piece of text without spaces: is it a long random string, so a key without a known shape? A link, a
    path, a file name and a git commit (40 hexadecimal digits) are not; what a link carries as key= is."""
    word = m.group(0)
    if _LINK.match(word):
        return _IN_LINK.sub(r"\1" + GONE, word)
    if re.search(r"\.[a-z][a-z0-9]{0,4}$", word) or (word[0] in "/~." and len(word) != 40):
        return word

    def one(r):
        s = re.sub(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", "", r.group(0))
        if re.fullmatch(r"[0-9a-f]{40}", s) or not re.search(r"\d", s) or not re.search(r"[A-Za-z]", s):
            return r.group(0)
        sure = re.fullmatch(r"[0-9a-fA-F]{32,}", s) or (len(s) >= 40 and _density(s) >= 0.25) or (
            s == word.strip(".:!?*") and s.isalnum() and re.search("[a-z]", s) and re.search("[A-Z]", s) and _density(s) >= 0.33)
        return GONE if sure else r.group(0)
    return re.sub(r"[A-Za-z0-9+/_\-]{20,}={0,2}", one, word)


def _said(m):
    """A password or key told in a sentence: "the password is Tiger", `DB_PASSWORD=…`."""
    kind, middle, sep = m.group(2).lower(), m.group(3), m.group(4).strip().lower()
    quoted = m.group(6) is not None
    value = m.group(6) if quoted else m.group(7).rstrip(".:!?)*")
    after = m.string[m.end():]
    if _ABOUT.search(middle) or value.lower() in _PLAIN or re.match(r"\[secret|process\.env|os\.environ|import\.meta|\$|https?:|~?/|\.\.?/|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$", value):
        return m.group(0)
    digit = re.search(r"\d", value)
    if kind.startswith(("pin", "auth")):
        yes = re.fullmatch(r"\d[\d\-]{2,9}", value)
    elif kind.startswith(("passw", "passc", "passp", "contrase", "clave")):
        ends = re.match(r"\s*(?:$|[.,;!?)\n]|(?:and|but|for|y|pero|para)\b)", after) or m.group(0)[-1] in ".!?)"
        yes = re.search(r"\w", value) if not value.isalpha() else (
            quoted or (value != value.lower() and sep in ("is", "es")) or (ends and not value.endswith("ed")))
    elif " " in value or not digit:
        yes = len(value) >= 16 and " " not in value and _density(value) >= 0.33
    elif re.fullmatch(r"[\d.,%:/\-]+", value) or ("/" in value and len(value) < 20) or (kind == "pass" and middle):
        yes = False
    elif kind == "key":
        yes = len(value) >= 16 and _density(value) >= 0.25
    else:  # "the token is space-4" names a step of a scale
        yes = kind not in ("token", "pass") or not re.fullmatch(r"[a-z]+(?:[\-_.][a-z]+)*[\-_.]?\d{1,3}[a-z%]{0,2}", value)
    if not yes:
        return m.group(0)
    whole = m.group(0)
    return whole[:m.start(6) - 1 - m.start()] + GONE if quoted else whole[:m.start(7) - m.start()] + GONE + m.group(7)[len(value):]


def strip_secrets(text):
    """The text without keys, tokens and passwords; everything else word for word."""
    for p in KEYS:
        text = p.sub(GONE, text)
    return _SAID.sub(_said, re.sub(r"[^\s\"'`<>()\[\]{},;|]+", _random, text))
# ---- end of the same lines


# A long random string in a file, given to a name that says what it is: FINNHUB_API_KEY=…, apiKey: "…".
_ASSIGNED = re.compile(
    r"(?i:(?<!page)(?<!csrf)(?:api[_-]?key|secret|token|passw(?:or)?d|access[_-]?key)[\"']?\s*[:=]\s*[\"'](?=[^\"'\s]*\d)(?=[^\"'\s]*[a-z])[A-Za-z0-9+/_]{24,}={0,2}[\"'])"
    r"|(?m:^)[ \t]*(?:export[ \t]+)?[A-Z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD)[ \t]*=[ \t]*(?=\S*\d)(?=\S*[A-Za-z])[A-Za-z0-9+/_]{16,}={0,2}[ \t]*(?m:$)")
# For what is written into the brain itself, which is public, a suspicion is enough.
_LOOSE = re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-/+]{20,}")


def secret_shapes(text: str) -> bool:
    """True when a file holds a key. A false alarm keeps the whole file out of
    a snapshot, so names, stand-ins and local databases are not keys."""
    return any(p.search(text or "") for p in (*KEYS, _ASSIGNED))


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
    """The text of a file. One damaged byte costs one character, not the file:
    read as empty, a list would be written back with nothing in it but the new line."""
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except (FileNotFoundError, IsADirectoryError):
        return default


def write_text(path: Path | str, text: str) -> None:
    """Atomic write: temp file in the same directory, then rename."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:  # half an emoji, cut by a paste, is no reason to write nothing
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
    with open(p, "a", encoding="utf-8", errors="replace") as f:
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
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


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


def handed_over(wait: float = 3, pipe: float = 20) -> str:
    """The text a command was given with ``<<'EOF'`` or through a pipe, else "".
    In a call with several commands a chat's tool leaves a line open here that
    never ends: `chats new` waited on it until the tool gave up. Into a pipe
    somebody is writing, so it gets longer; its end is waited for in no case."""
    try:
        if sys.stdin is None or sys.stdin.isatty():
            return ""
        line, got = sys.stdin.fileno(), []
        while select.select([line], [], [], pipe if stat.S_ISFIFO(os.fstat(line).st_mode) else wait)[0]:
            part = os.read(line, 1 << 16)
            if not part:
                break
            got.append(part)
        return b"".join(got).decode("utf-8", "replace").strip()
    except (OSError, ValueError):
        return sys.stdin.read().strip()  # not a real file (a test), or a system that cannot ask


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
    """Kinds of secret found in text (never the secret itself)."""
    kinds = ("a key", "a webhook address", "a private key", "a password in an address", "a long random value", "a value given to a key, secret, password or token")
    return [k for k, p in zip(kinds, (*KEYS, _ASSIGNED, _LOOSE), strict=True) if p.search(text or "")]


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


def folders_in(parent: Path) -> list[Path]:
    """The folders inside this one that can be looked into. One that cannot
    (a temporary folder of another user) is no project, and only asking
    whether it has a `.git` would end the command with an error."""
    try:
        return sorted(p for p in Path(parent).iterdir() if os.access(p, os.R_OK | os.X_OK) and p.is_dir())
    except OSError:
        return []


def sibling_dirs(brain_root: Path | None = None) -> list[Path]:
    root = Path(brain_root or BRAIN_ROOT)
    return [p for p in folders_in(root.parent) if p.resolve() != root.resolve() and not p.name.startswith(".")]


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


def model_named(name: str, brain_root: Path | None = None) -> str:
    """The full id of a model he names: "fable", "Opus 5.5", "claude-opus-5-6".
    "" when memory/models.json knows none of that name."""
    cfg = read_json(Path(brain_root or BRAIN_ROOT) / "memory" / "models.json", {}) or {}
    n = re.sub(r"[ ._]+", "-", str(name).strip().lower())
    known = (cfg.get("default") or {}).get(n, n if n.startswith("claude-") else "claude-" + n)
    return known if known in (cfg.get("models") or {}) else ""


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
