"""Harvest: take what a project recorded about its own work into the brain.

Why (audit of 2026-12-03, docs/review/2026-12-03-catnip-audit.md): a project
keeps run records, helper contracts, gate runs and lessons in its own
``.brain/``. They reached the brain only when the session that made them had
the brain attached and writable at ``close``. On the first large project most
sessions did not: builder chats had the brain read-only or not at all, so 29
run records, 122 settled helper contracts and 447 lessons stayed in the
project while the brain learned from 6 ledger rows and 49 hires. Learning that
depends on every session pushing to a second repository loses most of its
data; the project's own folder is the durable copy, so the brain reads it.

What it does, for one managed project, all idempotent (a record is keyed by
its session and content, and one already in the brain is left alone):
- ``ledger`` rows from run records (``.brain/log/<day>-<session>.json``);
- ``hire`` records from settled helper contracts (``.brain/log/hr/h-*.json``),
  with the tokens and minutes really used, so wages and timeboxes learn;
- ``outcome`` records from run records that hold gate runs (``import_log``);
- a count of the project's lessons that read as general method, for the lead
  to restate without project names and record with ``learn note`` (text that
  was merely read never becomes a rule by itself, CLAUDE.md rule 8).

Nothing that names the project leaves it (I-05): a record keeps numbers,
classes and model names only; briefs, checks, paths and notes are dropped.
A contract holds the model its brief recommended, which is not always the
model the helper ran on, so harvested hires say ``model_source: contract``.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import common as c
from . import learn

HIRE_FIELDS = ("template", "group", "base_agent", "size", "model", "effort", "task_class", "family", "risk",
               "has_check", "explored", "propensity", "wage_tokens", "band_tokens", "actual_tokens", "passed",
               "sealed", "band_minutes", "time_stop", "actual_minutes")
MODEL_KEYS = ("in", "cache_write", "cache_read", "out", "cost")


def hire_id(contract_id: str) -> str:
    """The same id ``hr settle`` gives the hire record of this contract."""
    return hashlib.sha256(("hire|" + contract_id).encode()).hexdigest()[:16]


def _known(root: Path) -> tuple[set[str], set[str]]:
    """(sessions that already have a ledger row, ids of every inbox record)."""
    sessions: set[str] = set()
    ids: set[str] = set()
    for f in sorted((root / c.INBOX_DIR).glob("*.jsonl")):
        for r in c.read_jsonl(f):
            ids.add(str(r.get("id")))
            if r.get("kind") == "ledger":
                sessions.add(str(r.get("session")))
    for f in sorted((root / "stats" / "ledger").glob("*.jsonl")):
        sessions.update(str(r.get("session")) for r in c.read_jsonl(f))
    return sessions, ids


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def ledger_row(run: dict, family: str, models_cfg: dict) -> dict | None:
    """The ledger record of one run record, or None when it is not one."""
    from . import ledger
    sid = str(run.get("session") or "")
    at = str(run.get("at") or "")
    if not sid or not at or not isinstance(run.get("models"), dict):
        return None
    models = {str(m): {k: v[k] for k in MODEL_KEYS if _num(v.get(k))}
              for m, v in run["models"].items() if isinstance(v, dict)}
    main = max(sorted(models), key=lambda m: float(models[m].get("cost") or 0.0)) if models else ""
    classes = [x for x in run.get("classes") or [] if isinstance(x, str) and x]
    totals = run.get("totals") if isinstance(run.get("totals"), dict) else {}
    row = {"kind": "ledger", "session": sid, "at": at, "family": family,
           "task_class": classes[0] if classes else "", "classes": classes,
           "tier": run.get("tier") if isinstance(run.get("tier"), int) else None,
           "outcome": str(run.get("outcome") or ""), "model": ledger._alias(main, models_cfg) if main else "",
           "models": models, "helpers": run.get("helpers") if _num(run.get("helpers")) else 0,
           "cache_read_share": run.get("cache_read_share") if _num(run.get("cache_read_share")) else None,
           "wall_minutes": run.get("wall_minutes") if _num(run.get("wall_minutes")) else None,
           "recorded_by": "harvest"}
    if _num(totals.get("messages")):
        row["messages"] = int(totals["messages"])
    if run.get("usage") == "unknown":
        row.update(models={}, cache_read_share=None, wall_minutes=None, usage="unknown")
    return learn.with_id(row)


def hire_record(contract: dict) -> dict | None:
    """The hire record of one settled contract, or None when it is not
    settled or carries neither a check result nor real usage."""
    if contract.get("status") != "settled" or not contract.get("id") or not contract.get("session"):
        return None
    if not isinstance(contract.get("passed"), bool) and not _num(contract.get("actual_tokens")):
        return None
    rec = {"kind": "hire", "session": str(contract["session"]),
           "at": str(contract.get("settled_at") or contract.get("at") or ""), "id": hire_id(str(contract["id"]))}
    rec.update({k: contract.get(k) for k in HIRE_FIELDS})
    rec.update(eval=bool(contract.get("eval")), recorded_by="harvest", model_source="contract")
    return rec if rec["at"] else None


def general_lessons(project: Path, brain_root: Path) -> dict:
    """Counts over the project's lessons file, and the lines that read as
    general method (they tell what to do and name no path or project)."""
    path = Path(project) / ".brain" / "memory" / "lessons.jsonl"
    try:
        raw = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return {"total": 0, "unreadable": 0, "general": [], "duplicates": 0}
    numbered, bad = [], 0  # (line number in the file, row): the lead is told to pick lines by number
    for n, line in enumerate(raw, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            row = None
        if isinstance(row, dict):
            numbered.append((n, row))
        else:
            bad += 1
    rows = [r for _, r in numbered]
    names = learn.known_project_ids(brain_root) + learn.project_words(project)
    seen: set[str] = set()
    general, dup = [], 0
    for n, row in numbered:
        text = " ".join(str(row.get("text") or row.get("lesson") or row.get("body") or "").split())
        if not text:
            continue
        key = c.sha256_text(text.lower())
        if key in seen:
            dup += 1
            continue
        seen.add(key)
        if learn.actionable(text) and not learn.project_specific(text, names):
            general.append((n, text))
    return {"total": len(rows), "unreadable": bad, "general": general, "duplicates": dup}


def _record(rec: dict, root: Path) -> str:
    """Append one record to its own session's pending inbox file."""
    path = learn._writable_session_file(root, rec["session"])
    c.append_jsonl(path, rec)
    return str(path)


