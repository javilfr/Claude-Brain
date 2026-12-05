"""Run commands without flooding the conversation, record gate results, and
release only on a recorded green gate.

Why: build and test output is the biggest avoidable source of tokens, and an
earlier project pushed to ``main`` twice without a green check. ``run`` keeps
the full output in a file and prints only what is needed; ``gate`` records
each exit code; ``release`` refuses to push unless the gates passed on the
exact commit being released.
"""
from __future__ import annotations

import re
import shlex
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import common as c
from .state import git, is_bookkeeping

ERROR_RE = re.compile(r"(error|fail(ed|ure)?|exception|traceback|assert|✗|✖|not ok|panic|fatal|cannot find|undefined)", re.I)
MAX_LINES = 12  # lines of output shown for a failure; the rest stays in the log file
# Marks that a change switched tests off instead of fixing them.
SKIP_RE = re.compile(r"^\+.*(\.skip\(|\bxit\(|\bxdescribe\(|@unittest\.skip|@pytest\.mark\.skip|\.only\(|test\.todo\()")
STUB_RE = re.compile(r"^\+.*\b(TODO|FIXME|XXX)\b|^\+.*raise NotImplementedError")


def log_dir(project: Path | None) -> Path:
    if project:
        return Path(project) / ".brain" / "log" / "run"
    import tempfile
    return Path(tempfile.gettempdir()) / "brain-run"


DEFAULT_TIMEOUT = 3600  # seconds; the cap of every learned command timebox


