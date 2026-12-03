"""The merge lane as a script: `brain stream train`, `land` and `culprit`.

Why: on the brain's first large project every chat was busy for 33 hours and
no build reached the owner. Accepted work queued at the one place where a
chat merged it by hand and then ran a two-hour gate. The research
(`docs/review/2026-12-03-merge-lane.md`) found the same in every team of
coding agents that wrote it up: the queue forms wherever one actor merges by
hand, and what works is a script that merges on a clean copy, runs the gates,
sends the failing change back to its author and lands the rest.

So a merge round is a command, not a chat's judgment:

- it takes every stream's newest accepted commit (and the patches the lead
  approved), merges them one by one on a clean copy, and holds back whatever
  conflicts, is on hold, or changed files outside its paths;
- it runs the gates there, cheapest first, stopping at the first red one;
- on red it finds the item that breaks the gate by testing the merges it
  already made (a binary search), sends that item back with the failing lines
  and tries the rest again;
- a green round moves the branch of the chat that ran it. When that branch is
  the integration branch the round has landed; when it is a coordinator's own
  branch the lead lands it with one command (`brain stream land`).

Every branch keeps one writer. Decisions stay with the lead: a hold, a yes to
a patch, a release. Nothing here resolves a conflict or edits a file.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import common as c
from . import gate
from . import streams as st

MAX_RUNS = 8  # gate runs one round may spend, the search for a failing item included
ROUND_REF = "refs/brain/round"


def sh(cwd: Path, *args: str, timeout: int = 900) -> tuple[int, str, str]:
    try:
        r = subprocess.run(["git", "-C", str(cwd), "-c", "core.quotepath=off", *args],
                           capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as e:
        return 1, "", str(e)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def head(cwd: Path) -> str:
    return sh(cwd, "rev-parse", "HEAD")[1]


def current_branch(project: Path) -> str:
    return sh(project, "rev-parse", "--abbrev-ref", "HEAD")[1]


def tracked_changes(project: Path) -> list[str]:
    """Tracked files that differ from HEAD, staged or not."""
    code, out, _ = sh(project, "diff", "--name-only", "HEAD")
    return [l.strip() for l in out.splitlines() if l.strip()] if code == 0 else []


def settle_records(project: Path) -> list[str]:
    """Commit the record files a round would trip over (the board, the state:
    files every command rewrites) and return the product files still
    uncommitted. A round moves this branch, so it starts from a clean one."""
    # New record files too (run output is ignored): a gate run writes its timings, the board writes itself,
    # and another chat may have committed its own copy of either.
    code, out, _ = sh(project, "ls-files", "--others", "--exclude-standard", "--", ".brain", *st.BOOKKEEPING_FILES)
    fresh = [f.strip() for f in out.splitlines() if f.strip() and st.is_bookkeeping(f.strip())] if code == 0 else []
    for i in range(0, len(fresh), 200):
        sh(project, "add", "--", *fresh[i:i + 200])
    books = [f for f in tracked_changes(project) if st.is_bookkeeping(f)]
    if books:
        sh(project, "add", "--", *books)
        sh(project, "commit", "-q", "-m", "Records before the merge round", "--", *books)
    return [f for f in tracked_changes(project) if not st.is_bookkeeping(f)]


def minutes(seconds: float) -> str:
    return f"{seconds:.0f}s" if seconds < 90 else f"{seconds / 60:.0f}m"


# ---------------------------------------------------------------- which gates
def lane_gates(project: Path, asked: list[str] | None) -> tuple[list[str], str]:
    """The gates a round must pass, in the manifest's order, or an error line.
    `lane.gates` in .brain/project.json names them (a short gate for every
    round, the long one before a release); without it a round runs them all."""
    m = c.load_manifest(project)
    have = [g.get("id") for g in m.get("gates", []) if g.get("kind") == "command" and (g.get("command") or "").strip()]
    lane = m.get("lane") if isinstance(m.get("lane"), dict) else {}
    want = list(asked or lane.get("gates") or have)
    unknown = [w for w in want if w not in have]
    if unknown:
        return [], f"no command gate named {', '.join(unknown)} in .brain/project.json (there: {', '.join(have) or 'none'})"
    if not want:
        return [], "no command gate is defined in .brain/project.json: a merge round without a gate proves nothing"
    return [h for h in have if h in want], ""


def lane_retry(project: Path) -> int:
    lane = c.load_manifest(project).get("lane")
    n = lane.get("retry", 0) if isinstance(lane, dict) else 0
    return n if isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= 3 else 0


# ---------------------------------------------------------------- what a round takes
def select(project: Path, data: dict, specs: list[str], allow_outside: bool, me: str) -> tuple[list[dict], list[dict]]:
    """(take, held). ``specs`` narrows the round: a stream id, `ID@commit`
    (the lead names the commit itself), or any commit or branch."""
    views = {v["id"]: v for v in data["streams"]}
    named: dict[str, str] = {}
    raw: list[str] = []
    for spec in specs:
        sid, _, at = spec.partition("@")
        if sid in views:
            named[sid] = at
        else:
            raw.append(spec)
    last = data.get("round") or {}
    sent_back = {e.get("id"): e for e in last.get("ejected", []) or []}
    take, held = [], []
    for v in data["streams"]:
        sid = v["id"]
        if v["role"] == "coordinator" or sid == me or (specs and sid not in named):
            continue
        if not v["found"]:
            if sid in named:
                held.append({"id": sid, "of": "", "why": f"branch {v['branch']} is not here"})
            continue
        if v["role"] == "lead":
            if not v["ahead"]:
                continue
            item = {"id": sid, "commit": st.tip_commit(project, v["ref"]), "n": v["ahead"], "subject": "the lead's own commits",
                    "time": 0, "kind": "lead"}
        else:
            at = named.get(sid, "")
            if at:
                commit = st.tip_commit(project, at)
                if not commit or sh(project, "merge-base", "--is-ancestor", commit, v["ref"])[0] != 0:
                    held.append({"id": sid, "of": "", "why": f"{at} is not a commit on {v['branch']}"})
                    continue
                item = {"id": sid, "commit": commit, "n": 1, "subject": sh(project, "log", "-1", "--format=%s", commit)[1],
                        "time": 0, "kind": "stream"}
            elif v["waiting"]:
                w = v["waiting"][-1]
                item = {"id": sid, "commit": st.tip_commit(project, w["hash"]), "n": len(v["waiting"]), "subject": w["subject"],
                        "time": v["waiting"][0]["time"], "kind": "stream"}
            else:
                if sid in named:
                    held.append({"id": sid, "of": "", "why": "no accepted commit waits on its branch"})
                continue
        if item["commit"] and sh(project, "merge-base", "--is-ancestor", item["commit"], "HEAD")[0] == 0:
            continue  # already on this branch: an earlier round the lead has not landed yet
        why = ""
        if v.get("hold"):
            why = f"held by the lead: {v['hold']}"
        elif v["outside"] and not allow_outside:
            why = (f"it changed {v['outside'][0]}" + (f" and {len(v['outside']) - 1} more" if len(v["outside"]) > 1 else "")
                   + (" which a stream owns" if v["role"] == "lead" else " outside its paths")
                   + ": that goes to the lead as a patch, or the lead moves ownership (or takes it with --allow-outside)")
        elif v["overlap"] and not allow_outside:
            other, files = next(iter(v["overlap"].items()))
            why = f"it and {other} both change {files[0]}: the lead names one owner first"
        elif sid in sent_back and sent_back[sid].get("of") == item["commit"] and sid not in named:
            why = f"round {last.get('n')} sent this same commit back ({c.clip(sent_back[sid].get('why', ''), 80)}); a new accepted commit puts it in again"
        if why:
            held.append({"id": sid, "of": item["commit"], "why": why})
        else:
            take.append(item)
    for spec in raw:
        commit = st.tip_commit(project, spec) or st.tip_commit(project, f"origin/{spec}")
        if not commit:
            held.append({"id": spec, "of": "", "why": "neither an open stream nor a commit or branch in this repository"})
        else:
            take.append({"id": c.clip(spec, 40), "commit": commit, "n": 1, "subject": sh(project, "log", "-1", "--format=%s", commit)[1],
                         "time": 0, "kind": "commit"})
    take.sort(key=lambda t: (t["kind"] != "lead", t["time"]))
    return take, held


# ---------------------------------------------------------------- building a candidate
def build(project: Path, start: str, pre: tuple[str, str] | None, patches: list[str], items: list[dict]) -> dict:
    """Merge the round on a clean copy of ``start``: first ``pre`` (ref, name:
    the integration branch, when the round is built on a coordinator's
    branch), then each approved patch, then each item. Whatever does not
    apply or merge is held and left out. The commits stay; the copy goes."""
    out = {"steps": [], "held": [], "error": "", "base": "", "tip": ""}
    tmp = Path(tempfile.mkdtemp(prefix="brain-round-"))
    w = tmp / "w"
    code, _, err = sh(project, "worktree", "add", "--detach", str(w), start)
    if code:
        shutil.rmtree(tmp, ignore_errors=True)
        out["error"] = "could not make a clean copy: " + c.clip(err, 160)
        return out
    try:
        if pre:
            code, _, err = sh(w, "merge", "--no-edit", "-m", f"Round: merge {pre[1]}", pre[0])
            if code:
                files = sh(w, "diff", "--name-only", "--diff-filter=U")[1].splitlines()
                out["error"] = (f"this branch does not merge with {pre[1]}: " +
                                (f"conflict in {', '.join(files[:3])}" if files else c.clip(err, 140)))
                return out
        out["base"] = head(w)
        for name in patches:
            f = w / st.PATCHES / "approved" / name
            code, o, e = sh(w, "apply", "--check", "--3way", "--index", str(f))
            said = (e + "\n" + o).strip()
            if code or "with conflicts" in said:
                first = next((l for l in said.splitlines() if l.strip()), "git apply failed")
                out["held"].append({"id": name, "of": name, "kind": "patch",
                                    "why": f"the approved patch does not apply: {c.clip(first, 120)}; its stream merges the integration branch and sends it again"})
                continue
            sh(w, "apply", "--3way", "--index", str(f))
            (w / st.PATCHES / "applied").mkdir(parents=True, exist_ok=True)
            sh(w, "mv", "-f", f"{st.PATCHES}/approved/{name}", f"{st.PATCHES}/applied/{name}")
            code, _, err = sh(w, "commit", "-q", "-m", f"Round: patch {name}")
            if code:
                sh(w, "reset", "--hard", "HEAD")
                out["held"].append({"id": name, "of": name, "kind": "patch", "why": "could not commit the patch: " + c.clip(err, 120)})
                continue
            out["steps"].append({"id": name, "kind": "patch", "of": name, "n": 1, "subject": name, "commit": head(w)})
        for it in items:
            before = head(w)
            code, _, err = sh(w, "merge", "--no-ff", "--no-edit", "-m", f"Round: merge {it['id']} at {it['commit'][:7]}", it["commit"])
            if code:
                files = sh(w, "diff", "--name-only", "--diff-filter=U")[1].splitlines()
                sh(w, "merge", "--abort")
                sh(w, "reset", "--hard", before)
                out["held"].append({"id": it["id"], "of": it["commit"], "kind": it["kind"],
                                    "why": "it does not merge with the round: " +
                                           (f"conflict in {', '.join(files[:3])}" + (f" and {len(files) - 3} more" if len(files) > 3 else "")
                                            if files else c.clip(err, 140)) + "; its chat merges the integration branch and commits again"})
                continue
            after = head(w)
            if after != before:
                out["steps"].append({"id": it["id"], "kind": it["kind"], "of": it["commit"], "n": it["n"],
                                     "subject": it["subject"], "commit": after})
        out["tip"] = head(w)
        return out
    finally:
        subprocess.run(["git", "-C", str(project), "worktree", "remove", "--force", str(w)], capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
        subprocess.run(["git", "-C", str(project), "worktree", "prune"], capture_output=True)


# ---------------------------------------------------------------- gating a candidate
def is_red(rec: dict) -> bool:
    """A declared environment-only failure is the work's pass here, as it is
    for learning; a release still needs a real exit 0."""
    return rec.get("exit") not in (0, None) and not rec.get("env_only")


def why_red(rec: dict) -> str:
    tests = rec.get("failed_tests") or []
    shown = [l.strip() for l in (rec.get("_digest") or {}).get("shown", []) if gate.ERROR_RE.search(l)]
    first = "; ".join(tests[:3]) if tests else "; ".join(shown[:2])
    if rec.get("exit") == 124:
        return f"gate {rec['gate']} timed out after {minutes(rec.get('seconds', 0))}"
    return f"gate {rec['gate']} fails (exit {rec.get('exit')})" + (f": {c.clip(first, 150)}" if first else "")


def gate_at(project: Path, commit: str, ids: list[str], record_to: Path, retry: int = 0, say=print) -> dict:
    """Run the gates on a clean copy of ``commit``, stopping at the first red
    one. With ``retry`` a red gate (not a timeout) runs once more before it
    counts: a gate that then passes is noted as flaky, never hidden."""
    final: dict[str, dict] = {}
    flaky: list[str] = []
    todo = list(ids)
    while todo:
        _, results, info = gate.run_on_clean_copy(project, commit, ids=todo, fail_fast=True, record_to=record_to)
        if info.get("error"):
            return {"ok": False, "error": info["error"], "results": [], "red": None, "flaky": flaky}
        retried = None
        for rec in results:
            if rec.get("exit") is None:
                continue
            again = rec["gate"] in final and is_red(final[rec["gate"]])
            final[rec["gate"]] = rec
            if is_red(rec):
                say(f"  {why_red(rec)} · log {rec.get('log')}")
                if retry > 0 and rec.get("exit") != 124 and not again:
                    retry -= 1
                    retried = rec["gate"]
                    say(f"  running gate {rec['gate']} once more (lane.retry) before it counts")
                break
            if again:
                flaky.append(rec["gate"])
                say(f"  gate {rec['gate']} passed on the second run: flaky, noted")
            say(f"  gate {rec['gate']}: green in {minutes(rec.get('seconds', 0))}" + (" (only declared environment failures)" if rec.get("env_only") else ""))
        if retried:
            todo = todo[todo.index(retried):]
            continue
        break
    red = next((r for r in final.values() if is_red(r)), None)
    ok = red is None and all(i in final for i in ids)
    return {"ok": ok, "error": "" if ok or red else "a gate did not run", "results": list(final.values()), "red": red, "flaky": flaky}


def first_red(project: Path, commits: list[str], gid: str, record_to: Path, budget: list[int], say=print) -> int | None:
    """Index of the first commit in ``commits`` (each one more merge than the
    last; the final one is known red) on which gate ``gid`` fails, or None
    when the budget of gate runs ends first."""
    lo, hi = 0, len(commits) - 1
    while lo < hi:
        if budget[0] <= 0:
            return None
        mid = (lo + hi) // 2
        budget[0] -= 1
        say(f"  testing the first {mid + 1} of {len(commits)} merges with gate {gid}")
        g = gate_at(project, commits[mid], [gid], record_to, say=lambda *_: None)
        if g.get("error") and not g.get("red"):
            return None
        if g["ok"]:
            lo = mid + 1
        else:
            hi = mid
    return hi


# ---------------------------------------------------------------- the round
def gate_row(rec: dict) -> dict:
    keep = ("gate", "kind", "at", "session", "commit", "exit", "seconds", "command", "log", "env_only", "env_failures", "failed_tests")
    return {k: rec[k] for k in keep if k in rec}


def advance(project: Path, tip: str, start: str, message: str) -> tuple[bool, str]:
    """Bring a green round into this checkout: a fast-forward, or a merge
    when this branch moved meanwhile (the gate runs themselves write
    records). Never forced; on failure the round is kept under a ref and
    nothing here changes."""
    settle_records(project)
    moved = "" if gate.same_work(project, start, head(project)) else \
        "this branch changed product files while the round ran, so the round's gates do not cover the result: run them here before a release"
    if sh(project, "merge", "--ff-only", tip)[0] == 0:
        return True, moved
    code, _, err = sh(project, "merge", "--no-edit", "-m", message, tip)
    if code == 0:
        return True, moved
    sh(project, "merge", "--abort")
    sh(project, "update-ref", ROUND_REF, tip)
    return False, (f"the green round could not be brought into this checkout ({c.clip(err, 120)}); it is kept as {ROUND_REF} "
                   f"({tip[:7]}): commit your changes, then `git merge {tip[:7]}`")


def write_round(project: Path, record: dict, gate_rows: list[dict], message: str) -> str:
    """Write the round's record and its gate rows, and commit only those."""
    c.write_json(Path(project) / st.TRAIN_FILE, record)
    for row in gate_rows:
        c.append_jsonl(gate.gates_path(project), row)
    c.append_jsonl(Path(project) / ".brain" / "log" / "rounds.jsonl",
                   {k: record.get(k) for k in ("n", "at", "by", "session", "base", "commit", "green", "runs")}
                   | {"taken": [t["id"] for t in record.get("taken", [])], "ejected": [e["id"] for e in record.get("ejected", [])],
                      "held": [h["id"] for h in record.get("held", [])]})
    paths = [st.TRAIN_FILE, ".brain/log/gates.jsonl", ".brain/log/rounds.jsonl"]
    sh(project, "add", "-f", "--", *paths)
    code, _, err = sh(project, "commit", "-q", "-m", message, "--", *paths)
    return "" if code == 0 else "the round's record is written but not committed: " + c.clip(err, 120)


