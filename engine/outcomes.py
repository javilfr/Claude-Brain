"""Outcomes the lead records for work other sessions did: ``brain learn outcome``
and ``brain learn import-log``.

Why: the statistical learner (engine/mlearn.py) counts a task only from an
``outcome`` record with a verifying check, and builder chats attach the brain
read-only, so their own ``close`` never reaches it. The lead is the one who
accepts or sends back each builder item, so it records one outcome per
accepted item: task class, model and effort, time-box against time taken,
tokens and cost when known, and how many times the item came back. The
records go into the brain inbox under the builder's session, so they pass
through the normal consolidation and replay like every other record.

Privacy (I-05): an item's label is kept only as a salted hash (the project's
own salt), and ``source`` holds generic kinds of evidence, never paths or
text from the project. What happened on the project side stays there.

``import-log`` turns the run records sessions leave in a project's
``.brain/log/*.json`` into outcome records when they hold gate runs, so a
builder's ``close`` that could not reach the brain is not lost.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import common as c
from . import learn

SOURCES = ("lead-review", "gate-log", "run-record", "stream-progress", "merge-commit", "lead-message", "owner-message")
RISKS = ("trivial", "standard", "high", "one-way-door")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
CLASS_RE = re.compile(r"^[a-z][a-z0-9-]*(\.[a-z0-9][a-z0-9-]*)?$")
SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{6,80}$")


def item_hash(label: str, project: Path | None) -> str:
    """Salted 12-hex hash of an item label: stable within one project, not
    comparable across projects, and the label itself never leaves it."""
    salt = learn.project_salt(project) if project is not None else ""
    return c.sha256_text(f"{salt}\nitem\n{' '.join(str(label).split()).casefold()}")[:12]


def _num(v, name: str, problems: list[str]):
    if v is None or v == "":
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        problems.append(f"{name} must be a number")
        return None
    if x < 0:
        problems.append(f"{name} must not be negative")
        return None
    return int(x) if name == "tokens" else x


def from_session_json(data) -> dict:
    """What a ``get_session`` result says about a session's model, effort and
    usage. Only fields actually present are returned; ``context_tokens`` is the
    size of the context, not the tokens the session consumed, so it is kept
    apart and never used as ``tokens``."""
    out: dict = {}
    if not isinstance(data, dict):
        return out
    ccr = data.get("ccr") if isinstance(data.get("ccr"), dict) else data
    ctx = ccr.get("session_context") if isinstance(ccr.get("session_context"), dict) else {}
    meta = ccr.get("external_metadata") if isinstance(ccr.get("external_metadata"), dict) else {}
    if ccr.get("id"):
        out["session"] = str(ccr["id"])
    model_id = meta.get("last_served_model") or ctx.get("model") or ccr.get("configured_model")
    if model_id:
        out["model_id"] = str(model_id)
    if ctx.get("effort_level"):
        out["effort"] = str(ctx["effort_level"]).lower()
    usage = meta.get("usage") if isinstance(meta.get("usage"), dict) else ccr.get("usage") if isinstance(ccr.get("usage"), dict) else {}
    for key in ("total_cost_usd", "cost_usd", "cost"):
        if isinstance(usage.get(key), (int, float)):
            out["cost"] = float(usage[key])
            break
    if isinstance(usage.get("total_tokens"), int):
        out["tokens"] = usage["total_tokens"]
    elif any(isinstance(usage.get(k), int) for k in ("input_tokens", "output_tokens")):
        out["tokens"] = sum(int(usage.get(k) or 0) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens"))
    cu = meta.get("context_usage") if isinstance(meta.get("context_usage"), dict) else {}
    if isinstance(cu.get("used_tokens"), int) and cu["used_tokens"] > 0:
        out["context_tokens"] = cu["used_tokens"]
    return out


def build(fields: dict, project: Path | None, models_cfg: dict | None = None) -> tuple[dict | None, list[str]]:
    """(outcome record, []) from the lead's account of one item, or (None,
    problems). ``fields``: session, item, task_class, family, model, effort,
    model_id, risk, tier, check (bool), accepted (bool), returned (int),
    timebox_minutes, minutes, tokens, cost, explored, propensity, at, source
    (list), note_hash. Nothing is guessed: a missing number stays out."""
    p: list[str] = []
    f = dict(fields)
    sid = str(f.get("session") or "")
    if not SESSION_RE.match(sid):
        p.append("--session must be the builder's session id")
    label = str(f.get("item") or "").strip()
    if not label:
        p.append("--item must name the item (only a salted hash of it is kept)")
    cls = str(f.get("task_class") or "")
    if not CLASS_RE.match(cls):
        p.append("--class must be a task class such as software.bugfix")
    family = str(f.get("family") or (cls.split(".")[0] if cls else ""))
    model, effort = str(f.get("model") or "").strip().lower(), str(f.get("effort") or "").strip().lower()
    if not model:
        p.append("--model is needed (opus, sonnet, haiku, fable or a model id)")
    if effort not in EFFORTS:
        p.append(f"--effort must be one of {', '.join(EFFORTS)}")
    risk = str(f.get("risk") or "standard")
    if risk not in RISKS:
        p.append(f"--risk must be one of {', '.join(RISKS)}")
    tier = f.get("tier")
    if tier is not None and (not isinstance(tier, int) or isinstance(tier, bool) or tier not in (0, 1, 2, 3)):
        p.append("--tier must be 0-3")
    returned = f.get("returned", 0)
    if not isinstance(returned, int) or isinstance(returned, bool) or returned < 0:
        p.append("--returned must be a whole number of times the item came back")
        returned = 0
    accepted = f.get("accepted", True)
    if not isinstance(accepted, bool):
        p.append("accepted must be true or false")
    sources = [str(s) for s in (f.get("source") or ["lead-review"])]
    bad = [s for s in sources if s not in SOURCES]
    if bad:
        p.append(f"--source {bad[0]!r} is not one of {', '.join(SOURCES)}")
    nums = {k: _num(f.get(k), k, p) for k in ("timebox_minutes", "minutes", "tokens", "cost")}
    prop = _num(f.get("propensity"), "propensity", p)
    if prop is not None and not 0 < prop <= 1:
        p.append("--propensity must be in (0, 1]")
    at = str(f.get("at") or c.now_iso())
    if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?Z$", at):
        p.append("--at must be an ISO time like 2026-11-30T14:05:00Z")
    if p:
        return None, p
    from . import ledger
    cfg = models_cfg if models_cfg is not None else c.read_json(c.BRAIN_ROOT / "memory" / "models.json", {}) or {}
    alias = ledger._alias(model, cfg) if model.startswith("claude-") else model
    model_id = str(f.get("model_id") or (model if model.startswith("claude-") else ""))
    rec = {"kind": "outcome", "session": sid, "at": at if at.count(":") == 2 else at[:-1] + ":00Z",
           "task_class": cls, "family": family, "tier": tier, "risk": risk,
           "model": alias, "effort": effort, "has_check": bool(f.get("check")),
           "passed": bool(accepted), "first_pass": bool(accepted) and returned == 0, "rework": returned,
           "item": item_hash(label, project), "recorded_by": "lead", "source": sources,
           "explored": bool(f.get("explored")), "propensity": prop if prop is not None else 1.0}
    if model_id:
        rec["model_id"] = model_id
    if nums["timebox_minutes"] is not None:
        rec["est_minutes"] = nums["timebox_minutes"]
    if nums["minutes"] is not None:
        rec["minutes"] = nums["minutes"]
    if nums["tokens"] is not None:
        rec["tokens"] = nums["tokens"]
    if nums["cost"] is not None:
        rec["cost"] = round(nums["cost"], 6)
    if not any(nums[k] is not None for k in ("tokens", "cost")):
        rec["usage"] = "unknown"
    rec["evidence"] = [f"lead:{'accepted' if accepted else 'rejected'} after {returned} return(s)"]
    return learn.with_id(rec), []


def _all_inbox_ids(root: Path, sid: str) -> tuple[set[str], set[str]]:
    """(ids in consolidated files, ids in pending files) of this session."""
    consumed = learn.consumed_inbox(root)
    done, pending = set(), set()
    for f in learn._session_files(root, sid):
        rel = f.relative_to(root).as_posix()
        ids = {str(r.get("id")) for r in c.read_jsonl(f) if r.get("session") == sid}
        (done if rel in consumed else pending).update(ids)
    return done, pending


def record(rec: dict, brain_root: Path | None = None) -> tuple[str, str]:
    """Write one outcome into the inbox under its session. Returns (status,
    path): 'added', 'replaced' (the same item recorded again before
    consolidation: the new account wins) or 'kept' (already consolidated:
    counting twice is worse than a late correction)."""
    root = Path(brain_root or c.BRAIN_ROOT)
    sid = rec["session"]
    done, pending = _all_inbox_ids(root, sid)
    if rec["id"] in done:
        return "kept", ""
    path = learn._writable_session_file(root, sid)
    rows = c.read_jsonl(path)
    keep = [r for r in rows if r.get("id") != rec["id"]]
    c.write_jsonl(path, keep + [rec])
    return ("replaced" if len(keep) != len(rows) else "added"), str(path)


# ---------------------------------------------------------------- import-log
def run_record_outcomes(run: dict, family: str, task_class: str, models_cfg: dict, effort: str | None = None,
                        command_gates: set[str] | None = None) -> list[dict]:
    """Outcome records from one ``.brain/log/<day>-<session>.json`` run record:
    one per class (the record's own classes, else ``task_class``), judged
    only by the gate exit codes it holds; none when it holds no gate run. The
    model is the one that cost the most; effort only when given, because the
    run record does not hold it (an outcome without effort still feeds
    calibration, drift and gate flakiness, just not the model choice)."""
    from . import ledger
    gates = [g for g in run.get("gates") or [] if isinstance(g, dict) and isinstance(g.get("exit_code"), int)]
    sid = str(run.get("session") or "")
    if not gates or not SESSION_RE.match(sid):
        return []
    models = run.get("models") if isinstance(run.get("models"), dict) else {}
    main = max(sorted(models), key=lambda m: float((models[m] or {}).get("cost") or 0.0)) if models else ""
    first: dict[str, dict] = {}
    last: dict[str, dict] = {}
    for g in gates:
        first.setdefault(str(g.get("gate")), g)
        last[str(g.get("gate"))] = g
    reds = sum(1 for g in gates if g["exit_code"] != 0 and last[str(g.get("gate"))] is not g)
    classes = [x for x in run.get("classes") or [] if isinstance(x, str) and x] or [task_class]
    n = len(classes)
    m = models.get(main) or {}
    tot = run.get("totals") if isinstance(run.get("totals"), dict) else {}
    has_check = any(g in (command_gates if command_gates is not None else last) for g in last)
    out = []
    for cls in classes:
        rec = {"kind": "outcome", "session": sid, "at": str(run.get("at") or ""), "task_class": cls, "family": family,
               "tier": run.get("tier") if isinstance(run.get("tier"), int) else None, "risk": "standard",
               "model": ledger._alias(main, models_cfg) if main else "", "model_id": main,
               "has_check": has_check, "passed": all(g["exit_code"] == 0 for g in last.values()),
               "first_pass": all(g["exit_code"] == 0 for g in first.values()), "rework": reds,
               "recorded_by": "import-log", "source": ["run-record", "gate-log"],
               "gate_runs": [{"gate": str(g.get("gate")), "exit": g["exit_code"]} for g in gates],
               "evidence": [f"gate:{k} exit {v['exit_code']}" for k, v in first.items()]}
        if effort:
            rec["effort"] = effort
        if run.get("usage") != "unknown":
            tok = sum(int(m.get(k) or 0) for k in ("in", "cache_write", "cache_read", "out"))
            if tok:
                rec["tokens"] = tok // n
            if isinstance(m.get("cost"), (int, float)):
                rec["cost"] = round(float(m["cost"]) / n, 6)
            if isinstance(tot.get("cost"), (int, float)):
                rec["cost_all"] = round(float(tot["cost"]) / n, 6)
            if isinstance(run.get("wall_minutes"), (int, float)):
                rec["minutes"] = round(float(run["wall_minutes"]) / n, 1)
        out.append(learn.with_id(rec))
    return out


def _sessions_with_outcomes(root: Path) -> set[str]:
    return {str(r.get("session")) for f in sorted((root / c.INBOX_DIR).glob("*.jsonl"))
            for r in c.read_jsonl(f) if r.get("kind") == "outcome"}


def import_log(project: Path, brain_root: Path | None = None, task_class: str = "", effort: str | None = None,
               since: str = "", dry_run: bool = False) -> dict:
    """Outcome records for every run record in the project's ``.brain/log``
    that holds gate runs and whose session has no outcome in the brain yet."""
    root = Path(brain_root or c.BRAIN_ROOT)
    m = c.load_manifest(project)
    family = str(m.get("family") or "unknown")
    task_class = task_class or f"{family}.feature"
    cfg = c.read_json(root / "memory" / "models.json", {}) or {}
    cmd_gates = {str(g.get("id")) for g in m.get("gates", []) or [] if isinstance(g, dict) and g.get("kind") == "command"}
    # Gates once defined and later renamed still ran a real command: any gate
    # row with a command string counts as a verifying check.
    for row in c.read_jsonl(Path(project) / ".brain" / "log" / "gates.jsonl"):
        if str(row.get("command") or "").strip():
            cmd_gates.add(str(row.get("gate")))
    have = _sessions_with_outcomes(root)
    added, skipped, records = 0, [], []
    for f in sorted((Path(project) / ".brain" / "log").glob("*.json")):
        run = c.read_json(f, None)
        if not isinstance(run, dict) or "session" not in run or "gates" not in run:
            continue
        if since and str(run.get("at", "")) < since:
            continue
        if str(run["session"]) in have:
            skipped.append(f"{f.name}: session already has an outcome in the brain")
            continue
        recs = run_record_outcomes(run, family, task_class, cfg, effort, cmd_gates)
        if not recs:
            continue
        records += recs
    if not dry_run:
        for rec in records:
            status, _ = record(rec, root)
            added += status in ("added", "replaced")
    return {"records": records, "added": added, "skipped": skipped}


# ---------------------------------------------------------------- cli
# ---------------------------------------------------------------- import-trials
# Trials run on Sonnet unless a designed model comparison says otherwise; a
# trial on another model gets its own arm label (modes·opus) so models never
# pool on the variant scoreboard. (Imported before 5 Dec 03:40 UTC: e10opus.)
TRIAL_BASE_MODEL = "sonnet"


def trial_arm(r: dict) -> str:
    arm, model = str(r["arm"]), str(r.get("model") or "")
    return arm if not model or TRIAL_BASE_MODEL in model else f"{arm}·{model}"


def trial_records(rows: list[dict], tasks: dict, run: str, current_arms=("full",), rev: str = "",
                  teach_router: bool = False) -> list[dict]:
    """Learning records from paired experiment trials (evals/run_whole.py rows).

    Every graded trial becomes a ``trial`` record (which brain variant did how
    well on which kind of work). Only with ``teach_router`` do trials of the
    current brain also become ``outcome`` records for the model and effort
    router, and that is meant for designed model comparisons (both models on
    the same tasks): the router pools evidence across classes, so twelve easy
    Sonnet passes on quick chats were enough to flip its choice for feature
    work to Sonnet "proven cheaper" with no Sonnet feature run at all (found
    on a throwaway copy, 5 Dec). Infrastructure errors and rows marked
    ``excluded`` are skipped, never counted as failures."""
    out = []
    for r in rows:
        # The brain version a trial ran (its row's own, else the importer's --rev): the learner keeps
        # versions apart, so a fixed bug does not keep counting against the brain that fixed it.
        brev = str(r.get("brain_rev") or rev or "")
        if r.get("infra_error") or r.get("passed") is None or r.get("excluded"):
            continue  # an 'excluded' row (task or grader defect, with its reason) teaches nothing
        t = tasks.get(str(r.get("task")), {})
        cls = str(t.get("task_class") or "")
        fam = str(t.get("family") or "")
        if cls and "." not in cls:
            cls = f"{fam}.{cls}" if fam else cls
        cls = cls or f"{fam or 'software'}.general"
        sid = f"trial-{run}"
        at = str(r.get("at") or c.now_iso())[:19].rstrip("Z") + "Z"
        base = {"session": sid, "at": at,
                "task_class": cls, "family": fam or cls.split(".")[0], "passed": bool(r["passed"])}
        trial = dict(base, kind="trial", task=str(r["task"]), arm=trial_arm(r) + (f"@{brev}" if brev else ""), trial=int(r.get("trial") or 1),
                     model=str(r.get("model") or ""), effort=str(r.get("effort") or ""), tokens=r.get("tokens"),
                     cost=r.get("cost_usd"), turns=r.get("turns"), false_done=r.get("false_done"), run=run,
                     evidence=[f"run:{run}:{r['task']}:{r['arm']}:{r.get('trial')}"])
        out.append(learn.with_id(trial))
        if teach_router and str(r["arm"]) in current_arms and not brev and r.get("model") and r.get("effort") in EFFORTS:
            oc = dict(base, kind="outcome", tier=int(t.get("tier") or 2), risk="standard", model=str(r["model"]),
                      effort=str(r["effort"]), has_check=True, first_pass=bool(r["passed"]), rework=0,
                      item=item_hash(f"{run}:{r['task']}:{r.get('trial')}", None), recorded_by="trial",
                      source=["gate-log"], explored=False, propensity=1.0, tokens=r.get("tokens"),
                      cost=round(float(r.get("cost_usd") or 0.0), 6),
                      evidence=[f"trial:{run}:{r['task']}:{r.get('trial')}"])
            out.append(learn.with_id(oc))
    return out


def import_trials(paths: list[Path], brain_root: Path | None = None, dry_run: bool = False, rev: str = "",
                  teach_router: bool = False) -> dict:
    root = Path(brain_root or c.BRAIN_ROOT)
    tasks = {}
    for f in sorted((root / "evals" / "tasks").glob("*.json")):
        t = c.read_json(f)  # only class, family and tier are read: no full validation needed
        if isinstance(t, dict) and t.get("id"):
            tasks[str(t["id"])] = t
    recs, counts = [], {"added": 0, "replaced": 0, "kept": 0}
    for p in paths:
        rows = c.read_jsonl(Path(p))
        recs += trial_records(rows, tasks, Path(p).stem, rev=rev, teach_router=teach_router)
    if not dry_run:
        for rec in recs:
            status, _ = record(rec, root)
            counts[status] = counts.get(status, 0) + 1
    return {"records": recs, **counts}


def cmd_import_trials(args) -> int:
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    paths = [Path(p) for p in args.files]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        print("no such run file: " + ", ".join(missing))
        return 1
    r = import_trials(paths, root, args.dry_run, getattr(args, "rev", "") or "", bool(getattr(args, "teach_router", False)))
    kinds = {}
    for rec in r["records"]:
        kinds[rec["kind"]] = kinds.get(rec["kind"], 0) + 1
    verb = "would record" if args.dry_run else "recorded"
    print(f"import-trials: {verb} " + ", ".join(f"{n} {k} record(s)" for k, n in sorted(kinds.items()))
          + ("" if args.dry_run else f" ({r['added']} new, {r['replaced']} replaced, {r['kept']} already consolidated)"))
    return 0


def _project(args, root: Path) -> Path | None:
    proj = c.resolve_project(getattr(args, "project", None), root)
    return proj if proj is not None and c.is_managed(proj) else None


def cmd_outcome(args) -> int:
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    project = _project(args, root)
    rows: list[dict] = []
    if args.from_file:
        for n, r in enumerate(c.read_jsonl(args.from_file), 1):
            r = dict(r)
            r.setdefault("_line", n)
            rows.append(r)
    else:
        f = {"session": args.session, "item": args.item, "task_class": args.cls, "family": args.family,
             "model": args.model, "effort": args.effort, "risk": args.risk, "tier": args.tier,
             "check": args.check, "accepted": not args.rejected, "returned": args.returned,
             "timebox_minutes": args.timebox, "minutes": args.minutes, "tokens": args.tokens, "cost": args.cost,
             "explored": args.explored, "propensity": args.propensity, "at": args.at,
             "source": args.source or None}
        if args.session_json:
            got = from_session_json(c.read_json(args.session_json, {}))
            for k in ("session", "model_id", "effort", "tokens", "cost"):
                if f.get(k) in (None, "") and got.get(k) is not None:
                    f[k] = got[k]
            if not f.get("model") and got.get("model_id"):
                f["model"] = got["model_id"]
        rows.append(f)
    if project is None:
        print("note: no managed project attached, so item labels are hashed without a project salt")
    family = str(c.load_manifest(project).get("family") or "") if project else ""
    ok, bad = 0, 0
    for r in rows:
        if family and not r.get("family") and str(r.get("task_class", "")).split(".")[0] != family:
            r["family"] = family
        rec, problems = build(r, project)
        where = f"line {r['_line']}: " if "_line" in r else ""
        if problems:
            bad += 1
            if bad <= 8:  # I-04: a long file's refusals are counted, not all printed
                print(f"{where}outcome refused: " + "; ".join(problems[:3]))
            continue
        status, path = record(rec, root)
        ok += status != "kept"
        if not args.from_file:
            y = "first time" if rec["first_pass"] else f"after {rec['rework']} return(s)" if rec["passed"] else "rejected"
            print(f"outcome {status}: {rec['task_class']} on {rec['model']}/{rec['effort']}, {y}"
                  + (f" ({Path(path).name}); it counts at the next consolidation" if path else " (already consolidated)"))
    if args.from_file:
        print(f"{ok} outcome(s) recorded, {bad} refused, {len(rows) - ok - bad} already consolidated; "
              "they count at the next consolidation")
    return 1 if bad and not ok else 0


def cmd_import_log(args) -> int:
    root = Path(getattr(args, "brain_root", None) or c.BRAIN_ROOT)
    project = _project(args, root)
    if project is None:
        print("import-log needs a managed project (--project)")
        return 1
    if args.effort and args.effort not in EFFORTS:
        print(f"--effort must be one of {', '.join(EFFORTS)}")
        return 2
    r = import_log(project, root, args.cls or "", args.effort, args.since or "", args.dry_run)
    verb = "would add" if args.dry_run else "added"
    print(f"import-log: {verb} {len(r['records']) if args.dry_run else r['added']} outcome(s) from run records with gate runs; "
          f"{len(r['skipped'])} session(s) already had outcomes")
    for rec in r["records"][:8]:
        print(f"  {rec['session'][:12]} {rec['task_class']} {rec.get('model')}/{rec.get('effort', '?')}: "
              f"{'passed' if rec['passed'] else 'red'}{'' if rec['first_pass'] else ' after ' + str(rec['rework']) + ' red run(s)'}")
    return 0


def add_parsers(s) -> None:
    o = s.add_parser("outcome", help="record the outcome of one accepted (or rejected) item another session built")
    o.add_argument("--session", help="the builder's session id (or from --session-json)")
    o.add_argument("--item", help="the item's name; only a salted hash is kept")
    o.add_argument("--class", dest="cls", help="task class, e.g. software.bugfix")
    o.add_argument("--family", help="default: the class's first word")
    o.add_argument("--model", help="opus, sonnet, haiku, fable or a model id")
    o.add_argument("--effort", choices=EFFORTS)
    o.add_argument("--risk", default="standard", choices=RISKS)
    o.add_argument("--tier", type=int, choices=(0, 1, 2, 3), default=2)
    o.add_argument("--check", action="store_true", help="the lead accepted it on a runnable check it ran")
    o.add_argument("--rejected", action="store_true", help="the item was dropped, not accepted")
    o.add_argument("--returned", type=int, default=0, help="times the item was sent back before it was accepted")
    o.add_argument("--timebox", type=float, help="the item's time-box in minutes")
    o.add_argument("--minutes", type=float, help="minutes it actually took")
    o.add_argument("--tokens", type=int, help="tokens the builder used on it, if known")
    o.add_argument("--cost", type=float, help="list-price dollars, if known")
    o.add_argument("--explored", action="store_true", help="the model/effort came from an exploration draw")
    o.add_argument("--propensity", type=float, help="the draw's propensity printed by route or hire")
    o.add_argument("--at", help="when it was accepted (ISO, UTC); default now")
    o.add_argument("--source", action="append", choices=SOURCES, help="kind of evidence (repeatable)")
    o.add_argument("--session-json", help="a saved get_session result: fills session, model id, effort and usage")
    o.add_argument("--from-file", help="JSONL of items (same field names as build()); for a backfill")
    c.add_project_arg(o)
    o.set_defaults(func=cmd_outcome)

    i = s.add_parser("import-log", help="outcomes from run records with gate runs in the project's .brain/log")
    i.add_argument("--class", dest="cls", help="class for records that name none (default <family>.feature)")
    i.add_argument("--effort", help="effort those sessions ran at, if known (not in run records)")
    i.add_argument("--since", help="only run records at or after this ISO date")
    i.add_argument("--dry-run", action="store_true")
    c.add_project_arg(i)
    i.set_defaults(func=cmd_import_log)

    t = s.add_parser("import-trials", help="learning records from paired experiment trials (evals/runs/*.jsonl)")
    t.add_argument("files", nargs="+")
    t.add_argument("--dry-run", action="store_true")
    t.add_argument("--rev", default="", help="label for the brain version these trials ran, when the rows carry none "
                   "(e.g. pre-folder-fix); such trials teach the variant table only, not the model router")
    t.add_argument("--teach-router", action="store_true",
                   help="also feed the model router; only for designed model comparisons (each task run on both models)")
    t.set_defaults(func=cmd_import_trials)
