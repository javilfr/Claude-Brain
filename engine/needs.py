"""`brain needs`: the lifecycle of the owner's NEEDS_YOU.md.

Why a command: on the first large project the file was written by hand and
only ever grew (67 items, 67 KB, 53 never closed, 15 "try build N" items each
made obsolete by the next). Only the word RESOLVED closed an item, so ANSWERED
and DONE items stayed open in STATUS.md, and nothing was ever archived.

So the file stays plain markdown the owner can read and edit on GitHub, but one
function (`parse`) holds the rule for what is closed, `add --key` retires the
item a new one replaces, `tidy` moves closed items to an archive (never
deletes), and every change rewrites STATUS.md so the two never disagree.
Machine fields live in one HTML comment under the heading, invisible on GitHub.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import common as c

CLOSE_WORDS = ("RESOLVED", "ANSWERED", "DONE", "SUPERSEDED", "WITHDRAWN")
KINDS = ("try", "decide", "click", "account", "start", "look", "info")
TITLE_MAX = 90
WARN_BYTES = 12_000
STALE_DAYS = 3
ARCHIVE = Path(".brain") / "archive" / "NEEDS_YOU_done.md"

_HEADING = re.compile(r"^##\s+(.*?)\s*$")
_ID = re.compile(r"^(\d+[a-z]?)[.)]?\s+(.*)$")
_CLOSED = re.compile(r"^[\s>*]*(" + "|".join(CLOSE_WORDS) + r")(?:\*\*)?(?=[:\s]|$)", re.IGNORECASE)
_META = re.compile(r"^\s*<!--\s*brain:(.*?)-->\s*$")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def path(project: Path) -> Path:
    return Path(project) / "NEEDS_YOU.md"


# ---------------------------------------------------------------- parsing
def _closed_word(heading_text: str, title: str, body_lines: list[str]) -> tuple[str, str]:
    """(closing word, the line that closed it), or ("", "")."""
    for line in (heading_text, title, *body_lines):
        m = _CLOSED.match(line)
        if m:
            return m.group(1).upper(), line
    return "", ""


def _meta(body_lines: list[str]) -> dict:
    if body_lines:
        m = _META.match(body_lines[0])
        if m:
            return dict(kv.split("=", 1) for kv in m.group(1).split() if "=" in kv)
    return {}


def parse(text: str) -> tuple[str, list[dict]]:
    """(header, items). Every `## ` heading starts an item; ids are `[0-9]+[a-z]?`
    when the heading has one (older hand-written items may not). The header and
    each body are kept verbatim so a rewrite changes only what was asked."""
    lines = text.splitlines()
    header: list[str] = []
    chunks: list[tuple[str, list[str]]] = []
    for line in lines:
        if _HEADING.match(line):
            chunks.append((line, []))
        elif chunks:
            chunks[-1][1].append(line)
        else:
            header.append(line)
    items = []
    for heading, body in chunks:
        heading_text = _HEADING.match(heading).group(1)
        m = _ID.match(heading_text)
        iid, title = (m.group(1), m.group(2)) if m else ("", heading_text)
        while body and not body[-1].strip():
            body.pop()
        word, why = _closed_word(heading_text, title, body)
        meta = _meta(body)
        items.append({"id": iid, "title": title, "heading": heading, "body": "\n".join(body),
                      "closed": bool(word), "closed_word": word, "closed_line": why,
                      "key": meta.get("key", ""), "kind": meta.get("kind", ""), "added": meta.get("added", "")})
    return "\n".join(header), items


def render(header: str, items: list[dict]) -> str:
    out = header.rstrip("\n") + "\n\n" if header.strip() else ""
    for it in items:
        out += it["heading"] + "\n" + (it["body"].rstrip("\n") + "\n" if it["body"].strip() else "") + "\n"
    return out.rstrip("\n") + "\n"


def load(project: Path) -> tuple[str, list[dict]]:
    text = c.read_text(path(project))
    if not text.strip():
        text = "# Needs you\n\nThings only you can do. Reply in chat, or write `RESOLVED:` under an item.\n"
    return parse(text)


def open_titles(text: str) -> list[str]:
    return [_HEADING.match(it["heading"]).group(1) for it in parse(text)[1] if not it["closed"]]


def _num(iid: str) -> int:
    m = re.match(r"\d+", iid or "")
    return int(m.group()) if m else 0


def _age(it: dict) -> int | None:
    return c.days_since(it["added"]) if it.get("added") and c.days_since(it["added"]) < 10 ** 6 else None


def _closed_on(it: dict) -> str:
    m = _DATE.search(it.get("closed_line") or "")
    return m.group() if m else ""


def find(items: list[dict], iid: str) -> dict | None:
    iid = str(iid).strip().lower()
    return next((it for it in items if it["id"].lower() == iid), None)


def close_item(it: dict, word: str, note: str = "", line: str = "") -> None:
    line = line or f"{word}: {c.today()}" + (f" — {note.strip()}" if note and note.strip() else "")
    it["body"] = (it["body"].rstrip("\n") + "\n\n" if it["body"].strip() else "") + line
    it.update(closed=True, closed_word=word, closed_line=line)


def click_path(how: str) -> str:
    if " > " not in how:
        return how.strip()
    return " → ".join(f"**{s.strip()}**" for s in how.split(" > ") if s.strip())


def new_item(num: int, title: str, why: str, how: str = "", meanwhile: str = "", kind: str = "",
             key: str = "", default: str = "") -> dict:
    meta = " ".join(f"{k}={v}" for k, v in (("kind", kind), ("key", key), ("added", c.now_iso())) if v)
    body = [f"<!-- brain: {meta} -->", f"- **Why:** {why.strip()}"]
    if how and how.strip():
        body.append(f"- **How:** {click_path(how)}")
    if default and default.strip():
        body.append(f"- **If you do nothing:** {default.strip()}")
    if meanwhile and meanwhile.strip():
        body.append(f"- **Meanwhile:** {meanwhile.strip()}")
    return parse(f"## {num}. {title.strip()}\n" + "\n".join(body) + "\n")[1][0]


# ---------------------------------------------------------------- writing
def save(project: Path, header: str, items: list[dict]) -> int:
    """Write the file, refresh STATUS.md, warn when it is too long; returns bytes."""
    text = render(header, items)
    c.write_text(path(project), text)
    try:
        from . import state
        state.write_status(project)
    except Exception as e:  # a status failure must never lose the needs change
        print(f"(STATUS.md not refreshed: {c.clip(str(e), 80)})")
    size = len(text.encode())
    if size > WARN_BYTES:
        print(f"NEEDS_YOU.md is {size // 1024} KB: run `brain needs tidy`")
    return size


def summary(project: Path) -> dict:
    text = c.read_text(path(project))
    items = parse(text)[1]
    opened = [it for it in items if not it["closed"]]
    ages = [a for a in (_age(it) for it in opened) if a is not None]
    return {"open": len(opened), "closed": len(items) - len(opened),
            "oldest_days": max(ages) if ages else None, "bytes": len(text.encode()),
            "stale": sum(a > STALE_DAYS for a in ages)}


def boot_line(project: Path) -> str:
    try:
        s = summary(project)
    except Exception:
        return ""
    if not s["open"]:
        return ""
    line = f"needs owner: {s['open']} open"
    if s["oldest_days"] is not None:
        line += f" (oldest {s['oldest_days']} day{'s' if s['oldest_days'] != 1 else ''})"
    if s["stale"]:
        line += f"; {s['stale']} look stale: brain needs stale"
    return line


# ---------------------------------------------------------------- cli
def cmd_add(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    title = " ".join((args.title or "").split())
    if not title:
        print("refused: the item needs a title")
        return 1
    if len(title) > TITLE_MAX:
        print(f"refused: the title is {len(title)} characters; keep it under {TITLE_MAX} and put the rest in --why")
        return 1
    if not (args.why or "").strip():
        print("refused: --why is required (one line: why only he can do this)")
        return 1
    kind = getattr(args, "kind", None) or ""
    if kind != "info" and not (args.how or "").strip():
        print("refused: --how is required (the click steps), except for --kind info")
        return 1
    header, items = load(project)
    num = max([_num(it["id"]) for it in items] + [0]) + 1
    gone = []
    if args.key:
        for it in items:
            if not it["closed"] and it["key"] == args.key:
                close_item(it, "SUPERSEDED", line=f"SUPERSEDED: by item {num} ({c.today()})")
                gone.append(it["id"] or it["title"])
    it = new_item(num, title, args.why, args.how or "", args.meanwhile or "", kind, args.key or "", args.default or "")
    save(project, header, [it] + items)
    print(f"added item {num}" + (f"; superseded item(s) {', '.join(gone)}" if gone else ""))
    return 0


def cmd_close(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    header, items = load(project)
    it = find(items, args.id)
    if not it:
        print(f"no item {args.id} in NEEDS_YOU.md")
        return 1
    if it["closed"]:
        print(f"item {it['id']} is already closed ({it['closed_word']}); nothing changed")
        return 0
    close_item(it, (args.word or "RESOLVED").upper(), args.note or "")
    save(project, header, items)
    print(f"item {it['id']} closed: {it['closed_word']}")
    return 0


def _line(it: dict) -> str:
    age = _age(it)
    return f"{it['id'] or '-'} {it['kind'] or '-'} {str(age) + 'd' if age is not None else '?d'} {c.clip(it['title'], 70)}"


def cmd_list(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    items = load(project)[1]
    shown = [it for it in items if args.all or not it["closed"]]
    if not shown:
        print("nothing waits on the owner" if not items else "no open items (use --all to see closed ones)")
        return 0
    for it in shown:
        print(_line(it) + (f" [closed: {it['closed_word']}]" if it["closed"] else ""))
    return 0


def tidy(project: Path, keep: int = 3) -> tuple[int, int]:
    """Move closed items, except the `keep` most recently closed, to the archive.
    Returns (moved, new size in bytes). Nothing is deleted."""
    header, items = load(project)
    closed = [(i, it) for i, it in enumerate(items) if it["closed"]]
    # Most recent first: by the date on the closing line; the file is newest
    # first, so on a tie the item higher up was closed later.
    ranked = sorted(closed, key=lambda p: (_closed_on(p[1]), -p[0]), reverse=True)
    kept_ids = {id(it) for _, it in ranked[:max(0, keep)]}
    moving = [it for _, it in closed if id(it) not in kept_ids]
    opened = [it for it in items if not it["closed"]]
    numbered = sorted([it for it in opened if it["id"]], key=lambda it: (_num(it["id"]), it["id"]), reverse=True)
    staying = numbered + [it for it in opened if not it["id"]] + [it for it in items if id(it) in kept_ids]
    if moving:
        arch = Path(project) / ARCHIVE
        old = c.read_text(arch)
        block = f"# Archived {c.today()}\n\n" + render("", moving)
        c.write_text(arch, (old.rstrip("\n") + "\n\n" if old.strip() else "") + block)
    size = save(project, header, staying) if (moving or staying != items) else len(render(header, items).encode())
    return len(moving), size


def cmd_tidy(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    moved, size = tidy(project, args.keep_closed)
    print(f"moved {moved} closed item(s) to {ARCHIVE.as_posix()}; NEEDS_YOU.md is now {size:,} bytes")
    return 0


def suggestion(it: dict) -> str:
    n = it["id"] or "N"
    if it["kind"] in ("try", "look"):
        return f"superseded by a newer one? `brain needs close {n} --word WITHDRAWN`"
    if it["kind"] == "decide":
        return "the default applies: close it as ANSWERED with the default"
    return "still needed?"


def cmd_stale(args) -> int:
    project = c.need_project(args)
    if not project:
        return 0
    items = [it for it in load(project)[1] if not it["closed"]]
    old = [it for it in items if (_age(it) is None or _age(it) > args.days)]
    if not old:
        print(f"no open item is older than {args.days} day(s)")
        return 0
    old.sort(key=lambda it: -(_age(it) if _age(it) is not None else -1))
    for it in old:
        age = _age(it)
        print(f"{it['id'] or '-'} {it['kind'] or '-'} {str(age) + ' days' if age is not None else 'age unknown'}: "
              f"{c.clip(it['title'], 60)} · {suggestion(it)}")
    return 0


def register(sub) -> None:
    p = sub.add_parser("needs", help="the owner's NEEDS_YOU.md: add, close, list, tidy, stale")
    s = p.add_subparsers(dest="needs_cmd")
    a = s.add_parser("add", help="add an item at the top (newest first); --key retires the open item it replaces")
    c.add_project_arg(a)
    a.add_argument("title")
    a.add_argument("--why", help="one line: why only he can do this")
    a.add_argument("--how", help="click steps, ' > ' separated, or free text")
    a.add_argument("--meanwhile", help="what happens until then")
    a.add_argument("--kind", choices=KINDS)
    a.add_argument("--key", help="items with the same key replace each other (e.g. build)")
    a.add_argument("--default", help="what happens if he does nothing")
    a.set_defaults(func=cmd_add)
    a = s.add_parser("close", help="close an item with a word and a note (idempotent)")
    c.add_project_arg(a)
    a.add_argument("id")
    a.add_argument("--word", choices=("RESOLVED", "ANSWERED", "DONE", "WITHDRAWN"), default="RESOLVED")
    a.add_argument("--note", help="what he said or what happened")
    a.set_defaults(func=cmd_close)
    a = s.add_parser("list", help="open items, newest first, one line each")
    c.add_project_arg(a)
    a.add_argument("--all", action="store_true", help="closed items too")
    a.set_defaults(func=cmd_list)
    a = s.add_parser("tidy", help="move closed items to .brain/archive/NEEDS_YOU_done.md (nothing is deleted)")
    c.add_project_arg(a)
    a.add_argument("--keep-closed", dest="keep_closed", type=int, default=3)
    a.set_defaults(func=cmd_tidy)
    a = s.add_parser("stale", help="open items older than D days, with a suggested action")
    c.add_project_arg(a)
    a.add_argument("--days", type=int, default=STALE_DAYS)
    a.set_defaults(func=cmd_stale)
    p.set_defaults(func=cmd_list, project=None, all=False)