def push_branch(project: Path, branch: str) -> str:
    from .state import release_branch_block
    blocked = release_branch_block(project, branch)
    if blocked:
        return "not pushed: " + blocked
    code, _, err = sh(project, "push", "-q", "-u", "origin", branch, timeout=300)
    if code:
        more = " Another chat pushed this branch first: fetch it, merge, and run the round again." if "rejected" in err or "fetch first" in err else ""
        return "PUSH FAILED: " + c.clip(err, 140) + more
    return f"pushed {branch}"


def cmd_train(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    with c.locked(Path(project) / st.TRAIN_FILE, wait=1.0):
        return _train(project, args)


def _train(project: Path, args) -> int:
    reg = st._registry(project)
    if reg is None:
        return 1
    integration = reg.get("integration", "")
    branch = current_branch(project)
    mine = next((s for s in st.open_streams(project) if s.get("branch") == branch), None)
    in_place = branch == integration
    if not in_place and not (mine and st.role_of(mine) == "coordinator"):
        print(f"refused: a merge round runs in the checkout of the integration branch ({integration}) or on the coordinator's branch; "
              f"this is {branch}. A builder's accepted commit is its place in the round.")
        return 1
    dirty = [f for f in tracked_changes(project) if not st.is_bookkeeping(f)] if args.dry_run else settle_records(project)
    if dirty and not args.dry_run:
        print(f"refused: {len(dirty)} uncommitted change(s) here (first: {dirty[0]}). The round moves this branch: commit first (`brain checkpoint`).")
        return 1
    ids, err = lane_gates(project, args.gate)
    if err:
        print("refused: " + err)
        return 1
    st.ensure_driver(project)
    data = st.board(project, fetch=not args.no_fetch)
    if not data.get("integration_found"):
        print(f"refused: the integration branch {integration} was not found here")
        return 1
    me = mine["id"] if mine else ""
    # The lead's own branch, when the integration branch is not the lead's:
    # records only (decisions, briefs, the registry) come in before anything
    # is chosen, so the round works from the lead's newest word.
    if in_place and not args.dry_run:
        lead = next((v for v in data["streams"] if v["role"] == "lead" and v["found"] and v["id"] != me), None)
        if lead and st.count(project, f"HEAD..{lead['ref']}") and not lead["changed"]:
            code, _, e = sh(project, "merge", "--no-edit", lead["ref"])
            if code:
                sh(project, "merge", "--abort")
                print(f"note: the lead's records on {lead['branch']} do not merge here ({c.clip(e, 100)}); the round goes on without them")
            else:
                print(f"merged the lead's records from {lead['branch']} (decisions, briefs, the registry)")
                data = st.board(project)
    take, held = select(project, data, list(args.items or []), args.allow_outside, me)
    patches = st.approved_patches(project) if in_place else st.approved_patches(project, data["integration_ref"])
    if args.max and len(take) > args.max:
        held += [{"id": t["id"], "of": t["commit"], "why": f"waits for the next round (--max {args.max})"} for t in take[args.max:]]
        take = take[:args.max]
    n = int((data.get("round") or {}).get("n", 0) or 0) + 1
    plan = ", ".join(f"{t['id']} ({t['n']})" for t in take) or "no stream"
    print(f"round {n} on {integration} ({data['tip']}): taking {plan}" + (f"; {len(patches)} approved patch(es)" if patches else "")
          + f"; gates {', '.join(ids)}")
    for h in held:
        print(f"  held {h['id']}: {h['why']}")
    if not take and not patches:
        print("nothing to land: no accepted work waits that a round can take")
        return 0
    if args.dry_run:
        print("dry run: nothing merged, no gate run")
        return 0

    pre = None if in_place else (data["integration_ref"], integration)
    record_to = Path(tempfile.mkdtemp(prefix="brain-round-log-")) / "gates.jsonl"
    budget = [args.max_runs if args.max_runs else MAX_RUNS]
    retry = lane_retry(project) if args.retry is None else max(0, min(3, args.retry))
    ejected, flaky, note, green, gates_done = [], [], "", None, []
    items, pats = list(take), list(patches)
    start = head(project)
    # What the lead compares its branch with when it lands: the integration commit the round was built on.
    int_base = start if in_place else st.tip_commit(project, data["integration_ref"])
    while items or pats:
        b = build(project, start, pre, pats, items)
        if b["error"]:
            print("stopped: " + b["error"])
            note = b["error"]
            break
        held += b["held"]
        steps = b["steps"]
        if not steps:
            print("nothing left to gate: every item was held or is already in")
            break
        if budget[0] <= 0:
            note = "the budget of gate runs for one round is spent; nothing more lands this round"
            print("stopped: " + note)
            break
        budget[0] -= 1
        print(f"gates on a clean copy of {b['tip'][:7]} ({len(steps)} merge(s)):")
        g = gate_at(project, b["tip"], ids, record_to, retry=retry)
        flaky += [f for f in g["flaky"] if f not in flaky]
        gates_done = g["results"]
        if g["ok"]:
            green = b
            break
        if g.get("error") and not g.get("red"):
            note = g["error"]
            print("stopped: " + note)
            break
        red = g["red"]
        if red.get("exit") == 124 or args.no_search:
            note = why_red(red) + (": a timeout names no item; run a smaller round (--max) or raise the gate's timeout" if red.get("exit") == 124 else "")
            print("stopped: " + note)
            break
        k = 0 if len(steps) == 1 else first_red(project, [s["commit"] for s in steps], red["gate"], record_to, budget)
        if k is None:
            note = f"{why_red(red)}; the budget of gate runs ended before the item that breaks it was found"
            print("stopped: " + note)
            break
        if k == 0:  # the first merge is red: is it that item, or was the branch red before the round?
            budget[0] -= 1
            base = gate_at(project, b["base"], [red["gate"]], record_to, say=lambda *_: None)
            if not base["ok"]:
                note = (f"{integration} itself fails gate {red['gate']} at {b['base'][:7]}, before any item of this round: "
                        "nothing can land until that is fixed (`brain stream culprit` finds the commit)")
                print("stopped: " + note)
                break
        bad = steps[k]
        reason = why_red(red)
        ejected.append({"id": bad["id"], "of": bad["of"], "kind": bad["kind"], "why": reason, "log": red.get("log", "")})
        print(f"  sent back {bad['id']}: {reason}")
        items = [i for i in items if i["id"] != bad["id"]]
        pats = [p for p in pats if p != bad["id"]]

    landed, moved_note = False, ""
    if green:
        landed, moved_note = advance(project, green["tip"], start,
                                     f"Land round {n}: " + ", ".join(f"{s['id']} ({s['n']})" for s in green["steps"]))
    if green and not landed:  # green, but not on this branch: nobody may land it from here yet
        note = moved_note
    taken = [{k: s[k] for k in ("id", "kind", "of", "n", "subject")} for s in green["steps"]] if green and landed else []
    prev = data.get("round") or {}
    if taken and not in_place and prev.get("green") and prev.get("commit") \
            and sh(project, "merge-base", "--is-ancestor", prev["commit"], green["tip"])[0] == 0 \
            and sh(project, "merge-base", "--is-ancestor", prev["commit"], data["integration_ref"])[0] != 0:
        # an earlier green round still waits on this branch: the lead lands both at once
        taken = [t for t in prev.get("taken", []) if t.get("id") not in {x["id"] for x in taken}] + taken
    record = {"n": n, "at": c.now_iso(), "by": me or "the lead", "session": c.session_id(), "integration": integration,
              "base": int_base, "commit": green["tip"] if green and landed else "", "green": bool(green and landed),
              "gates": [gate_row(r) for r in gates_done] if green and landed else [],
              "taken": taken,
              "held": [{k: h.get(k, "") for k in ("id", "of", "why")} for h in held],
              "ejected": ejected, "flaky": flaky, "runs": (args.max_runs or MAX_RUNS) - budget[0], "note": note}
    rows = c.read_jsonl(record_to)
    shutil.rmtree(record_to.parent, ignore_errors=True)
    what = ", ".join(f"{t['id']} ({t['n']})" for t in record["taken"]) or "nothing"
    msg = (f"Round {n}: {what} merged, gates green" if green and landed else f"Round {n}: nothing landed") + \
        (f"; sent back {', '.join(e['id'] for e in ejected)}" if ejected else "")
    problem = write_round(project, record, rows, msg)
    if green and landed:
        where = f"{integration} is now {green['tip'][:7]}" if in_place else \
            f"it waits on {branch} at {green['tip'][:7]}: the lead lands it with `brain stream land --push`"
        print(f"round {n} green: {what}; {where}")
    elif green:
        print(f"round {n} green on {green['tip'][:7]} but not landed: {moved_note}")
    else:
        print(f"round {n}: nothing landed" + (f" ({note})" if note else ""))
    if moved_note and landed:
        print("note: " + moved_note)
    if flaky:
        print(f"flaky: gate {', '.join(flaky)} failed once and passed on a second run; say so to whoever owns it")
    if problem:
        print(problem)
    if args.push:
        print(push_branch(project, branch))
    elif green and landed:
        print("not pushed: add --push, or the other chats cannot see it")
    return 0 if green and landed else 1


# ---------------------------------------------------------------- the lead lands a coordinator's round
def cmd_land(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    reg = st._registry(project)
    if reg is None:
        return 1
    integration = reg.get("integration", "")
    branch = current_branch(project)
    if branch != integration:
        print(f"refused: land a round in the checkout of the integration branch ({integration}); this is {branch}")
        return 1
    live = st.open_streams(project)
    src = next((s for s in live if s["id"] == args.source), None) if args.source else \
        next((s for s in live if st.role_of(s) == "coordinator"), None)
    if not src:
        print("no coordinator stream to land from" if not args.source else f"no open stream {args.source}")
        return 1
    if not args.no_fetch:
        sh(project, "fetch", "--quiet", "origin", f"+refs/heads/{src['branch']}:refs/remotes/origin/{src['branch']}", timeout=300)
    ref = st.resolve_ref(project, src["branch"])
    rnd = st.read_round(project, ref) if ref else {}
    if not rnd.get("n"):
        print(f"no merge round on {src['branch']} yet: {src['id']} runs `brain stream train --push`")
        return 1
    n, commit = rnd["n"], rnd.get("commit", "")
    if not rnd.get("green") or not commit:
        print(f"round {n} landed nothing" + (f": {rnd.get('note')}" if rnd.get("note") else ""))
        for e in rnd.get("ejected", []):
            print(f"  sent back {e['id']}: {e['why']}")
        return 1
    if sh(project, "merge-base", "--is-ancestor", commit, "HEAD")[0] == 0:
        print(f"round {n} is already in {integration}")
        return 0
    if sh(project, "merge-base", "--is-ancestor", commit, ref)[0] != 0 or not gate.same_work(project, commit, st.tip_commit(project, ref)):
        print(f"refused: {src['branch']} changed product files after round {n}'s gate ran; {src['id']} runs the round again")
        return 1
    dirty = settle_records(project)
    if dirty:
        print(f"refused: {len(dirty)} uncommitted change(s) here (first: {dirty[0]}): commit first (`brain checkpoint`)")
        return 1
    base = rnd.get("base", "")
    drift = [f for f in sh(project, "diff", "--name-only", base, "HEAD")[1].splitlines() if f.strip() and not st.is_bookkeeping(f)] if base else []
    if base and sh(project, "merge-base", "--is-ancestor", base, "HEAD")[0] != 0:
        drift = drift or ["(the round was built on a commit that is not in this branch)"]
    if drift and not args.anyway:
        print(f"refused: since round {n} was built, {integration} changed {len(drift)} product file(s) (first: {drift[0]}), so its gate does not cover "
              f"the result. Push this branch and have {src['id']} run the round again, or land with --anyway and gate here.")
        return 1
    st.ensure_driver(project)
    code, _, err = sh(project, "merge", "--no-edit", "-m", f"Land round {n} from {src['id']}", ref)
    if code:
        files = sh(project, "diff", "--name-only", "--diff-filter=U")[1].splitlines()
        sh(project, "merge", "--abort")
        print(f"not landed, nothing changed: round {n} does not merge here (" + (", ".join(files[:3]) if files else c.clip(err, 120)) + ")")
        return 1
    imported, skipped = [], []
    m = gate.manifest_at(project, commit)
    commands = {g.get("id"): g.get("command") for g in m.get("gates", []) if isinstance(g, dict)}
    for row in rnd.get("gates", []):
        if drift or row.get("commit") != commit or row.get("command") != commands.get(row.get("gate")):
            skipped.append(str(row.get("gate")))
            continue
        c.append_jsonl(gate.gates_path(project), dict(row, dirty=False, worktree=True, round=n, by=src["id"]))
        imported.append(str(row.get("gate")))
    c.append_jsonl(Path(project) / ".brain" / "log" / "rounds.jsonl",
                   {"n": n, "at": c.now_iso(), "landed_from": src["id"], "commit": commit, "session": c.session_id()})
    paths = [".brain/log/gates.jsonl", ".brain/log/rounds.jsonl"]
    sh(project, "add", "-f", "--", *paths)
    sh(project, "commit", "-q", "-m", f"Round {n} landed: gate records from {src['id']}", "--", *paths)
    what = ", ".join(f"{t['id']} ({t['n']})" for t in rnd.get("taken", [])) or "patches"
    print(f"landed round {n}: {what}; {integration} is now {head(project)[:7]}")
    if imported:
        print(f"gates {', '.join(imported)} are green on this work (run by {src['id']} on a clean copy of {commit[:7]})")
    if skipped:
        print(f"gate record(s) not taken over: {', '.join(skipped)}" + (" (this branch changed product files since the round)" if drift else " (the gate's command differs here)")
              + "; run them here before a release")
    for e in rnd.get("ejected", []):
        print(f"  sent back {e['id']}: {e['why']}")
    for h in rnd.get("held", []):
        print(f"  held {h['id']}: {h['why']}")
    if args.push:
        print(push_branch(project, branch))
    else:
        print("not pushed: add --push, or the other chats cannot see it")
    return 0


# ---------------------------------------------------------------- which landing broke a gate
def cmd_culprit(args) -> int:
    """After a long gate fails on the integration branch: find the first
    landing since the last green commit on which it fails. A project that
    lands rounds on a short gate and runs the long one before a release needs
    this to name the owner instead of guessing."""
    project = c.need_project(args)
    if not project:
        return 1
    reg = st.load(project) if st.registry_path(project).is_file() else {}
    bad = st.tip_commit(project, args.bad) if args.bad else head(project)
    if not bad:
        print(f"no commit named {args.bad!r}")
        return 1
    ids, err = lane_gates(project, [args.gate])
    if err:
        print(err)
        return 1
    good = st.tip_commit(project, args.good) if args.good else ""
    if not good:
        for row in reversed(c.read_jsonl(gate.gates_path(project))):
            if row.get("gate") == args.gate and row.get("exit") == 0 and row.get("commit") and row["commit"] != bad \
                    and sh(project, "merge-base", "--is-ancestor", row["commit"], bad)[0] == 0:
                good = row["commit"]
                break
    if not good:
        print(f"no earlier commit is recorded green for gate {args.gate}: name one with --good <commit>")
        return 1
    commits = [x for x in sh(project, "rev-list", "--first-parent", "--reverse", f"{good}..{bad}")[1].splitlines() if x.strip()]
    kept, prev = [], good  # a commit that changed only records cannot be the cause
    for x in commits:
        if not gate.same_work(project, prev, x) or x == commits[-1]:
            kept.append(x)
            prev = x
    if not kept:
        print(f"nothing landed between {good[:7]} and {bad[:7]}")
        return 1
    worst = len(kept).bit_length()
    print(f"gate {args.gate}: {len(kept)} landing(s) since the last green commit {good[:7]}; at most {worst} run(s)")
    if args.dry_run:
        return 0
    record_to = gate.gates_path(project)
    budget = [args.max_runs or MAX_RUNS]
    budget[0] -= 1
    tip = gate_at(project, bad, ids, record_to, say=lambda *_: None)
    if tip["ok"]:
        print(f"gate {args.gate} is green on {bad[:7]}: nothing to find")
        return 0
    if tip.get("error") and not tip.get("red"):
        print(tip["error"])
        return 1
    k = first_red(project, kept, args.gate, record_to, budget)
    if k is None:
        print("the budget of gate runs ended before the landing was found; run again with --good set to the newest commit that passed")
        return 1
    x = kept[k]
    # A landing that carried several items: look inside it, along the merges the round made.
    inner = [y for y in sh(project, "rev-list", "--first-parent", "--reverse", f"{x}^1..{x}^2")[1].splitlines() if y.strip()] \
        if sh(project, "rev-parse", "--verify", "--quiet", f"{x}^2")[0] == 0 else []
    kept2, prev = [], st.tip_commit(project, f"{x}^1")
    for y in inner:
        if not gate.same_work(project, prev, y):
            kept2.append(y)
            prev = y
    if len(kept2) > 1:
        k2 = first_red(project, kept2, args.gate, record_to, budget)
        if k2 is not None:
            x = kept2[k2]
    elif len(kept2) == 1:
        x = kept2[0]
    subject = sh(project, "log", "-1", "--format=%s", x)[1]
    files = [f for f in sh(project, "diff", "--name-only", f"{x}^1", x)[1].splitlines() if f.strip() and not st.is_bookkeeping(f)]
    owners: list[str] = []
    for f in files:
        s = st.owner_of(project, f) if reg else None
        name = s["id"] if s else "the lead"
        if name not in owners:
            owners.append(name)
    print(f"first red landing: {x[:7]} {c.clip(subject, 80)}")
    print(f"  {why_red(tip['red'])}")
    print(f"  it changed {len(files)} product file(s)" + (f" (first: {files[0]})" if files else "") + f"; owner: {', '.join(owners) or 'the lead'}")
    print("  the owner fixes it forward and commits a new accepted item; nothing was reverted")
    return 0


def register(act) -> None:
    a = act("train", cmd_train, "run a merge round: merge the accepted work on a clean copy, run the gates, send back what breaks them, land the rest")
    a.add_argument("items", nargs="*", help="narrow the round: a stream id, ID@commit, or any commit or branch (default: every stream with accepted work)")
    a.add_argument("--gate", action="append", help="a gate the round must pass (repeat); default: lane.gates in .brain/project.json, else every gate")
    a.add_argument("--max", type=int, help="take at most this many items")
    a.add_argument("--max-runs", type=int, help=f"gate runs this round may spend, the search included (default {MAX_RUNS})")
    a.add_argument("--retry", type=int, help="run a red gate this many more times before it counts (default: lane.retry, else 0)")
    a.add_argument("--no-search", action="store_true", help="on red, stop instead of finding the item that breaks the gate")
    a.add_argument("--allow-outside", action="store_true", help="the lead's word: take streams that changed files outside their paths")
    a.add_argument("--dry-run", action="store_true", help="say what the round would take and hold; merge nothing")
    a.add_argument("--no-fetch", action="store_true")
    a.add_argument("--push", action="store_true", help="push this branch afterwards (never forced)")
    a = act("land", cmd_land, "the lead: bring the coordinator's green round into the integration branch, with its gate records")
    a.add_argument("--from", dest="source", help="the stream whose round to land (default: the coordinator)")
    a.add_argument("--anyway", action="store_true", help="land although this branch changed product files since the round (its gate records are then not taken over)")
    a.add_argument("--no-fetch", action="store_true")
    a.add_argument("--push", action="store_true")
    a = act("culprit", cmd_culprit, "find the first landing on which a gate fails, since the last commit recorded green for it")
    a.add_argument("gate")
    a.add_argument("--good", help="a commit known green (default: the newest one recorded green for this gate)")
    a.add_argument("--bad", help="the red commit (default: HEAD)")
    a.add_argument("--max-runs", type=int)
    a.add_argument("--dry-run", action="store_true")
