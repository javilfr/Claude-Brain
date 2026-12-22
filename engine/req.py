"""The requirements ledger.

Every sentence of a request becomes a line: the owner's exact words, what will
satisfy them ("passes when"), and at the end a pointer to evidence. ``check``
exits non-zero while any line is unfinished, so "done" cannot be claimed on a
feeling. Stored as ``.brain/requirements.jsonl``; ``.brain/REQUIREMENTS.md`` is
a generated view for reading.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import common as c


def path(project: Path) -> Path:
    return Path(project) / ".brain" / "requirements.jsonl"


class LedgerError(Exception):
    """The ledger file has a line that cannot be read."""


def load(project: Path) -> list[dict]:
    """Read the ledger strictly. A line that does not parse (a half-written
    file, a merge conflict between two chats) stops everything: skipping it
    would let `check` pass with a requirement missing, and the next write
    would delete that requirement for good."""
    rows = []
    try:
        text = path(project).read_text(encoding="utf-8")
    except FileNotFoundError:
        return rows
    except UnicodeDecodeError as e:
        raise LedgerError(f"requirements.jsonl is not readable text ({c.clip(str(e), 60)})")
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            raise LedgerError(f"requirements.jsonl line {n} is not valid JSON; repair it (or restore the file from git) before going on")
        if not isinstance(row, dict) or not row.get("id"):
            raise LedgerError(f"requirements.jsonl line {n} is not a requirement (no id)")
        rows.append(row)
    return join(rows)


RANK = {"done": 2, "dropped": 1}  # what a chat settled wins over a line another chat still had open


def _words(row: dict) -> str:
    return " ".join(str(row.get("quote", "")).split()).lower()


def _tag(text: str) -> str:
    return c.sha256_text(text)[:3]


def join(rows: list[dict]) -> list[dict]:
    """One row per id. When two chats' ledgers are merged, every line of both
    is kept, so an id can stand twice: as the same requirement in an older
    and a newer state, or as two requirements that took the same number. The
    first is joined (done wins, evidence of both). Of the second, one keeps
    the id and the others get it with a tag made from their own words, so
    every chat that reads the file arrives at the same ids."""
    same_id: dict[str, dict[str, dict]] = {}
    for r in rows:
        words = same_id.setdefault(str(r["id"]), {})
        old = words.get(_words(r))
        if old is None or (str(r.get("added", "")) or "~") < (str(old.get("added", "")) or "~"):
            words[_words(r)] = r
    keeper = {rid: min(w, key=lambda q: (str(w[q].get("added", "")) or "~", _tag(q), q)) for rid, w in same_id.items()}
    out: dict[str, dict] = {}
    for r in rows:
        rid, words = str(r["id"]), _words(r)
        if words != keeper[rid]:
            r = dict(r, id=f"{rid}-{_tag(words)}")
        old = out.get(r["id"])
        if old is None:
            out[r["id"]] = r
            continue
        new_wins = RANK.get(r.get("status"), 0) >= RANK.get(old.get("status"), 0)
        first, second = (r, old) if new_wins else (old, r)
        both = {**second, **{k: v for k, v in first.items() if v not in ("", None, [])}}
        evidence = {str(e): e for x in (old, r) for e in (x.get("evidence") or [])}
        out[r["id"]] = {**both, "evidence": list(evidence.values())}
    return list(out.values())


def guarded(func):
    """Turn a broken ledger into one clear line and exit code 2."""
    def run(args):
        try:
            return func(args)
        except LedgerError as e:
            print(f"requirements: {e}")
            return 2
    return run


def save(project: Path, rows: list[dict]) -> None:
    c.write_jsonl(path(project), rows)
    render(project, rows)


def render(project: Path, rows: list[dict]) -> None:
    out = ["# Requirements", "", "Generated from `requirements.jsonl` by `brain req`. Each line is the owner's own words, the test for it, and the evidence.", "",
           "| Id | Owner's words | Passes when | Status | Evidence |", "|---|---|---|---|---|"]
    for r in rows:
        ev = "; ".join(r.get("evidence", [])) or (r.get("reason", "") if r.get("status") == "dropped" else "")
        cell = lambda s: c.clip(str(s), 220).replace("|", "\\|")
        if r.get("implied"):
            r = dict(r, quote="(implied) " + r.get("quote", "") + (f" — assumed: {r['assumption']}" if r.get("assumption") else ""))
        out.append(f"| {r['id']} | {cell(r.get('quote', ''))} | {cell(r.get('passes_when', ''))} | {r.get('status', 'open')} | {cell(ev)} |")
    c.write_text(Path(project) / ".brain" / "REQUIREMENTS.md", "\n".join(out) + "\n")


def next_id(rows: list[dict]) -> str:
    """The next number, with a short tag of this chat: two chats that both
    add a line before either sees the other's must not take the same id."""
    nums = [int(m.group(1)) for r in rows if (m := re.match(r"R-(\d+)(?:-|$)", str(r.get("id", ""))))]
    chat = c.session_id()
    return f"R-{(max(nums) + 1 if nums else 1):03d}" + ("" if chat == "local" else "-" + _tag(chat))