def harvest(project: Path, brain_root: Path | None = None, since: str = "", dry_run: bool = False) -> dict:
    root = Path(brain_root or c.BRAIN_ROOT)
    project = Path(project)
    manifest = c.load_manifest(project)
    family = str(manifest.get("family") or "unknown")
    cfg = c.read_json(root / "memory" / "models.json", {}) or {}
    have_ledger, have_ids = _known(root)
    log = project / ".brain" / "log"
    out = {"ledger": [], "hires": [], "ledger_known": 0, "hires_known": 0, "unsettled": 0, "outcomes": 0,
           "outcomes_known": 0}

    for f in sorted(log.glob("*.json")):
        run = c.read_json(f, None)
        if not isinstance(run, dict) or "session" not in run or "models" not in run:
            continue
        if since and str(run.get("at", "")) < since:
            continue
        row = ledger_row(run, family, cfg)
        if row is None:
            continue
        if row["session"] in have_ledger:
            out["ledger_known"] += 1
            continue
        have_ledger.add(row["session"])
        out["ledger"].append(row)

    for f in sorted((log / "hr").glob("h-*.json")):
        contract = c.read_json(f, None)
        if not isinstance(contract, dict):
            continue
        if since and str(contract.get("at", "")) < since:
            continue
        rec = hire_record(contract)
        if rec is None:
            out["unsettled"] += 1
            continue
        if rec["id"] in have_ids:
            out["hires_known"] += 1
            continue
        have_ids.add(rec["id"])
        out["hires"].append(rec)

    if not dry_run:
        for rec in out["ledger"] + out["hires"]:
            _record(rec, root)
    from . import outcomes
    imported = outcomes.import_log(project, root, since=since, dry_run=dry_run)
    out["outcomes"] = len(imported["records"]) if dry_run else imported["added"]
    out["outcomes_known"] = len(imported["skipped"])
    out["lessons"] = general_lessons(project, root)
    return out


def cmd_harvest(args) -> int:
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    project = c.resolve_project(getattr(args, "project", None), root)
    if project is None or not c.is_managed(project):
        print("harvest needs a managed project (--project <path>)")
        return 1
    if args.since and not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])(T[\d:.]+Z?)?", args.since):
        print(f"--since takes a date such as 2026-11-25; {args.since!r} is not one")
        return 1
    r = harvest(project, root, args.since or "", args.dry_run)
    verb = "would add" if args.dry_run else "added"
    print(f"harvest: {verb} {len(r['ledger'])} session record(s), {len(r['hires'])} settled hire(s) and "
          f"{r['outcomes']} gate outcome(s) to the inbox")
    print(f"already in the brain: {r['ledger_known']} session(s), {r['hires_known']} hire(s), "
          f"{r['outcomes_known']} session(s) with outcomes; {r['unsettled']} contract(s) not settled, left out")
    cost = sum(float(m.get("cost") or 0.0) for row in r["ledger"] for m in row["models"].values())
    if r["ledger"]:
        print(f"the new session records hold about ${cost:,.0f} of work at list prices")
    les = r["lessons"]
    if les["total"]:
        print(f"lessons in the project: {les['total']} ({les['duplicates']} repeated, {les['unreadable']} unreadable "
              f"line(s)); {len(les['general'])} say what to do and name no path or project")
        shown = les["general"] if args.lessons else les["general"][:0]
        for n, text in shown:
            print(f"  line {n}: {c.clip(text, 200)}")
        if les["general"] and not args.lessons:
            print("  list them with --lessons; most are still about this project's own subject, so pick the ones "
                  "about method, restate each in general words and record it with "
                  "`brain learn note --evidence review:<file>`")
    if not args.dry_run and (r["ledger"] or r["hires"] or r["outcomes"]):
        print("next: `brain learn consolidate` in a brain-only session folds them in")
    return 0


def add_parsers(s) -> None:
    h = s.add_parser("harvest", help="take a project's own records (sessions, hires, gate runs) into the inbox",
                     description=__doc__.split("\n\n")[0])
    h.add_argument("--since", help="only records at or after this ISO date")
    h.add_argument("--lessons", action="store_true", help="list the project lessons that say what to do and name no path or project")
    h.add_argument("--dry-run", action="store_true")
    c.add_project_arg(h)
    h.set_defaults(func=cmd_harvest)
