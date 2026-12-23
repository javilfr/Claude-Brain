"""What the owner said, word for word, kept in the project.

A long project is steered by messages sent hours apart, many of them while the
chat is still working. The audit of 22 Dec 2026 found one of fourteen on the
project's main branch: only the chat's start was saved, and a message typed
while Claude works is stored in the transcript in another form that nothing
read. ``sync`` reads the chat's own transcript from where it last stopped and
appends every new message to ``.brain/REQUESTS.md``. Every brain command that
touches a project calls it, so no hook and no rule to remember is needed.

Kept out: machine messages (other chats, tool notices, summaries), keys and
passwords, and the body of a very long paste, which goes to a file of its own.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
from pathlib import Path

from . import common as c

REQUESTS = ".brain/REQUESTS.md"
LONG = 6000         # characters; a longer message gets its own file
SHOWN = 1500        # and this much of it stays in the list
TITLE = "# Requests, as he wrote them\n"
# A heading of ours, or one a chat wrote by hand: "## 30. 2026-12-22 06:03 · main chat", also with a minute nobody knew ("00:0x").
HEADER = re.compile(r"^## (?P<n>\d+\. )?(\d{4}-\d\d-\d\d \d\d:\d[\dx])(?= UTC\b| ·| \(|[ \t]*$)(.*)$", re.M)
NOTE = re.compile(r"\s*\[\+\d+ pictures? or file\]\s*$|(?<= in \.brain/requests/)[\d-]{15}(?=-)")  # what may differ between two readings of one message
# How a text begins that looks typed but was put in by Claude Code or by another chat. Only the beginning counts: he
# may quote any of these. One shows at its end alone: what `send_later` or a schedule sends (seen in a real chat on
# 22 Dec 2026). The same pattern stands in .brain/hooks/chat.py (a test compares them).
MACHINE = re.compile(
    r"\s*(?:(?:\[[^\]\n]{1,80}\][ \t]*)?<(?:wake|relay|system-reminder|system-note|task-notification|cross-session-message|agent-message"
    r"|child-session-event|webhook-payload|routine-fire-payload|github-trigger-context|command-\w+|local-command-\w+|bash-\w+|user-memory-\w+)(?:[\s>]|$)"
    r"|\[(?:SYSTEM NOTIFICATION|Subagent hand-back|Request interrupted by user)|Another Claude session sent a message\b[^\n]{0,40}:|Stop hook feedback:"
    r"|This session is being continued from (?:a previous conversation|another machine)|Caveat: The messages below|(?:(?i:ultra ?code|ultrathink)\b[.:,!]?\s+)?You are an auxiliary chat of "
    r"|Claude Code restarted (?:in the middle of your last turn|while this )|Continue from where you left off\. (?:Note: this session|This session moved)"
    r"|(?:Tool loaded\.|Continue from where you left off\.)\s*$|(?s:.*?)<system-reminder>\s*This task fired at )")


# ---------------------------------------------------------------- time
def eastern(when: _dt.datetime) -> _dt.datetime:
    """The same moment on a clock in Miami. The rule is written out because a
    small container may have no time-zone files."""
    when = when.astimezone(_dt.timezone.utc)
    first = lambda month: _dt.datetime(when.year, month, 1, tzinfo=_dt.timezone.utc)
    sunday = lambda d, n: d + _dt.timedelta(days=(6 - d.weekday()) % 7 + 7 * (n - 1))
    summer = sunday(first(3), 2) + _dt.timedelta(hours=7) <= when < sunday(first(11), 1) + _dt.timedelta(hours=6)
    return when.astimezone(_dt.timezone(_dt.timedelta(hours=-4 if summer else -5)))


def parse_time(stamp: str) -> _dt.datetime | None:
    try:
        d = _dt.datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)


def miami(stamp: str | _dt.datetime | None = None) -> str:
    """"21 Dec, 6:52 pm" in Miami time, the only time shown to him."""
    d = stamp if isinstance(stamp, _dt.datetime) else (parse_time(stamp) if stamp else c.now())
    if d is None:
        return str(stamp)
    d = eastern(d)
    return f"{d.day} {d:%b}, {d.hour % 12 or 12}:{d:%M} {'am' if d.hour < 12 else 'pm'}"


# ---------------------------------------------------------------- reading a transcript
def _text_of(content) -> str | None:
    """The typed text of a message, or None when it is a tool's answer."""
    if isinstance(content, str):
        return content
    if not isinstance(content, list) or not content or not all(
            isinstance(b, dict) and b.get("type") in ("text", "image", "document") for b in content):
        return None
    parts = [b["text"] for b in content if b.get("type") == "text" and isinstance(b.get("text"), str)]
    if MACHINE.match("\n".join(parts)):
        return None
    # A frame of the program after his words is not his; one before them makes the whole a machine's.
    text = "\n".join(p for i, p in enumerate(parts) if not (i and MACHINE.match(p))).strip()
    return with_pictures(text, sum(b.get("type") != "text" for b in content))


