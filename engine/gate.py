"""Run commands without flooding the conversation, record gate results, and
release only on a recorded green gate.

Why: build and test output is the biggest avoidable source of tokens, and an
earlier project pushed to ``main`` twice without a green check. ``run`` keeps
the full output in a file and prints only what is needed; ``gate`` records
each exit code; ``release`` refuses to push unless the gates passed on the
exact commit being released.

``gate --worktree`` runs the gates on a detached copy of one exact commit
because a gate of an hour or more in the checkout everyone edits mixed two
states (false reds) and froze merging for its whole length. The copy borrows
the project's ignored build products through symlinks instead of rebuilding
them, and never commits: a committed carry symlink once overwrote other
checkouts' data, so the links are also listed in git's exclude file.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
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


def child_env() -> dict:
    """The environment a command run by the brain gets. ``BRAIN_PROJECT=none``
    is the lead telling its own brain commands that no project is attached; a
    command the brain runs for it (a gate, a helper's check, a test suite) is
    not that lead, and inheriting the value made sound checks fail."""
    env = dict(os.environ)
    if env.get("BRAIN_PROJECT") in c.NO_PROJECT:
        env.pop("BRAIN_PROJECT")
    return env


def run_shell(command: str, cwd: Path, timeout: float | None) -> tuple[int, str, str, bool]:
    """(exit, stdout, stderr, timed out). The command runs in its own process
    group and a timeout kills the whole group: killing only the shell left a
    timed-out test suite running beside the next gate, in a folder that had
    been deleted under it."""
    own_group = os.name == "posix"
    proc = subprocess.Popen(command, shell=True, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, errors="replace", env=child_env(), start_new_session=own_group)
    try:
        out, err = proc.communicate(timeout=timeout)
        return proc.returncode, out or "", err or "", False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL) if own_group else proc.kill()
        except OSError:
            proc.kill()
        try:
            out, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            out, err = "", ""
        return 124, out or "", err or "", True


def run_filtered(command: str, cwd: Path, project: Path | None, tail: int = 6, timeout: float | None = None,
                 default: float = DEFAULT_TIMEOUT, longer: str = "pass --timeout to allow longer") -> dict:
    """Run a shell command; save all output; return a short digest.

    Without an explicit ``timeout`` the command gets its timebox (engine/
    timebox.py): learned from its earlier runs, never above ``default``, and
    doubled after each timeout in a row. Each run is folded back in."""
    from . import timebox
    key, box = timebox.for_command(command, project, default, explicit=timeout)
    timeout = box["limit"]
    start = time.time()
    code, so, se, timed_out = run_shell(command, cwd, timeout)
    if timed_out:
        streams = None
        out = so + se + f"\n[timed out after {timeout:g}s ({box['basis']}); {longer}]"
    else:
        out, streams = so + se, (so, se)
    secs = time.time() - start
    # Only a success says how long the work takes; a quick failure would pull
    # the timebox down and kill the fixed run (a timeout is censored).
    if code == 0 or (code == 124 and streams is None):
        timebox.observe(timebox.store_path(project), key, secs, timed_out=code != 0, label=command)
    d = log_dir(project)
    d.mkdir(parents=True, exist_ok=True)
    stem = f"{c.now().strftime('%Y%m%d-%H%M%S')}-{c.sha256_text(command)[:8]}"
    log, n = d / f"{stem}.log", 1
    while log.exists():  # the same command twice in one second: two logs, not one overwritten
        n += 1
        log = d / f"{stem}-{n}.log"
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


def run_gates(project: Path, only: str | None = None, workdir: Path | None = None,
              ids: list[str] | None = None, fail_fast: bool = False,
              record_to: Path | None = None) -> tuple[int, list[dict]]:
    """Run and record the gates. With ``workdir`` (a clean copy of one
    commit) the commands run there and use that commit's own gate list, while
    rows and logs still go to the project. ``ids`` narrows the run to those
    gates; ``fail_fast`` stops at the first red one (a merge round does not
    spend two hours on the long gate after the short one already failed).
    ``record_to`` takes the rows instead of the project's gate log: a merge
    round keeps the checkout untouched until its result is in."""
    m = c.load_manifest(workdir) if workdir and (Path(workdir) / ".brain" / "project.json").is_file() \
        else c.load_manifest(project)
    cwd = Path(workdir) if workdir else project
    results = []
    worst = 0
    for g in m.get("gates", []):
        if only and g.get("id") != only:
            continue
        if ids is not None and g.get("id") not in ids:
            continue
        if fail_fast and worst:
            break
        rec = {"gate": g.get("id"), "kind": g.get("kind"), "at": c.now_iso(), "session": c.session_id(),
               "commit": head_commit(cwd), "dirty": False if workdir else tree_dirty(project)}
        if workdir:
            rec["worktree"] = True
        if g.get("kind") != "command":
            rec["exit"] = None
            rec["note"] = "manual gate: needs a person"
        elif not (g.get("command") or "").strip():
            rec["exit"] = None
            rec["note"] = "no command set in .brain/project.json yet"
        else:
            limit = g.get("timeout") if isinstance(g.get("timeout"), (int, float)) and not isinstance(g.get("timeout"), bool) \
                and g.get("timeout") > 0 else None
            r = run_filtered(g["command"], cwd, project, timeout=limit,
                             longer=f"raise \"timeout\" of gate {g['id']} in .brain/project.json to allow longer")
            log = Path(r["log"])
            try:  # relative, so the record means the same on another machine
                log_ref = str(log.relative_to(Path(project)))
            except ValueError:
                log_ref = log.name
            rec.update({"command": g["command"], "exit": r["exit"], "seconds": r["seconds"], "log": log_ref})
            rec["_digest"] = r
            if r["exit"] != 0 and g.get("env_failures") is not None:
                j = judge_env(c.read_text(log), r["exit"], g)
                rec["failed_tests"] = j["failed"]
                if j["env_only"]:
                    rec["env_only"] = True
                    rec["env_failures"] = j["env"]
            worst = worst or r["exit"]
        results.append(rec)
        c.append_jsonl(record_to or gates_path(project), {k: v for k, v in rec.items() if not k.startswith("_")})
    return worst, results


def green_at_head(project: Path) -> tuple[bool, list[str]]:
    """True when every command gate's latest record is exit 0, on the current
    commit, with a clean tree at the time. This is what 'green' means."""
    return green_at(project, None)


def green_at(project: Path, target: str | None) -> tuple[bool, list[str]]:
    """Green judged against ``target`` (a full commit id; HEAD when None), so
    a commit gated on a clean copy can be released while work moves on. The
    gate list is the one that commit defines, so what 'green' means cannot
    drift with later edits."""
    m = manifest_at(project, target) if target else c.load_manifest(project)
    head = target or head_commit(project)
    # The latest run of each gate on this commit's work decides. A later run
    # on another commit (work that moved on, or a second copy gated at the
    # same time) says nothing about this one; only when the gate never ran on
    # this work does the latest run anywhere explain why.
    latest: dict[str, dict] = {}
    here: dict[str, dict] = {}
    for rec in c.read_jsonl(gates_path(project)):
        latest[rec.get("gate")] = rec
        if rec.get("commit") and same_work(project, rec.get("commit", ""), head):
            here[rec.get("gate")] = rec
    latest.update(here)
    why = []
    command_gates = [g for g in m.get("gates", []) if g.get("kind") == "command"]
    if not any((g.get("command") or "").strip() for g in command_gates):
        why.append("no command gate is defined, so nothing proves this commit works")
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


# ---------------------------------------------------------------- clean copy
CARRY_MARK = "# brain gate: carried build products (symlinks), never commit them"


def manifest_at(project: Path, commit: str) -> dict:
    """The manifest as committed in ``commit``; the working one if absent."""
    proc = subprocess.run(["git", "-C", str(project), "show", f"{commit}:.brain/project.json"],
                          capture_output=True, text=True)
    if proc.returncode == 0:
        try:
            m = json.loads(proc.stdout)
            if isinstance(m, dict):
                return m
        except ValueError:
            pass
    return c.load_manifest(project)


def resolve_commit(project: Path, ref: str) -> str:
    return git(project, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")


def is_ancestor(project: Path, older: str, newer: str) -> bool:
    return subprocess.run(["git", "-C", str(project), "merge-base", "--is-ancestor", older, newer],
                          capture_output=True).returncode == 0


def carry_paths(m: dict, only: str | None = None) -> list[str]:
    """``gate_carry`` for every gate plus each selected gate's own ``carry``."""
    out: list[str] = []
    lists = [m.get("gate_carry")] + [g.get("carry") for g in m.get("gates", []) or []
                                     if isinstance(g, dict) and (not only or g.get("id") == only)]
    for lst in lists:
        for p in lst if isinstance(lst, list) else []:
            p = str(p).strip().strip("/")
            if p and p not in out:
                out.append(p)
    return out


def link_carry(project: Path, w: Path, paths: list[str]) -> tuple[list[str], list[str]]:
    """Symlink each carry path that the project has and the copy lacks.
    Returns (linked, missing); a path outside the project counts as missing."""
    linked, missing = [], []
    root = Path(project).resolve()
    for rel in paths:
        if Path(rel).is_absolute() or ".." in Path(rel).parts or not os.path.lexists(root / rel):
            missing.append(rel)
            continue
        dst = Path(w) / rel
        if os.path.lexists(dst):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(root / rel, dst)
        linked.append(rel)
    return linked, missing


def exclude_links(w: Path, linked: list[str]) -> None:
    """List the carry links in git's exclude file so a later ``git add -A`` in
    a kept copy cannot commit them. Only for a kept copy, and ``gate --prune``
    takes the lines out again: a linked worktree shares this file with the
    project's own checkout, where the lines once hid a folder of real files
    from ``git status`` for good."""
    if not linked:
        return
    rel = git(w, "rev-parse", "--git-path", "info/exclude")
    if not rel:
        return
    path = Path(rel) if Path(rel).is_absolute() else Path(w) / rel
    have = c.read_text(path)
    lines = set(have.splitlines())
    new = [f"/{p}" for p in linked if f"/{p}" not in lines]
    if not new:
        return
    head = "" if CARRY_MARK in lines else CARRY_MARK + "\n"
    sep = "" if not have or have.endswith("\n") else "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(sep + head + "\n".join(new) + "\n")


def drop_worktree(project: Path, tmp: Path, w: Path, linked: list[str]) -> None:
    """Remove the copy. The links go first, so nothing can follow them into
    the project's own build products."""
    for rel in linked:
        try:
            if (Path(w) / rel).is_symlink():
                (Path(w) / rel).unlink()
        except OSError:
            pass
    subprocess.run(["git", "-C", str(project), "worktree", "remove", "--force", str(w)], capture_output=True)
    shutil.rmtree(tmp, ignore_errors=True)
    subprocess.run(["git", "-C", str(project), "worktree", "prune"], capture_output=True)


def run_on_clean_copy(project: Path, ref: str = "HEAD", only: str | None = None,
                      keep: bool = False, ids: list[str] | None = None,
                      fail_fast: bool = False, record_to: Path | None = None) -> tuple[int, list[dict], dict]:
    """Run the gates on a detached worktree of ``ref``. Returns (worst,
    results, info); info["error"] is set when no copy could be made. Nothing
    is ever committed in the copy."""
    commit = resolve_commit(project, ref)
    if not commit:
        return 1, [], {"error": f"no commit named {ref!r} in this repository"}
    tmp = Path(tempfile.mkdtemp(prefix="brain-gate-"))
    w = tmp / "w"
    info: dict = {"commit": commit, "path": str(w), "linked": [], "missing": []}
    try:
        add = subprocess.run(["git", "-C", str(project), "worktree", "add", "--detach", str(w), commit],
                             capture_output=True, text=True)
        if add.returncode != 0:
            info["error"] = "could not make a clean copy: " + c.clip(add.stderr.strip(), 160)
            return 1, [], info
        info["linked"], info["missing"] = link_carry(project, w, carry_paths(c.load_manifest(project), only))
        if keep:  # git's exclude file is shared with the project's own checkout: touch it only for a copy that stays
            exclude_links(w, info["linked"])
        worst, results = run_gates(project, only, workdir=w, ids=ids, fail_fast=fail_fast, record_to=record_to)
        return worst, results, info
    finally:
        if not keep or info.get("error"):
            drop_worktree(project, tmp, w, info["linked"])


def prune_copies(project: Path) -> list[str]:
    """Remove every kept clean copy of this project and the exclude lines
    written for them. Returns the paths removed."""
    gone = []
    listing = git(project, "worktree", "list", "--porcelain")
    for line in listing.splitlines():
        if line.startswith("worktree ") and "brain-gate-" in line:
            w = Path(line[len("worktree "):].strip())
            linked = [str(p.relative_to(w)) for p in w.rglob("*") if p.is_symlink()] if w.is_dir() else []
            drop_worktree(project, w.parent, w, linked)
            gone.append(str(w))
    subprocess.run(["git", "-C", str(project), "worktree", "prune"], capture_output=True)
    rel = git(project, "rev-parse", "--git-path", "info/exclude")
    path = (Path(rel) if Path(rel).is_absolute() else Path(project) / rel) if rel else None
    if path and path.is_file():
        lines = c.read_text(path).splitlines()
        if CARRY_MARK in lines:
            at = lines.index(CARRY_MARK)
            end = at + 1
            while end < len(lines) and lines[end].startswith("/"):
                end += 1
            rest = lines[:at] + lines[end:]
            c.write_text(path, "\n".join(rest) + ("\n" if rest else ""))
    return gone


def clean_copy_lines(info: dict, keep: bool) -> list[str]:
    out = []
    if info.get("missing"):
        out.append("carry paths not found in the project (gate ran without them): " + ", ".join(info["missing"]))
    out.append(f"ran on a clean copy of {info['commit'][:7]}; work in this checkout did not affect it")
    if info.get("linked"):
        out.append("carried folders are shared with this checkout, not copied (" + ", ".join(info["linked"]) +
                   "): a gate that writes there changes them here, so run one such gate at a time")
    if keep:
        out.append(f"kept the copy at {info['path']} (commit nothing there; `brain gate --prune` removes kept copies)")
    return out


def age(at: str) -> str:
    import datetime as _dt
    try:
        d = _dt.datetime.fromisoformat(str(at).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return "unknown age"
    if d.tzinfo is None:
        d = d.replace(tzinfo=_dt.timezone.utc)
    s = max(0, int((c.now() - d).total_seconds()))
    if s < 3600:
        return f"{s // 60} min ago"
    if s < 86400:
        return f"{s // 3600} h ago"
    return f"{s // 86400} d ago"


def list_lines(project: Path) -> list[str]:
    m = c.load_manifest(project)
    latest: dict[str, dict] = {}
    for rec in c.read_jsonl(gates_path(project)):
        latest[rec.get("gate")] = rec
    out = []
    for g in m.get("gates", []) or []:
        if not isinstance(g, dict):
            continue
        t = g.get("timeout")
        timeout = f"{t:g}s" if isinstance(t, (int, float)) and not isinstance(t, bool) and t > 0 else "default"
        carry = carry_paths({"gate_carry": m.get("gate_carry"), "gates": [g]})
        rec = latest.get(g.get("id"))
        last = "never run" if not rec else \
            f"exit {rec.get('exit')} on {str(rec.get('commit') or '?')[:7]}, {age(rec.get('at'))}" + \
            (" (clean copy)" if rec.get("worktree") else "")
        out.append(f"{g.get('id')} · {g.get('kind')} · timeout {timeout} · carry: {', '.join(carry) or 'none'} · last: {last}")
    return out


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
    if getattr(args, "prune", False):
        gone = prune_copies(project)
        print(f"removed {len(gone)} kept clean cop{'y' if len(gone) == 1 else 'ies'}" + (": " + ", ".join(gone) if gone else ""))
        return 0
    if getattr(args, "list", False):
        lines = list_lines(project)
        print("\n".join(lines) if lines else "no gate defined in .brain/project.json")
        return 0
    ref, keep = getattr(args, "commit", None), bool(getattr(args, "keep", False))
    info = None
    if getattr(args, "worktree", False) or ref:  # another commit can only be gated on a copy
        worst, results, info = run_on_clean_copy(project, ref or "HEAD", args.id, keep)
        if info.get("error"):
            print(info["error"])
            return 1
    else:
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
    if info:
        for line in clean_copy_lines(info, keep):
            print(line)
    return 1 if worst else 0


def cmd_release(args) -> int:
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
    if rule != "main-on-green":
        print(f"refusing: release.rule is {rule!r} in .brain/project.json, which is not a rule this command knows "
              "(none, pr, main-on-green); nothing pushed")
        return 1
    if args.check_live:
        if not rel.get("live_url"):
            print("no live address is set (release.live_url in .brain/project.json)")
            return 1
        return live_report(project, rel, head_commit(project), args.live_wait)
    ref = getattr(args, "commit", None)
    target = None  # None: release HEAD, as always
    if ref:
        # An exact commit that passed on a clean copy: the checkout's own
        # state is irrelevant, but it must be part of this branch's history.
        target = resolve_commit(project, ref)
        if not target:
            print(f"refusing: no commit named {ref!r} in this repository")
            return 1
        if not is_ancestor(project, target, "HEAD"):
            print(f"refusing: {target[:7]} is not in this branch's history (it must be HEAD or an ancestor of it)")
            return 1
    elif tree_dirty(project):
        print("refusing: uncommitted changes. Commit, run `brain gate --all`, then release.")
        return 1
    ok, why = green_at(project, target)
    if not ok and args.run_gates:
        if target or getattr(args, "worktree", False):
            worst, _, info = run_on_clean_copy(project, target or head_commit(project))
            print(info.get("error") or clean_copy_lines(info, False)[-1])
        else:
            worst, _ = run_gates(project)
        ok, why = green_at(project, target)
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
        if subprocess.run(["git", "-C", str(project), "merge-base", "--is-ancestor", f"origin/{branch}", target or "HEAD"]).returncode != 0:
            print(f"refusing: origin/{branch} has commits this branch lacks. Merge origin/{branch} into this branch, run the gates again, then release. (Never force-push.)")
            return 1
    head = target or head_commit(project)
    if remote and remote == head:
        print(f"already released: {branch} on origin is at {head[:7]}; nothing pushed")
        if rel.get("live_url") and args.push:
            return live_report(project, rel, head, args.live_wait)
        return 0
    if not args.push:
        print(f"ready to release {head[:7]} to {branch}: gates are green on this commit and it fast-forwards. Run again with --push to push.")
        return 0
    refspec = f"{target}:refs/heads/{branch}" if target else f"HEAD:{branch}"
    push = subprocess.run(["git", "-C", str(project), "push", "origin", refspec], capture_output=True, text=True)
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
    p.add_argument("--worktree", action="store_true", help="run on a clean copy of one commit, so work here goes on meanwhile")
    p.add_argument("--commit", help="the commit to gate on a clean copy (default HEAD; implies --worktree)")
    p.add_argument("--keep", action="store_true", help="keep the clean copy afterwards (nothing is committed there)")
    p.add_argument("--list", action="store_true", help="one line per gate: kind, timeout, carry paths, last result")
    p.add_argument("--prune", action="store_true", help="remove clean copies kept with --keep")
    p.set_defaults(func=cmd_gate)
    p = sub.add_parser("release", help="push to the release branch only on a recorded green gate; never force")
    c.add_project_arg(p)
    p.add_argument("--push", action="store_true", help="actually push (without it: report only)")
    p.add_argument("--run-gates", action="store_true", help="run the gates first if they are not green on this commit")
    p.add_argument("--worktree", action="store_true", help="with --run-gates: run them on a clean copy of the commit")
    p.add_argument("--commit", help="release exactly this commit (HEAD or an ancestor) if it has a recorded green gate")
    p.add_argument("--check-live", action="store_true", help="only re-check the live address; push nothing")
    p.add_argument("--live-wait", type=float, default=None, help="seconds to wait for the live address; default: learned from earlier deployments (at most 120)")
    p.set_defaults(func=cmd_release)
