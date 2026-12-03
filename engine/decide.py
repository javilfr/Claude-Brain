"""`brain decide`: the lifecycle of the project's .brain/DECISIONS.md.

Why a command: on the first large project the file reached 175 KB with three
numbering schemes, because several chats appended to it by hand at once, and a
handover had to tell the reader to `tail` it. Here one command appends rows
with ids that continue across the archive and carry the session's first four
characters (two chats on two branches cannot both write a bare `D-212`),
`--tidy` moves old rows to an archive file and leaves a pointer, and the
owner's own standing instructions are marked so they stay in the live file and
can be listed on their own instead of being copied into every handover.

Rows the command cannot read (prose, old ids like `D-c20-31`) are never moved
or rewritten: a tool that "cleans up" what it does not understand loses it.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import common as c

DECISION_MAX = 400
KEEP = 60
BIG_BYTES = 40_000
LIST_CLIP = 160
OWNER_MARK = "**Owner rule:**"

_TABLE_HEAD = re.compile(r"^\|\s*#\s*\|")
_TABLE_SEP = re.compile(r"^\|[\s:|-]+\|\s*$")
_ROW_TABLE = re.compile(r"^\|\s*\**D-(\d+)\**(?:\s*\(([0-9a-z]{4})\))?\s*\|", re.IGNORECASE)
_ROW_LIST = re.compile(r"^-\s+\**D-(\d+)\**(?:\s*\(([0-9a-z]{4})[,)])?", re.IGNORECASE)
_OWNER = re.compile(r"\*\*(owner rule:|your call)", re.IGNORECASE)
_CONT = re.compile(r"^(\s+\S|[\s>*]*overturned\b)", re.IGNORECASE)
_POINTER = re.compile(r"^Earlier decisions D-\d+ to D-\d+ are in ")
_ANY_ID = re.compile(r"\bD-(\d+)\b")


def path(project: Path) -> Path:
    return Path(project) / ".brain" / "DECISIONS.md"


def archive_dir(project: Path) -> Path:
    return Path(project) / ".brain" / "archive"


def short_session() -> str:
    """First four characters of the session id. A `session_` prefix and the
    `01` every ULID-style id starts with are skipped: otherwise every chat
    would get the same suffix and it would tell two chats apart no better
    than no suffix."""
    s = re.sub(r"^session[_-]?", "", c.session_id(), flags=re.IGNORECASE)
    s = re.sub(r"[^A-Za-z0-9]", "", s).lower()
    if len(s) >= 20 and s.startswith("01"):
        s = s[2:]
    return (s or "none")[:4].ljust(4, "0")


# ---------------------------------------------------------------- parsing
def parse_rows(lines: list[str]) -> list[dict]:
    """Rows with a readable `D-<n>` id: {start, end (exclusive), num, owner, text}.
    An `OVERTURNED:` line or an indented line right under a row belongs to it."""
    rows: list[dict] = []
    i = 0
    while i < len(lines):
        m = _ROW_TABLE.match(lines[i]) or _ROW_LIST.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        # An indented line under a row is part of it, a sub-bullet included;
        # only a line at the margin that starts a new row or table ends it.
        while (j < len(lines) and lines[j].strip() and _CONT.match(lines[j])
               and not lines[j].startswith(("|", "- "))
               and not (_ROW_TABLE.match(lines[j].lstrip()) or _ROW_LIST.match(lines[j].lstrip()))):
            j += 1
        rows.append({"start": i, "end": j, "num": int(m.group(1)), "owner": bool(_OWNER.search(lines[i])),
                     "text": lines[i]})
        i = j
    return rows


def hand_written(lines: list[str], rows: list[dict]) -> int:
    """Lines after the first table or row that the command cannot read."""
    covered = {k for r in rows for k in range(r["start"], r["end"])}
    starts = [k for k, l in enumerate(lines) if l.startswith(("|", "- "))] + [r["start"] for r in rows]
    if not starts:
        return 0
    n = 0
    for k in range(min(starts), len(lines)):
        l = lines[k]
        if k in covered or not l.strip() or _TABLE_HEAD.match(l) or _TABLE_SEP.match(l) or _POINTER.match(l) or l.startswith("#"):
            continue
        n += 1
    return n


def highest_id(project: Path) -> int:
    texts = [c.read_text(path(project))] + [c.read_text(f) for f in sorted(archive_dir(project).glob("DECISIONS-*.md"))]
    return max([int(n) for t in texts for n in _ANY_ID.findall(t)] + [0])


def one_line(row_text: str) -> str:
    t = row_text.strip()
    if t.startswith("|"):
        t = " · ".join(x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", t.strip("|")) if x.strip())
    elif t.startswith("- "):
        t = t[2:]
    return c.clip(t, LIST_CLIP)


# ---------------------------------------------------------------- writing
def _cell(s: str) -> str:
    return " ".join(str(s).split()).replace("|", "\\|")


def _sentence(s: str) -> str:
    return " ".join(s.split()).rstrip(". ")


def table_row(header: str, rid: str, decision: str, why: str, undo: str, item: str, owner: bool) -> str:
    cols = [x.strip().lower() for x in header.strip().strip("|").split("|")]
    has_undo = any("revers" in h or "undo" in h for h in cols)
    has_item = any("item" in h for h in cols)
    if item and not has_item:
        why = f"{_sentence(why)} (plan item {item})"
    cells = []
    placed = False
    for h in cols:
        if h == "#":
            cells.append(rid)
        elif "date" in h or h == "when":
            cells.append(c.today())
        elif any(w in h for w in ("decision", "decided", "what", "choice", "chose")) and not placed:
            placed = True
            cells.append((OWNER_MARK + " " if owner else "") + decision)
        elif any(w in h for w in ("why", "reason", "because", "rationale")):
            cells.append(why)
        elif "revers" in h or "undo" in h:
            cells.append(undo)
        elif "item" in h:
            cells.append(item)
        elif "status" in h:
            cells.append(("standing rule" if owner else "decided") + (f"; undo: {undo}" if undo and not has_undo else ""))
        else:
            cells.append("")
    if not placed:
        # A hand-made table with its own column names: the decision still has
        # to be in the row. It takes the first empty column, or joins the reason.
        text = (OWNER_MARK + " " if owner else "") + decision
        free = [k for k, (h, v) in enumerate(zip(cols, cells)) if h != "#" and not v]
        if free:
            cells[free[0]] = text
        elif len(cells) > 1:
            cells[-1] = f"{text}. {cells[-1]}" if cells[-1] else text
        else:
            cells.append(text)
    return "| " + " | ".join(_cell(x) for x in cells) + " |"


def list_row(rid_num: int, sid: str, decision: str, why: str, undo: str, item: str, owner: bool) -> str:
    line = f"- **D-{rid_num}** ({sid}, {c.today()}) " + (OWNER_MARK + " " if owner else "") + f"{_sentence(decision)}. Why: {_sentence(why)}."
    if undo:
        line += f" Undo: {_sentence(undo)}."
    if item:
        line += f" Item: {_sentence(item)}."
    return line


def append(project: Path, decision: str, why: str, undo: str = "", owner: bool = False, item: str = "") -> str:
    """Append one row and return its id."""
    num, sid = highest_id(project) + 1, short_session()
    text = c.read_text(path(project)) or "# Decisions\n\nOne line per decision made without asking you.\n"
    lines = text.splitlines()
    heads = [k for k, l in enumerate(lines) if _TABLE_HEAD.match(l)]
    if heads:
        h = heads[-1]
        at = h
        last_row = h
        for k in range(h + 1, len(lines)):
            if lines[k].startswith("|"):
                at = last_row = k
            elif lines[k].strip() and _CONT.match(lines[k]):
                at = k
            else:
                break
        row = table_row(lines[h], f"D-{num} ({sid})", decision, why, undo, item, owner)
        if at > last_row:
            # A note sits under the last row (the owner's OVERTURNED line). It
            # stays with its decision, and the new row opens the table again
            # below it: a row put straight after the note would not be a table.
            sep = [lines[h + 1]] if h + 1 < len(lines) and _TABLE_SEP.match(lines[h + 1]) else []
            lines[at + 1:at + 1] = ["", lines[h]] + sep + [row]
        else:
            lines.insert(at + 1, row)
    else:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ([""] if not parse_rows(lines) else []) + [list_row(num, sid, decision, why, undo, item, owner)]
    c.write_text(path(project), "\n".join(lines) + "\n")
    return f"D-{num} ({sid})"


def tidy(project: Path, keep: int = KEEP) -> dict:
    """Move all but the last `keep` rows, except owner rows, to an archive file.
    Nothing is deleted; unreadable rows stay where they are."""
    lines = c.read_text(path(project)).splitlines()
    rows = parse_rows(lines)
    older = rows[:-keep] if keep > 0 else rows
    moving = [r for r in older if not r["owner"]]
    out = {"moved": len(moving), "hand": hand_written(lines, rows), "archive": ""}
    if not moving:
        return out
    lo, hi = min(r["num"] for r in moving), max(r["num"] for r in moving)
    arch = archive_dir(project) / f"DECISIONS-{lo}-{hi}.md"
    gone = {k for r in moving for k in range(r["start"], r["end"])}
    heads = [k for k, l in enumerate(lines) if _TABLE_HEAD.match(l)]
    body = [lines[k] for k in sorted(gone)]
    head = [lines[heads[-1]], lines[heads[-1] + 1]] if heads and heads[-1] + 1 < len(lines) and _TABLE_SEP.match(lines[heads[-1] + 1]) else []
    old = c.read_text(arch)
    block = "\n".join([f"# Decisions D-{lo} to D-{hi} (archived {c.today()})", ""] + head + body) + "\n"
    c.write_text(arch, (old.rstrip("\n") + "\n\n" if old.strip() else "") + block)
    rel = arch.relative_to(Path(project)).as_posix()
    pointer = f"Earlier decisions D-{lo} to D-{hi} are in {rel}"
    at = heads[-1] if heads else min(r["start"] for r in rows)
    kept = [l for k, l in enumerate(lines[:at]) if k not in gone] + [pointer, ""] + [l for k, l in enumerate(lines) if k >= at and k not in gone]
    c.write_text(path(project), "\n".join(kept).rstrip("\n") + "\n")
    out["archive"] = rel
    return out


def summary(project: Path) -> dict:
    text = c.read_text(path(project))
    rows = parse_rows(text.splitlines())
    return {"rows": len(rows), "standing": sum(r["owner"] for r in rows), "bytes": len(text.encode())}


def overturned(lines: list[str], row: dict) -> str:
    """" · OVERTURNED: <his words>" when the owner wrote that under the row."""
    for l in lines[row["start"] + 1:row["end"]]:
        m = re.match(r"^[\s>*]*overturned\b[:*\s]*(.*)$", l, re.IGNORECASE)
        if m:
            return " · OVERTURNED" + (f": {c.clip(m.group(1).strip(), 80)}" if m.group(1).strip() else "")
    return ""


def boot_line(project: Path) -> str:
    try:
        s = summary(project)
        lines = c.read_text(path(project)).splitlines()
        over = [r for r in parse_rows(lines) if overturned(lines, r)]
    except Exception:
        return ""
    parts = []
    if over:
        parts.append(f"the owner overturned D-{over[-1]['num']}" + (f" and {len(over) - 1} more" if len(over) > 1 else "")
                     + ": brain decide --list")
    if s["bytes"] > BIG_BYTES:
        parts.append(f"decisions file is {s['bytes'] // 1024} KB: brain decide --tidy")
    if s["standing"]:
        parts.append(f"{s['standing']} standing owner rule{'s' if s['standing'] != 1 else ''}: brain decide --standing")
    return "; ".join(parts)


# ---------------------------------------------------------------- cli
@c.serial(".brain/DECISIONS.md")
def cmd_decide(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = parse_rows(c.read_text(path(project)).splitlines())
    if getattr(args, "tidy", False):
        r = tidy(project, args.keep if getattr(args, "keep", None) is not None else KEEP)
        print(f"moved {r['moved']} decision(s)" + (f" to {r['archive']}" if r["archive"] else "")
              + f"; {r['hand']} hand-written row(s) left as they are")
        return 0
    if getattr(args, "standing", False):
        owned = [r for r in rows if r["owner"]]
        for r in owned:
            print(one_line(r["text"]))
        if not owned:
            print("no standing owner rules recorded")
        return 0
    if getattr(args, "list", None) is not None:
        lines = c.read_text(path(project)).splitlines()
        for r in rows[-max(1, args.list):]:
            print(one_line(r["text"]) + overturned(lines, r))
        if not rows:
            size = len(c.read_text(path(project)).encode())
            print("no decisions recorded yet" if size < 600 else
                  f"no row this command can read: the file holds {size // 1024} KB written by hand "
                  "(left as it is; new decisions get ids from here on)")
        return 0
    decision = " ".join((args.decision or "").split())
    why, undo = " ".join((args.why or "").split()), " ".join((args.undo or "").split())
    if not decision and not why and getattr(args, "keep", None) is not None:
        print("--keep goes with --tidy: `brain decide --tidy --keep <rows>`")
        return 1
    if not decision or not why:
        print("refused: give the decision and --why")
        return 1
    if len(decision) > DECISION_MAX:
        print(f"refused: the decision is {len(decision)} characters (at most {DECISION_MAX}); put the reasoning in a memo and point to it")
        return 1
    if c.find_secrets(" ".join((decision, why, undo, args.item or ""))):
        print("refused: the text looks like it holds a secret; never write keys or passwords into the record")
        return 1
    same = [r for r in rows if not overturned(c.read_text(path(project)).splitlines(), r)
            and decision.lower() in [cell.strip().lower() for cell in re.split(r"(?<!\\)\|", r["text"])]]
    if same:
        print(f"already recorded as D-{same[-1]['num']}; nothing added")
        return 0
    rid = append(project, decision, why, undo, bool(args.owner), args.item or "")
    print(f"recorded {rid}" + (" (standing owner rule)" if args.owner else ""))
    return 0


def register(sub) -> None:
    p = sub.add_parser("decide", help="record a decision in .brain/DECISIONS.md; --list, --standing, --tidy")
    c.add_project_arg(p)
    p.add_argument("decision", nargs="?", help="what was decided (at most 400 characters)")
    p.add_argument("--why", help="the reason")
    p.add_argument("--undo", help="what he would see if it were reversed, or how to reverse it")
    p.add_argument("--owner", action="store_true", help="the owner's own standing instruction about how to work")
    p.add_argument("--item", help="the plan item it belongs to")
    p.add_argument("--list", nargs="?", type=int, const=10, default=None, metavar="N", help="the last N rows (default 10)")
    p.add_argument("--standing", action="store_true", help="only the owner's standing rules")
    p.add_argument("--tidy", action="store_true", help="move old rows to .brain/archive/ (owner rows stay)")
    p.add_argument("--keep", type=int, default=None, help="with --tidy: rows to keep (default 60)")
    p.set_defaults(func=cmd_decide)