def from_a_timer(data: dict) -> bool:
    """True when a message hook is called for what a timer inside the chat
    sends. A newer Claude Code names it (``source``); 2.1.354 does not, but the
    same words stand in the call that set the timer (tried live, 22 Dec 2026)."""
    if data.get("source") in ("loop_wakeup", "schedule_wakeup"):
        return True
    words = b'"prompt":' + json.dumps(str(data.get("prompt") or ""), ensure_ascii=False).encode("utf-8", "replace")
    try:
        with open(data["transcript_path"], "rb") as f:
            return any(words in l and (b'"name":"CronCreate"' in l or b'"name":"ScheduleWakeup"' in l) for l in f)
    except (KeyError, TypeError, OSError):
        return False


def with_pictures(text: str, n: int) -> str:
    return text + (f"\n[+{n} picture{'s' if n > 1 else ''} or file]" if n else "")


def turn_of(row: dict) -> tuple[str, str] | None:
    """(time, text) when a transcript row is a message the owner typed: at the
    prompt (a ``user`` row) or while Claude was working (a queued message,
    stored as an attachment)."""
    if row.get("isSidechain") or row.get("isMeta") or row.get("isCompactSummary"):
        return None
    if row.get("type") == "attachment":
        a = row.get("attachment") if isinstance(row.get("attachment"), dict) else {}
        if a.get("type") != "queued_command" or a.get("isMeta") or a.get("commandMode") not in (None, "prompt"):
            return None
        origin, content, when = a.get("origin"), a.get("prompt"), a.get("timestamp") or row.get("timestamp")
    elif row.get("type") == "user":
        msg = row.get("message") if isinstance(row.get("message"), dict) else {}
        if msg.get("role", "user") != "user":
            return None
        origin, content, when = row.get("origin"), msg.get("content"), row.get("timestamp")
    else:
        return None
    if isinstance(origin, dict) and origin.get("kind") not in (None, "human"):
        return None
    text = _text_of(content)
    if not text or not text.strip() or MACHINE.match(text):
        return None
    return str(when or "unknown"), text.strip()


def turns(transcript: Path | str, start: int = 0) -> tuple[list[tuple[str, str]], int]:
    """His messages in a transcript from byte ``start`` on, and where to go on
    next time. A half-written last line is left for the next reading."""
    found, end = [], start
    try:
        with open(transcript, "rb") as f:
            f.seek(start)
            for raw in f:
                if not raw.endswith(b"\n"):
                    break
                end += len(raw)
                if b'"user"' not in raw and b"queued_command" not in raw:
                    continue
                try:
                    row = json.loads(raw)
                except ValueError:
                    continue
                t = turn_of(row) if isinstance(row, dict) else None
                if t and t not in found[-3:]:
                    found.append(t)
    except OSError:
        return [], start
    return found, end


LINE, TAIL = 350, 80_000_000  # characters of a note about the work in hand; bytes at the end of a long chat (pictures stand inside it)
_RESULT = re.compile(rb'"type":\s*"tool_result"')


def _backwards(path: Path | str, most: int, block: int = 1 << 17):
    """The lines at the end of a file, the last one first, without a line that ``most`` bytes cut in the middle."""
    with open(path, "rb") as f:
        at = f.seek(0, 2)
        stop, rest = max(0, at - most), []  # the pieces of a line that is longer than a block, last piece first
        while at > stop:
            size = min(block, at - stop)
            at -= size
            f.seek(at)
            first, *lines = f.read(size).split(b"\n")
            if lines:
                yield b"".join([lines.pop(), *reversed(rest)])
                yield from reversed(lines)
                rest = []
            rest.append(first)
        if not stop:
            yield b"".join(reversed(rest))