def find(rows: list[dict], rid: str) -> dict | None:
    """The row with this id; the tag may be left out when only one has the number."""
    hits = _hits(rows, rid)
    return hits[0] if len(hits) == 1 else None


def _hits(rows: list[dict], rid: str) -> list[dict]:
    rid = rid.lower()
    return [r for r in rows if str(r.get("id", "")).lower() == rid] or [r for r in rows if str(r.get("id", "")).lower().startswith(rid + "-")]


def absent(rows: list[dict], rid: str) -> str:
    hits = _hits(rows, rid)
    return f"no requirement {rid}" + (": say which, " + " or ".join(r["id"] for r in hits[:5]) if hits else "")


def problems(rows: list[dict]) -> list[str]:
    """Why the ledger does not yet allow 'done'."""
    out = []
    for r in rows:
        status = r.get("status", "open")
        if status == "dropped":
            if not r.get("reason"):
                out.append(f"{r['id']}: dropped without a reason")
            continue
        if not r.get("passes_when"):
            out.append(f"{r['id']}: no 'passes when' (how will this be checked?)")
        if status != "done":
            out.append(f"{r['id']}: open — {c.clip(r.get('quote', ''), 70)}")
        elif not r.get("evidence"):
            out.append(f"{r['id']}: marked done with no evidence")
    return out