def run_filtered(command: str, cwd: Path, project: Path | None, tail: int = 6, timeout: float | None = None,
                 default: float = DEFAULT_TIMEOUT) -> dict:
    """Run a shell command; save all output; return a short digest.

    Without an explicit ``timeout`` the command gets its timebox (engine/
    timebox.py): learned from its earlier runs, never above ``default``, and
    doubled after each timeout in a row. Each run is folded back in."""
    from . import timebox
    key, box = timebox.for_command(command, project, default, explicit=timeout)
    timeout = box["limit"]
    start = time.time()
    try:
        proc = subprocess.run(command, shell=True, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, errors="replace")
        code, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        streams = (proc.stdout or "", proc.stderr or "")
    except subprocess.TimeoutExpired as e:
        code = 124
        streams = None
        out = ((e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")) + f"\n[timed out after {timeout:g}s ({box['basis']}); pass --timeout to allow longer]"
    secs = time.time() - start
    # Only a success says how long the work takes; a quick failure would pull
    # the timebox down and kill the fixed run (a timeout is censored).
    if code == 0 or (code == 124 and streams is None):
        timebox.observe(timebox.store_path(project), key, secs, timed_out=code != 0, label=command)
    d = log_dir(project)
    d.mkdir(parents=True, exist_ok=True)
    log = d / f"{c.now().strftime('%Y%m%d-%H%M%S')}-{c.sha256_text(command)[:8]}.log"
    c.write_text(log, f"$ {command}\n[exit {code} in {secs:.1f}s]\n{out}")
    lines = out.splitlines()
    if code == 0:
        # One stream only: the tail of stdout and stderr glued together can
        # put a stray "FAILED" from stderr under an "ok" (review item M6).
        main = streams[0] if streams and streams[0].strip() else (streams[1] if streams else out)
        shown = main.splitlines()[-3:]
    else:
        hits = [i for i, l in enumerate(lines) if ERROR_RE.search(l)]
        keep = set()
        for i in hits[:3]:  # the first failures are usually the cause
            keep.update(range(i, min(len(lines), i + 2)))
        keep.update(range(max(0, len(lines) - tail), len(lines)))
        idx = sorted(keep)
        if len(idx) > MAX_LINES:
            idx = idx[: MAX_LINES // 2] + idx[-MAX_LINES // 2:]
        shown, prev = [], None
        for i in idx:
            if prev is not None and i != prev + 1:
                shown.append("  …")
            shown.append(lines[i])
            prev = i
    return {"exit": code, "seconds": round(secs, 1), "timebox": box["limit"], "log": str(log), "lines": len(lines), "shown": [l[:240] for l in shown]}  # truncated, not re-spaced: output is shown as it was


def print_digest(command: str, r: dict) -> None:
    word = "ok" if r["exit"] == 0 else f"FAILED (exit {r['exit']})"
    box = f" of a {r['timebox']:g}s timebox" if r.get("timebox") else ""
    print(f"{word} in {r['seconds']}s{box} · {r['lines']} lines · full output: {r['log']}")
    for l in r["shown"]:
        print("  " + l)


# ---------------------------------------------------------------- gates
def gates_path(project: Path) -> Path:
    return Path(project) / ".brain" / "log" / "gates.jsonl"


def head_commit(project: Path) -> str:
    return git(project, "rev-parse", "HEAD")


def tree_dirty(project: Path) -> bool:
    return any(l.strip() and not is_bookkeeping(l[3:]) for l in git(project, "status", "--porcelain").splitlines())


def same_work(project: Path, commit: str, head: str) -> bool:
    """True when nothing but bookkeeping changed between a gated commit and
    HEAD (committing the gate log itself must not turn a green gate stale)."""
    if not commit or not head:
        return False
    if commit == head:
        return True
    if subprocess.run(["git", "-C", str(project), "merge-base", "--is-ancestor", commit, head], capture_output=True).returncode != 0:
        return False
    changed = [l for l in git(project, "diff", "--name-only", commit, head).splitlines() if l.strip()]
    return all(is_bookkeeping(l) for l in changed)


def diff_detectors(project: Path, base: str | None = None) -> list[str]:
    """Cheap detectors for a false 'done': tests switched off or stubs added in
    the change being gated. Looks at the diff against the release branch."""
    m = c.load_manifest(project)
    base = base or f"origin/{m.get('release', {}).get('branch', 'main')}"
    diff = git(project, "diff", "--unified=0", f"{base}...HEAD") if git(project, "rev-parse", "--verify", "--quiet", base) else ""
    out = []
    skips = [l for l in diff.splitlines() if SKIP_RE.search(l)]
    stubs = [l for l in diff.splitlines() if STUB_RE.search(l)]
    if skips:
        out.append(f"{len(skips)} added line(s) skip or isolate tests, e.g. {c.clip(skips[0][1:].strip(), 80)}")
    if stubs:
        out.append(f"{len(stubs)} added line(s) are TODO or unimplemented stubs, e.g. {c.clip(stubs[0][1:].strip(), 80)}")
    return out


# A gate may declare tests that fail only in this environment (a host the
# proxy refuses, a device the container lacks): ``env_failures`` is a list of
# {"test", "reason"}. A red run whose every failing test is declared is
# recorded as ``env_only`` with the names and reasons, never hidden: the exit
# code stays as it was, so release still needs a real exit 0 (I-12), while
# the learning statistics count the run as the work's own pass.
FAIL_LINE = r"^(?:shard \d+: )?FAIL (.+?)\s*$"
FAILED_COUNT = r"TESTS \d+ passed, (\d+) failed"


def env_declared(g: dict) -> tuple[list[dict], str]:
    """The gate's declared environment-only failures, or an error line when
    the declaration is malformed (each needs a test name and a reason)."""
    raw = g.get("env_failures")
    if raw is None:
        return [], ""
    if not isinstance(raw, list):
        return [], f"gate {g.get('id')}: env_failures must be a list of {{test, reason}}"
    out = []
    for e in raw:
        if not isinstance(e, dict) or not str(e.get("test") or "").strip() or not str(e.get("reason") or "").strip():
            return [], f"gate {g.get('id')}: every env_failures entry needs a test name and a reason"
        out.append({"test": str(e["test"]).strip(), "reason": str(e["reason"]).strip()})
    return out, ""


def judge_env(output: str, code: int | None, g: dict) -> dict:
    """{failed, env, env_only} for one gate run. ``env_only`` needs a red exit
    that is not a timeout, at least one parsed failing test, every failing
    test declared (prefix match on the name after FAIL), and the run's own
    failed count equal to the failing lines parsed, so a crash or a stopped
    shard (no count, or more failures than lines) is never excused."""
    declared, _err = env_declared(g)
    try:
        line_re = re.compile(str(g.get("fail_line") or FAIL_LINE), re.M)
        count_re = re.compile(str(g.get("failed_count") or FAILED_COUNT))
    except re.error:
        return {"failed": [], "env": [], "env_only": False}
    failed = [m.group(1).strip() for m in line_re.finditer(output or "")]
    env = []
    for f in failed:
        hit = next((d for d in declared if f == d["test"] or f.startswith(d["test"] + " ") or f.startswith(d["test"] + ".")), None)
        if hit and hit not in env:
            env.append(hit)
    counts = count_re.findall(output or "")
    total = int(counts[-1]) if counts else None
    covered = all(any(f == d["test"] or f.startswith(d["test"] + " ") or f.startswith(d["test"] + ".") for d in declared) for f in failed)
    env_only = bool(declared) and code not in (0, None, 124) and bool(failed) and covered and total == len(failed)
    return {"failed": failed[:50], "env": env if env_only else [], "env_only": env_only}


def project_check(project: Path) -> str:
    """The project's own check, for a gate whose command was never set: the
    manifest's full or fast check command, else the last whole-suite check
    recorded with `brain check smoke -- <command>`. Empty when there is none.
    Owner, 5 Dec: with no deploy gate, the project's own checks are the gate,
    so a new project can be merged into main without a hand-edited manifest."""
    cmds = c.load_manifest(project).get("commands") or {}
    for k in ("check_full", "check_fast"):
        v = cmds.get(k) if isinstance(cmds, dict) else None
        if isinstance(v, str) and v.strip():
            return v.strip()
    from .orient import CHECKS, SMOKE_IDS
    for row in reversed(c.read_jsonl(Path(project) / CHECKS)):
        if isinstance(row, dict) and str(row.get("id", "")).lower() in SMOKE_IDS and str(row.get("command") or "").strip():
            return str(row["command"]).strip()
    return ""


def effective_gates(project: Path) -> list[dict]:
    """The manifest's gates, with an empty command gate filled from the
    project's own check (project_check)."""
    m = c.load_manifest(project)
    out = []
    for g in m.get("gates", []) if isinstance(m.get("gates"), list) else []:
        if isinstance(g, dict) and g.get("kind") == "command" and not (g.get("command") or "").strip():
            cmd = project_check(project)
            if cmd:
                g = dict(g, command=cmd, source="project check")
        out.append(g)
    return out


def run_gates(project: Path, only: str | None = None) -> tuple[int, list[dict]]:
    results = []
    worst = 0
    for g in effective_gates(project):
        if only and g.get("id") != only:
            continue
        rec = {"gate": g.get("id"), "kind": g.get("kind"), "at": c.now_iso(), "session": c.session_id(),
               "commit": head_commit(project), "dirty": tree_dirty(project)}
        if g.get("kind") != "command":
            rec["exit"] = None
            rec["note"] = "manual gate: needs a person"
        elif not (g.get("command") or "").strip():
            rec["exit"] = None
            rec["note"] = "no command set in .brain/project.json yet"
        else:
            limit = g.get("timeout") if isinstance(g.get("timeout"), (int, float)) and not isinstance(g.get("timeout"), bool) \
                and g.get("timeout") > 0 else None
            r = run_filtered(g["command"], project, project, timeout=limit)
            log = Path(r["log"])
            try:  # relative, so the record means the same on another machine
                log_ref = str(log.relative_to(Path(project)))
            except ValueError:
                log_ref = log.name
            rec.update({"command": g["command"], "exit": r["exit"], "seconds": r["seconds"], "log": log_ref})
            if g.get("source"):
                rec["source"] = g["source"]
            rec["_digest"] = r
            if r["exit"] != 0 and g.get("env_failures") is not None:
                j = judge_env(c.read_text(log), r["exit"], g)
                rec["failed_tests"] = j["failed"]
                if j["env_only"]:
                    rec["env_only"] = True
                    rec["env_failures"] = j["env"]
            worst = worst or r["exit"]
        results.append(rec)
        c.append_jsonl(gates_path(project), {k: v for k, v in rec.items() if not k.startswith("_")})
    return worst, results


def green_at_head(project: Path) -> tuple[bool, list[str]]:
    """True when every command gate's latest record is exit 0, on the current
    commit, with a clean tree at the time. This is what 'green' means."""
    head = head_commit(project)
    latest: dict[str, dict] = {}
    for rec in c.read_jsonl(gates_path(project)):
        latest[rec.get("gate")] = rec
    why = []
    command_gates = [g for g in effective_gates(project) if g.get("kind") == "command"]
    if not any((g.get("command") or "").strip() for g in command_gates):
        why.append("no command gate is defined and no project check is recorded, so nothing proves this commit works; "
                   "record one with `brain check smoke -- <command>`")
    for g in command_gates:
        if not (g.get("command") or "").strip():
            continue
        rec = latest.get(g["id"])
        if not rec:
            why.append(f"gate {g['id']} has never run")
        elif rec.get("exit") != 0 and rec.get("env_only"):
            names = ", ".join(f"{e['test']} ({e['reason']})" for e in rec.get("env_failures") or [])
            why.append(f"gate {g['id']} failed only on declared environment failures: {names}; "
                       "release needs a real exit 0, so run it where those pass")
        elif rec.get("exit") != 0:
            why.append(f"gate {g['id']} last exited {rec.get('exit')}")
        elif not same_work(project, rec.get("commit", ""), head):
            why.append(f"gate {g['id']} passed on a different commit ({str(rec.get('commit'))[:7]}); the work has changed since")
        elif rec.get("dirty"):
            why.append(f"gate {g['id']} ran with uncommitted changes")
    return (not why), why


def check_live(url: str, expect: str = "", wait_seconds: int = 120, every: float = 20.0) -> tuple[bool, str]:
    """Bounded check that the live address answers and, when ``expect`` is
    given, that the page contains it (for example the commit id, if the app
    shows one). It gives up after ``wait_seconds``: a deployment that has not
    appeared by then needs a person, not a day of polling."""
    deadline = time.time() + max(0, wait_seconds)
    last = "no attempt made"
    while True:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "brain-release-check"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = resp.read(2_000_000).decode("utf-8", errors="replace")
                status = resp.status or 200  # non-HTTP handlers report no status
                if not 200 <= status < 400:
                    last = f"status {status}"
                elif expect and expect not in body:
                    last = f"answered {status} but the page does not contain {expect!r} yet (old version still served?)"
                else:
                    return True, f"live address answered {status}" + (f" and contains {expect!r}" if expect else "")
        except (urllib.error.URLError, OSError, ValueError) as e:
            last = c.clip(str(e), 120)
        if time.time() + every > deadline:
            return False, f"not confirmed after {wait_seconds}s: {last}"
        time.sleep(every)


LIVE_WAIT = 120  # seconds; the cap of the learned deploy wait


def live_wait(project: Path, url: str, explicit: float | None = None) -> tuple[str, dict]:
    """How long to wait for the live address: learned from how long earlier
    deployments took to appear (Parkinson's law: a fixed generous wait is
    spent in full on every failed deploy). Never above LIVE_WAIT unless the
    caller says so."""
    from . import timebox
    key = timebox.key_for("live", url)
    rec = timebox.load(timebox.store_path(project)).get(key)
    cap = max(LIVE_WAIT, explicit or 0)
    return key, timebox.allot(rec, LIVE_WAIT, floor=30.0, cap=cap, explicit=explicit, slack=20.0)


def live_report(project: Path, rel: dict, head: str, wait_seconds: float | None = None) -> int:
    from . import timebox
    expect = (rel.get("live_expect") or "").replace("{commit}", head[:7])
    key, box = live_wait(project, rel["live_url"], wait_seconds)
    start = time.time()
    live, msg = check_live(rel["live_url"], expect, int(box["limit"]))
    timebox.observe(timebox.store_path(project), key, time.time() - start, timed_out=not live, label="live " + rel["live_url"])
    print(("live check: " if live else "LIVE CHECK FAILED: ") + msg)
    if not live:
        print("tell the owner this first, with click steps; do not keep polling")
        return 4
    return 0


# ---------------------------------------------------------------- cli
def cmd_run(args) -> int:
    parts = list(args.cmd)
    if parts and parts[0] == "--":
        parts = parts[1:]
    if not parts:
        print("usage: brain run -- <command>")
        return 2
    # One argument is a shell line as typed; several are an argument list
    # whose quoting must survive the trip through the shell.
    command = parts[0] if len(parts) == 1 else shlex.join(parts)
    cwd = Path(args.cwd).resolve() if args.cwd else Path.cwd().resolve()
    project = c.resolve_project(args.project)
    if project is not None and not c.is_managed(project):
        project = None
    # The command runs where it was typed. Its log goes into the project only
    # when that is where we are; otherwise to a temporary folder.
    if project is not None and not args.project and project.resolve() not in (cwd, *cwd.parents):
        project = None
    r = run_filtered(command, cwd, project, args.tail, args.timeout)
    print_digest(command, r)
    return r["exit"]


def cmd_gate(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    worst, results = run_gates(project, args.id)
    if not results:
        print(f"no gate {'named ' + args.id if args.id else 'defined'} in .brain/project.json")
        return 1
    for rec in results:
        if rec["exit"] is None:
            print(f"gate {rec['gate']}: {rec['note']}")
        else:
            print(f"gate {rec['gate']}: ", end="")
            print_digest(rec["command"], rec["_digest"])
            if rec.get("env_only"):
                print("  only declared environment failures: " +
                      "; ".join(f"{e['test']} ({e['reason']})" for e in rec["env_failures"]) +
                      " (counted as the work's pass for learning; release still needs exit 0)")
    for d in diff_detectors(project):
        print("check this before calling it done:", d)
    if any(r.get("dirty") for r in results if r["exit"] == 0):
        print("note: ran with uncommitted changes; commit and run again before a release")
    return 1 if worst else 0


def release_unmanaged(folder: Path, push: bool) -> int:
    """Release in a git repository the brain does not manage: fast-forward main
    to this commit, and push it when the repository has a remote. One call, no
    brain files, no gates (the project has none; its own checks ran before the
    commit). Quality round 1: without this, chats spent five to eight calls
    reading help and adopting the repository before they could merge."""
    branch = "main"
    if tree_dirty(folder):
        print("refusing: uncommitted changes. Commit first, then release.")
        return 1
    head = git(folder, "rev-parse", "HEAD")
    if not head:
        print("refusing: this repository has no commit yet")
        return 1
    has_remote = "origin" in git(folder, "remote").split()
    if has_remote:
        probe = subprocess.run(["git", "-C", str(folder), "ls-remote", "--exit-code", "origin", f"refs/heads/{branch}"],
                               capture_output=True, text=True)
        if probe.returncode == 0:
            subprocess.run(["git", "-C", str(folder), "fetch", "-q", "origin", branch], capture_output=True, text=True)
            if subprocess.run(["git", "-C", str(folder), "merge-base", "--is-ancestor", f"origin/{branch}", "HEAD"]).returncode != 0:
                print(f"refusing: origin/{branch} has commits this branch lacks. Merge origin/{branch} into this branch, check again, then release. (Never force-push.)")
                return 1
        elif probe.returncode != 2:
            print(f"refusing to release: could not reach origin ({c.clip(probe.stderr.strip(), 120)})")
            return 1
    local = git(folder, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")
    if local and subprocess.run(["git", "-C", str(folder), "merge-base", "--is-ancestor", local, "HEAD"]).returncode != 0:
        print(f"refusing: local {branch} has commits this branch lacks. Merge {branch} into this branch, check again, then release.")
        return 1
    if not push:
        print(f"ready to release {head[:7]} to {branch} (fast-forward). Run again with --push.")
        return 0
    if git(folder, "rev-parse", "--abbrev-ref", "HEAD") != branch:
        subprocess.run(["git", "-C", str(folder), "update-ref", f"refs/heads/{branch}", head], capture_output=True, text=True)
    if has_remote:
        r = subprocess.run(["git", "-C", str(folder), "push", "-q", "origin", f"HEAD:{branch}"], capture_output=True, text=True)
        if r.returncode != 0:
            print("push failed:", c.clip(r.stderr, 300))
            return 1
        print(f"released {head[:7]} to {branch} and pushed (fast-forward; not a managed project, so no brain gates)")
    else:
        print(f"released {head[:7]} to {branch} locally (fast-forward; no remote to push to; not a managed project)")
    return 0


def adopt_for_release(explicit: str | None = None) -> Path | None:
    """The project to release when it is not managed yet: an existing
    repository is adopted (files added, the owner's never changed), an empty
    one initialised, and those files committed, so the release can gate it.
    Owner, 5 Dec: finished work ends merged in main in every project; a chat
    that finished in one step pushed main by hand when release refused an
    unmanaged repository, and it was never adopted (T1 trial)."""
    from .orient import check_project
    p = check_project(explicit)
    if p is None or not (p / ".git").exists() or c.is_managed(p) or p.resolve() == Path(c.BRAIN_ROOT).resolve():
        return None
    if p.resolve().parent != Path(c.BRAIN_ROOT).resolve().parent:
        return None  # only the owner's project beside the brain; elsewhere release_unmanaged fast-forwards
    from . import contract
    if c.is_empty_repo(p):
        made = contract.init(p, p.name, "software", new=True)
    else:
        _, made = contract.adopt(p)
    paths = [m for m in made if (p / m).exists()]
    if paths:
        subprocess.run(["git", "-C", str(p), "add", "--", *paths], capture_output=True)
        subprocess.run(["git", "-C", str(p), "commit", "-q", "-m", "brain: adopt the project (adds .brain/, changes no existing file)",
                        "--", *paths], capture_output=True)
    print(f"adopted {p.name} first: added {len(paths)} file(s), changed none of the existing ones")
    return p


def cmd_release(args) -> int:
    found = c.resolve_project(args.project)
    if (found is None or not c.is_managed(found)) and not args.check_live:
        # The owner's project beside the brain is adopted, so it keeps its state;
        # any other repository is fast-forwarded in one call, with no brain files.
        if adopt_for_release(args.project) is None:
            base = found if found is not None else Path.cwd()
            top = git(base, "rev-parse", "--show-toplevel")
            if top and Path(top).resolve() != Path(c.BRAIN_ROOT).resolve() and not c.is_managed(Path(top)):
                return release_unmanaged(Path(top), args.push)
    project = c.need_project(args)
    if not project:
        return 1
    m = c.load_manifest(project)
    rel = m.get("release", {})
    rule, branch = rel.get("rule", "none"), rel.get("branch", "main")
    if rule == "none":
        print("this project has no release rule (release.rule is 'none' in .brain/project.json)")
        return 0
    if rule == "pr":
        print("release rule is 'pr': open a pull request when the owner asks for one; nothing pushed")
        return 0
    if args.check_live:
        if not rel.get("live_url"):
            print("no live address is set (release.live_url in .brain/project.json)")
            return 1
        return live_report(project, rel, head_commit(project), args.live_wait)
    if tree_dirty(project):
        print("refusing: uncommitted changes. Commit, run `brain gate --all`, then release.")
        return 1
    ok, why = green_at_head(project)
    if not ok and args.run_gates:
        worst, _ = run_gates(project)
        ok, why = green_at_head(project)
    if not ok:
        print("refusing to release: no recorded green gate for this commit")
        for w in why:
            print(" -", w)
        return 1
    # A failed fetch would compare against a stale origin/<branch> (final
    # review 2026-11-11, D9). ls-remote exit 2 means the branch does not exist
    # yet (a first release); anything else non-zero means the remote is unreachable.
    probe = subprocess.run(["git", "-C", str(project), "ls-remote", "--exit-code", "origin", f"refs/heads/{branch}"],
                           capture_output=True, text=True)
    if probe.returncode not in (0, 2):
        print(f"refusing to release: could not reach origin to compare with {branch} ({c.clip(probe.stderr.strip(), 120)}). Try again when the remote is reachable.")
        return 1
    if probe.returncode == 0:
        f = subprocess.run(["git", "-C", str(project), "fetch", "origin", branch], capture_output=True, text=True)
        if f.returncode != 0:
            print(f"refusing to release: fetching origin/{branch} failed ({c.clip(f.stderr.strip(), 120)}), so the fast-forward check would use a stale copy")
            return 1
    remote = git(project, "rev-parse", "--verify", "--quiet", f"origin/{branch}")
    if remote:
        if subprocess.run(["git", "-C", str(project), "merge-base", "--is-ancestor", f"origin/{branch}", "HEAD"]).returncode != 0:
            print(f"refusing: origin/{branch} has commits this branch lacks. Merge origin/{branch} into this branch, run the gates again, then release. (Never force-push.)")
            return 1
    head = head_commit(project)
    if not args.push:
        print(f"ready to release {head[:7]} to {branch}: gates are green on this commit and it fast-forwards. Run again with --push to push.")
        return 0
    push = subprocess.run(["git", "-C", str(project), "push", "origin", f"HEAD:{branch}"], capture_output=True, text=True)
    if push.returncode != 0:
        print("push failed:", c.clip(push.stderr, 300))
        return 1
    print(f"released {head[:7]} to {branch} (fast-forward, gates green)")
    c.append_jsonl(Path(project) / ".brain" / "log" / "releases.jsonl", {"at": c.now_iso(), "commit": head, "branch": branch, "session": c.session_id()})
    if rel.get("live_url"):
        return live_report(project, rel, head, args.live_wait)
    print("no live address is set (release.live_url), so the deployment itself was not checked")
    return 0


def register(sub) -> None:
    p = sub.add_parser("run", help="run a command; keep the full output in a file, print only the result")
    c.add_project_arg(p)
    p.add_argument("--tail", type=int, default=6)
    p.add_argument("--timeout", type=float, default=None, help="seconds; default: the timebox learned from earlier runs (at most 3600)")
    p.add_argument("--cwd")
    p.add_argument("cmd", nargs="...")
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("gate", help="run the project's gates and record each exit code")
    c.add_project_arg(p)
    p.add_argument("id", nargs="?")
    p.add_argument("--all", action="store_true", help="run every gate (the default)")
    p.set_defaults(func=cmd_gate)
    p = sub.add_parser("release", help="push to the release branch only on a recorded green gate; never force")
    c.add_project_arg(p)
    p.add_argument("--push", action="store_true", help="actually push (without it: report only)")
    p.add_argument("--run-gates", action="store_true", help="run the gates first if they are not green on this commit")
    p.add_argument("--check-live", action="store_true", help="only re-check the live address; push nothing")
    p.add_argument("--live-wait", type=float, default=None, help="seconds to wait for the live address; default: learned from earlier deployments (at most 120)")
    p.set_defaults(func=cmd_release)