def _answered(raw: bytes) -> set[bytes]:
    """The calls whose results stand in a row. Not parsed: a picture is a million characters."""
    ids, at = set(), raw.find(b'"tool_use_id"')
    while at >= 0:
        ids.update(raw[at + 13:at + 200].split(b'"')[1:2])
        at = raw.find(b'"tool_use_id"', at + 13)
    return ids


def waiting(command: str, sid: str | None = None) -> list[tuple[str, str]]:
    """His messages, (time, text), oldest first, since Claude last wrote him more than a line in passing or ended a turn
    with words. Empty too when the brain's ``command`` ("save") that asks is not one of this chat: a helper has the chat's id
    in its shell, but its calls stand in a file of its own. A call of the chat stands here, after his message, names the
    command and has no result yet; the chat may well run something else while a helper works."""
    main, _ = c.transcript_paths(sid)
    his: list[tuple[str, str]] = []
    results: set[bytes] = set()
    names = re.compile(r"(?i)brain\b.*\b" + re.escape(command) + r"\b", re.S)
    call, ours = None, False  # the message with the last Bash calls, and whether one of them is the one that asks
    try:
        for raw in _backwards(main, TAIL):
            if _RESULT.search(raw, 0, 4096):
                if not ours:
                    results |= _answered(raw)
                continue
            queued = b"queued_command" in raw
            if not queued and b'"type":"attachment"' in raw:  # the program's own notes, some of them half a million characters
                continue
            claude = b'"assistant"' in raw and (b'"text"' in raw or (not ours and b'"Bash"' in raw))
            if not claude and b'"user"' not in raw and not queued:
                continue
            try:
                row = json.loads(raw)
            except ValueError:  # half written
                continue
            if not isinstance(row, dict):
                continue
            t = turn_of(row)
            if t:
                if not ours:
                    return []
                his.append(t)
            elif row.get("type") == "assistant" and not row.get("isSidechain"):
                msg = row.get("message") if isinstance(row.get("message"), dict) else {}
                blocks = [b for b in msg.get("content") or [] if isinstance(b, dict)] if isinstance(msg.get("content"), list) else []
                bash = [b for b in blocks if b.get("type") == "tool_use" and b.get("name") == "Bash"]
                if bash and not ours:
                    if call and call[0] != msg.get("id"):
                        return []
                    call = (msg.get("id"),)
                    ours = any(str(b.get("id")).encode() not in results and names.search(str(b.get("input"))) for b in bash)
                wrote = sum(len(b["text"]) for b in blocks if b.get("type") == "text" and isinstance(b.get("text"), str))
                if wrote > LINE or (wrote and msg.get("stop_reason") == "end_turn"):
                    break
    except (OSError, TypeError, AttributeError):
        return []
    return his[::-1] if ours else []


# ---------------------------------------------------------------- the project's list
def flat(text: str) -> str:
    return " ".join(str(text).split())


def same(body: str) -> str:
    """A message without what two readings of it may tell differently."""
    return flat(NOTE.sub("", body))


def entries(text: str) -> list[tuple[str, str]]:
    """(header, message) of each saved request, oldest first. The header
    starts with the time. In a list kept by hand the message is the quoted
    part of an entry; what stands around it are the chat's own notes."""
    marks, rows = list(HEADER.finditer(text or "")), []
    for i, m in enumerate(marks):
        body = text[m.end():(marks[i + 1].start() if i + 1 < len(marks) else len(text))].strip()
        quoted = re.findall(r"(?m)^> ?(.*)$", body) if m.group("n") else []
        rows.append(((m.group(2) + m.group(3)).strip(), "\n".join(quoted).strip() or body))
    return rows