# ---------------------------------------------------------------- cli
def cmd_add(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = load(project)
    quote = " ".join(args.quote.split())
    if any(r.get("quote") == quote for r in rows):
        print("already in the ledger (same words); nothing added")
        return 0
    row = {"id": next_id(rows), "quote": quote, "passes_when": (args.passes_when or "").strip(),
           "check": (args.check or "").strip(), "status": "open", "evidence": [], "added": c.today()}
    if args.implied:
        # Not the owner's words: something the request needs in order to hold.
        # Kept apart so an assumption is never mistaken for an instruction.
        row["implied"] = True
        if args.assumption:
            row["assumption"] = args.assumption.strip()
    rows.append(row)
    save(project, rows)
    print(f"{row['id']} added" + ("" if row["passes_when"] else " (no 'passes when' yet)"))
    return 0


def cmd_set(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = load(project)
    r = find(rows, args.id)
    if not r:
        print(absent(rows, args.id))
        return 1
    if args.passes_when:
        r["passes_when"] = args.passes_when.strip()
    if args.check:
        r["check"] = args.check.strip()
    save(project, rows)
    print(f"{r['id']} updated")
    return 0


def cmd_evidence(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = load(project)
    r = find(rows, args.id)
    if not r:
        print(absent(rows, args.id))
        return 1
    for e in args.evidence:
        e = c.clip(e, 240)
        if e not in r.setdefault("evidence", []):
            r["evidence"].append(e)
    if args.done:
        if not r.get("passes_when"):
            print(f"{r['id']}: cannot mark done without a 'passes when'")
            return 1
        r["status"] = "done"
        r["done"] = c.today()
    save(project, rows)
    print(f"{r['id']}: {len(r['evidence'])} evidence item(s), status {r['status']}")
    return 0


def cmd_verify(args) -> int:
    """Run each open line's check command and record the result: exit 0 adds
    the log as evidence and marks the line done; anything else leaves it open.
    Found in the CB-202 trial: every line already held its check, yet the lead
    had to run each one and copy the result by hand."""
    project = c.need_project(args)
    if not project:
        return 1
    from .gate import run_filtered
    rows = load(project)
    unknown = [i for i in args.id if find(rows, i) is None]
    if unknown:
        print("; ".join(absent(rows, i) for i in unknown))
        return 1
    chosen = [find(rows, i)["id"] for i in args.id]
    todo = [r for r in rows if r.get("status", "open") == "open" and (not chosen or r["id"] in chosen)]
    if not todo:
        print("no open requirement to verify")
        return 0
    failed = 0
    for r in todo:
        cmd = (r.get("check") or "").strip()
        if not cmd:
            print(f"{r['id']}: no check command; verify it another way and use `brain req evidence`")
            failed += 1
            continue
        res = run_filtered(cmd, project, project, timeout=args.timeout, default=600)
        if res["exit"] == 127:
            print(f"{r['id']}: the check is not a runnable command (exit 127); verify it another way and use `brain req evidence`")
            failed += 1
            continue
        if res["exit"] != 0:
            print(f"{r['id']}: FAILED (exit {res['exit']}) · log {res['log']}")
            for l in res["shown"][-4:]:
                print("  " + l)
            failed += 1
            continue
        ev = c.clip(f"`{cmd}` exit 0 on {c.today()} · log {res['log']}", 240)
        r.setdefault("evidence", []).append(ev)
        if r.get("passes_when"):
            r["status"], r["done"] = "done", c.today()
            print(f"{r['id']}: passed · done")
        else:
            print(f"{r['id']}: passed · left open: it has no 'passes when' yet")
            failed += 1
    save(project, rows)
    return 1 if failed else 0


def cmd_drop(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = load(project)
    r = find(rows, args.id)
    if not r:
        print(absent(rows, args.id))
        return 1
    r["status"], r["reason"] = "dropped", args.reason.strip()
    save(project, rows)
    print(f"{r['id']} dropped: {r['reason']}")
    return 0


def cmd_list(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = load(project)
    shown = [r for r in rows if not args.open or r.get("status", "open") == "open"]
    if not shown:
        print("ledger is empty" if not rows else "no open requirements")
        return 0
    for r in shown[: args.limit]:
        print(f"{r['id']} [{r.get('status', 'open')}] {c.clip(r.get('quote', ''), 90)}" + (f" → {c.clip(r['passes_when'], 70)}" if r.get("passes_when") else ""))
    if len(shown) > args.limit:
        print(f"… {len(shown) - args.limit} more (see .brain/REQUIREMENTS.md)")
    return 0


def cmd_check(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    rows = load(project)
    probs = problems(rows)
    done = sum(r.get("status") == "done" for r in rows)
    if probs:
        print(f"requirements: {done}/{len(rows)} done with evidence; not finished:")
        for p in probs[:20]:
            print(" -", p)
        if len(probs) > 20:
            print(f" … {len(probs) - 20} more")
        return 1
    if not rows:
        # At project size an empty ledger proves nothing: the request's
        # sentences were never written down, so "done" cannot be checked.
        from .state import read_state
        tier = read_state(project).get("tier") or str(c.load_manifest(project).get("tier", ""))
        stage = read_state(project).get("stage") or ""
        if tier in ("2", "3") and stage in ("build", "verify", "deliver", "learn", "done"):
            print("requirements: the ledger is empty at project size; add the request's sentences with `brain req add` before calling anything done")
            return 1
        print("requirements: ledger is empty (fine for an answer or a small task)")
        return 0
    print(f"requirements: all {len(rows)} line(s) done with evidence or dropped with a reason")
    return 0


def register(sub) -> None:
    p = sub.add_parser("req", help="the requirements ledger: add, list, evidence, verify, drop, check")
    s = p.add_subparsers(dest="req_cmd")
    a = s.add_parser("add", help="add a line with the owner's exact words")
    c.add_project_arg(a)
    a.add_argument("--quote", required=True)
    a.add_argument("--passes-when", dest="passes_when")
    a.add_argument("--check", help="command or method that verifies it")
    a.add_argument("--implied", action="store_true", help="not the owner's words: a need the request implies")
    a.add_argument("--assumption", help="with --implied: what was assumed and why")
    a.set_defaults(func=guarded(cmd_add))
    a = s.add_parser("set", help="set 'passes when' or the check for a line")
    c.add_project_arg(a)
    a.add_argument("id")
    a.add_argument("--passes-when", dest="passes_when")
    a.add_argument("--check")
    a.set_defaults(func=guarded(cmd_set))
    a = s.add_parser("evidence", help="attach evidence; --done marks the line done")
    c.add_project_arg(a)
    a.add_argument("id")
    a.add_argument("evidence", nargs="+")
    a.add_argument("--done", action="store_true")
    a.set_defaults(func=guarded(cmd_evidence))
    a = s.add_parser("verify", help="run each open line's check; a pass records the log as evidence and marks it done")
    c.add_project_arg(a)
    a.add_argument("id", nargs="*", help="only these lines (default: every open line)")
    a.add_argument("--timeout", type=float, default=None, help="seconds per check; default: its timebox learned from earlier runs (at most 600)")
    a.set_defaults(func=guarded(cmd_verify))
    a = s.add_parser("drop", help="drop a line with a reason")
    c.add_project_arg(a)
    a.add_argument("id")
    a.add_argument("--reason", required=True)
    a.set_defaults(func=guarded(cmd_drop))
    a = s.add_parser("list")
    c.add_project_arg(a)
    a.add_argument("--open", action="store_true")
    a.add_argument("--limit", type=int, default=15)
    a.set_defaults(func=guarded(cmd_list))
    a = s.add_parser("check", help="exit non-zero while any line is unfinished")
    c.add_project_arg(a)
    a.set_defaults(func=guarded(cmd_check))
    p.set_defaults(func=guarded(cmd_list), project=None, open=False, limit=15)