def _minutes(stamp: str) -> int | None:
    try:
        return int(_dt.datetime.strptime(stamp[:16].replace("x", "0"), "%Y-%m-%d %H:%M").replace(tzinfo=_dt.timezone.utc).timestamp() // 60)
    except ValueError:
        return None


def home(project: Path, text: str) -> Path:
    """Where a message belongs when several managed projects lie side by side:
    the one it names by its folder's name, when it names exactly one."""
    project = Path(project)
    flatten = lambda s: " " + " ".join(re.findall(r"[^\W_]+", s.lower())) + " "
    named = [p for p in c.folders_in(project.resolve().parent) if flatten(p.name).strip() and flatten(p.name) in flatten(text) and c.is_managed(p)]
    return named[0] if len(named) == 1 and named[0] != project.resolve() and c.is_managed(project) else project


def by_hand(stamp: str) -> str | None:
    """The moment a chat noted beside his words, "22 Dec, 1:20 am" in Miami
    time, as UTC; None when it cannot be read. The year is the latest that fits."""
    m = re.search(r"(\d{1,2})\.? ([A-Za-z]{3})[a-z]*\.?,? (?:\d{4},? )?(?:at |about )?(\d{1,2})[:.](\d\d) ?([ap])\.?m", stamp)
    if not m:
        return None
    for year in (c.now().year, c.now().year - 1):
        try:
            d = _dt.datetime.strptime(f"{m.group(1)} {m.group(2).title()} {year} {int(m.group(3)) % 12 + (12 if m.group(5) in 'pP' else 0)} {m.group(4)}", "%d %b %Y %H %M")
        except ValueError:
            return None
        guess = d.replace(tzinfo=_dt.timezone.utc) + _dt.timedelta(hours=5)
        d = guess - (eastern(guess).replace(tzinfo=_dt.timezone.utc) - d.replace(tzinfo=_dt.timezone.utc))
        if d <= c.now() + _dt.timedelta(days=1):
            return d.strftime("%Y-%m-%dT%H:%M:%SZ")
    return None


def _known(have: list[tuple[int | None, str]], key: tuple[int | None, str]) -> bool:
    return any(b == key[1] and (m is None or key[0] is None or abs(m - key[0]) <= 5) for m, b in have)


def take(project: Path, there: str, then: str = "") -> list[tuple[str, str]]:
    """Messages in another chat's list (``there``) that this project's list
    lacks, added as they stand there; returns (time, words) of each. ``then``
    is the list where the two chats parted: what was taken out here since then
    does not come back."""
    path = Path(project) / REQUESTS
    here = c.read_text(path) or TITLE
    key = lambda h, b: (_minutes(h), same(b))
    have = [key(h, b) for h, b in entries(here) + entries(then)]
    marks, new, more = list(HEADER.finditer(there or "")), [], ""
    for i, m in enumerate(marks):
        raw = there[m.start():(marks[i + 1].start() if i + 1 < len(marks) else len(there))].strip()
        h, b = entries(raw)[0]
        if not b.strip() or MACHINE.match(b) or _known(have, key(h, b)):  # a chat with an older hook may have saved its first message as his
            continue
        have.append(key(h, b))
        new.append((h[:16], b))
        more += "\n" + raw + "\n"
    if new:
        c.write_text(path, here.rstrip("\n") + "\n" + more)
    return new


def joined(text: str) -> str:
    """The lists of two chats put together: each message once, the newest last,
    because that end is what every chat reads."""
    marks = list(HEADER.finditer(text or ""))
    have, parts, last = [], [], 0
    for i, m in enumerate(marks):
        raw = text[m.start():(marks[i + 1].start() if i + 1 < len(marks) else len(text))]
        h, b = entries(raw)[0]
        k = (_minutes(h), same(b))
        last = k[0] or last
        if not (b.strip() and k[0] is not None and _known(have, k)) and not MACHINE.match(b):
            parts.append((last, i, raw.strip("\n")))
        have.append(k)
    return text[:marks[0].start()].rstrip("\n") + "\n\n" + "\n\n".join(raw for _, _, raw in sorted(parts)) + "\n" if parts else text


def add(project: Path, messages: list[tuple[str, str]], who: str = "") -> int:
    """Append messages that are not in the list yet; returns how many. The
    same words within five minutes are one message seen twice (a hook and a
    command both save it); the same words later are a new one."""
    project = Path(project)
    path = project / REQUESTS
    old = c.read_text(path) or TITLE
    have = [(_minutes(h), same(b)) for h, b in entries(old)]
    new, n = "", 0
    for stamp, text in messages:
        d = parse_time(stamp) or c.now()
        d = d.astimezone(_dt.timezone.utc)
        text = c.strip_secrets(text.strip())
        if not text:
            continue
        body = text
        if len(text) > LONG:
            name = f".brain/requests/{d:%Y-%m-%d-%H%M}-{c.sha256_text(same(text))[:6]}.md"  # two in one minute are two files
            body = f"{text[:SHOWN].rstrip()} …\n\n[{len(text):,} characters; the whole text is in {name}]"
        key = (int(d.timestamp() // 60), same(body))
        if _known(have, key):
            continue
        if len(text) > LONG:
            c.write_text(project / name, text + "\n")
        have.append(key)
        e = eastern(d)
        head = f"## {d:%Y-%m-%d %H:%M} UTC ({e.hour % 12 or 12}:{e:%M} {'am' if e.hour < 12 else 'pm'} Miami{', ' + who if who else ''})"
        # a pasted heading that looks like one of ours would split the entry
        new += f"\n{head}\n\n" + HEADER.sub(lambda m: " " + m.group(0), body) + "\n"
        n += 1
    if n:
        c.write_text(path, old.rstrip("\n") + "\n" + new)
    return n


def _mark(sid: str, project: Path) -> Path:
    from . import hookstate
    return hookstate.state_dir() / f"{hookstate._safe(sid)}.{c.sha256_text(str(Path(project).resolve()))[:10]}.said"


def sync(project: Path, sid: str | None = None) -> int:
    """Save this chat's new messages to the project; returns how many. Quiet
    and quick: it starts where the last call stopped. Never raises."""
    try:
        sid = sid or c.session_id()
        main, _ = c.transcript_paths(sid)
        if main is None or not main.is_file():
            return 0
        mark = _mark(sid, project)
        at = c.read_json(mark, {}) or {}
        size = main.stat().st_size
        start = at.get("offset", 0) if at.get("path") == str(main) and at.get("offset", 0) <= size else 0
        if not (Path(project) / REQUESTS).is_file():
            start = 0
        found, end = turns(main, start)
        places: dict[Path, list] = {}
        for t in found:
            places.setdefault(home(project, t[1]), []).append(t)
        n = sum(add(p, rows) for p, rows in places.items())
        c.write_json(mark, {"path": str(main), "offset": end})
        return n
    except Exception:
        return 0


_PASTE = re.compile(r"<pasted_content[^>]*>(.*?)(?:</pasted_content[^>]*>|\Z)", re.S)


def recent(project: Path, n: int = 3, width: int = 220) -> list[str]:
    """His last few messages, newest first, one line each. A bare "Continue"
    is left out: the message it continues is the one that matters."""
    own = lambda b: flat(_PASTE.sub(lambda m: f"[pasted text, {len(m.group(1)):,} characters]", b))
    rows = [(h, own(b)) for h, b in entries(c.read_text(Path(project) / REQUESTS)) if b.strip()]
    last = 0  # by time: what he typed in another chat is added later than it was said
    order = []
    for i, (h, _) in enumerate(rows):
        last = _minutes(h) or last
        order.append((last, i))
    rows = [rows[i] for _, i in sorted(order)]
    said = [r for r in rows if len(r[1].split()) >= 4] or rows
    out = []
    for h, b in reversed(said[-n:]):
        d = parse_time(h[:16].replace(" ", "T").replace("x", "0"))
        out.append(f"{'about ' if 'x' in h[:16] else ''}{miami(d)}: {c.clip(b, width)}")
    return out


def earlier_chats(sid: str, hours: float = 24) -> list[Path]:
    """Transcripts of other chats in this folder that are still on disk: a
    chat cut in its first turns never ran a brain command."""
    import time
    main, _ = c.transcript_paths(sid)
    if main is None or not main.parent.is_dir():
        return []
    files = []
    for f in main.parent.glob("*.jsonl"):
        try:
            if f != main and f.stat().st_mtime >= time.time() - hours * 3600:
                files.append(f)
        except OSError:
            continue
    return sorted(files, key=lambda f: f.stat().st_mtime)
