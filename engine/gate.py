"""Run commands without flooding the conversation, record gate results, and
release: one command that brings finished work to ``main``.

Why: build and test output is the biggest avoidable source of tokens, and an
earlier project pushed to ``main`` twice without a green check. ``run`` keeps
the full output in a file and prints only what is needed; ``gate`` records
each exit code; ``release`` takes in what other chats put on ``main``, proves
the result with the gates, and pushes it. It never runs a gate twice on the
same code, never forces, and says "released" only after reading ``main`` back
from the remote.
"""
from __future__ import annotations

import contextlib
import fcntl
import fnmatch
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import branches as br
from . import common as c
from . import leaks
from .state import commit_records, git, record_test

ERROR_RE = re.compile(r"(error|fail(ed|ure)?|exception|traceback|assert|✗|✖|not ok|panic|fatal|cannot find|undefined)", re.I)
# Lines that only look like a failure: a passing test about errors, "0 failed".
PASS_RE = re.compile(r"^\s*(ok\b|✔|✓|PASS\b)|\.\.\. ok$|\b0 (errors?|fail(ed|ures?)?)\b|\bfail 0\b", re.I)
TICK, PROGRESS = 5, 60  # seconds between two looks at a running gate, and between two lines about it
MAX_LINES = 12  # lines of output shown for a failure; the rest stays in the log file
# Marks that a change switched tests off instead of fixing them.
SKIP_RE = re.compile(r"^\+.*(\.skip\(|\bxit\(|\bxdescribe\(|@unittest\.skip|@pytest\.mark\.skip|\.only\(|test\.todo\()")
STUB_RE = re.compile(r"^\+.*\b(TODO|FIXME|XXX)\b|^\+.*raise NotImplementedError")


_for_brain = False  # `release --brain`: with a project attached, the commands it prints must name the brain too


def say(text: str) -> None:
    """Printed at once: a release in the background is read while it runs."""
    print(text.replace("BRAIN release", "BRAIN release --brain") if _for_brain else text, flush=True)


def log_dir(project: Path | None) -> Path:
    if project and not br.is_brain(project):
        return Path(project) / ".brain" / "log" / "run"
    return Path(tempfile.gettempdir()) / "brain-run"


DEFAULT_TIMEOUT = 3600  # seconds; a gate's own limit, and the cap of every learned one
_running: dict[subprocess.Popen, str] = {}  # each with its mark


MARK = "BRAIN_GATE_RUN"  # in the environment of a gate and of all it starts


def _marked(mark: str) -> list[int]:
    """The processes that carry this gate's mark, also those that made
    themselves independent of it: two preview servers of a real gate held
    their ports for a quarter of an hour after it had been cut off."""
    out, name = [], MARK.encode() + b"="
    for d in Path("/proc").glob("[0-9]*") if mark else []:
        with contextlib.suppress(OSError):
            if any(v.startswith(name) and mark.encode() in v[len(name):].split(b"/") for v in (d / "environ").read_bytes().split(b"\0")):
                out.append(int(d.name))
    return out


def _stop(proc: subprocess.Popen, mark: str = "") -> None:
    """End a command and everything it started: a killed shell alone leaves
    its test run behind, using the machine and the ports."""
    for sig, wait in ((signal.SIGTERM, 5), (signal.SIGKILL, 5)):
        try:
            os.killpg(proc.pid, sig)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            proc.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            continue
        break
    with contextlib.suppress(ProcessLookupError, PermissionError):  # children that ignored the first signal
        os.killpg(proc.pid, signal.SIGKILL)
    for pid in _marked(mark):
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.kill(pid, signal.SIGKILL)


def _stop_with_us() -> None:
    """When this command is ended from outside, its children end too."""
    if threading.current_thread() is not threading.main_thread():
        return

    def end(signum, _frame):
        for proc, mark in list(_running.items()):
            _stop(proc, mark)
        raise SystemExit(128 + signum)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        if signal.getsignal(sig) is signal.SIG_DFL:
            signal.signal(sig, end)


FIRST = -5


def _goes_first(pid: int) -> None:
    """A gate before whatever else this machine does, where that is allowed:
    he waits for what it lets out, and a real project's checks went red on
    nothing but the clock while helpers drew beside them."""
    with contextlib.suppress(OSError):
        os.setpriority(os.PRIO_PGRP, pid, FIRST)
    with contextlib.suppress(OSError):  # the kernel shares its time among sessions first
        Path(f"/proc/{pid}/autogroup").write_text(str(FIRST), encoding="ascii")


_QUOTED = re.compile(r"\\.|'[^']*'|\"(?:\\.|[^\"\\])*\"|`[^`]*`|\$\([^()]*\)", re.S)  # what stands in these is no part of the command line itself
_SHOWS = re.compile(r"\s*(?:\w+=\S*\s+)*(?:[\w./\-]*/)?(?:tail|head|cat|tee|sed|cut|tr|sort|uniq|awk|column|fold|nl|wc|less)(?![\w./\-])")


def _shown_through(command: str) -> tuple[bool, bool]:
    """(a pipeline in it ends in a program that only shows, so that `npm test
    | tail -20` passes whatever the tests say; it is the only pipeline and the
    end of the command)."""
    bare = re.sub(r"\|&?\s*", "|", _QUOTED.sub("_", command.replace("\\\n", " ")).replace("||", ";"))
    parts = [p for p in re.split(r"&&|[;\n(){}]|(?<![<>])&(?!>)", bare) if p.strip()]
    piped = [p for p in parts if "|" in p]
    return any(_SHOWS.match(p.rpartition("|")[2]) for p in piped), piped == parts[-1:]


def execute(command: str, cwd: Path, project: Path | None, limit: float, tail: int = 6, tick=None, proof: bool = True) -> dict:
    """Run a shell command with a time limit; save all output; return a short
    digest. ``tick(seconds, log)`` is called while it runs (gates: a gate gets
    no keyboard either, so a question in it fails instead of waiting).
    ``proof``: the result is recorded as one, so a failure must show also when
    the command shortens its output with a pipe."""
    _stop_with_us()
    d = log_dir(project)
    d.mkdir(parents=True, exist_ok=True)
    log = d / f"{c.now().strftime('%Y%m%d-%H%M%S')}-{c.sha256_text(command)[:8]}.log"
    err = log.with_suffix(".err")
    start, timed_out = time.time(), False
    mark = f"{os.getpid()}-{log.stem}" if tick else ""
    env = {**os.environ, MARK: f"{os.environ.get(MARK, '')}/{mark}"} if tick else None  # a gate inside a gate carries both
    strict, alone = _shown_through(command) if proof and shutil.which("bash") else (False, False)
    with open(log, "wb") as so, open(err, "wb") as se:
        proc = subprocess.Popen(["bash", "-o", "pipefail", "-c", command] if strict else command, shell=not strict, cwd=str(cwd), stdout=so, stderr=se,
                                start_new_session=True, env=env, stdin=subprocess.DEVNULL if tick else None)
        _running[proc] = mark
        if tick:
            _goes_first(proc.pid)
        try:
            while True:
                left = limit - (time.time() - start)
                try:
                    code = proc.wait(timeout=max(0, min(left, TICK) if tick else left))
                    break
                except subprocess.TimeoutExpired:
                    if time.time() - start >= limit:
                        code, timed_out = 124, True
                        break
                    if tick:
                        tick(time.time() - start, log)
        finally:
            if timed_out or tick or proc.poll() is None:  # a server a gate started must not outlive it
                _stop(proc, mark)
            _running.pop(proc, None)
    # The last program had enough and closed the pipe (`… | head -1`), which Python says in words: no failure.
    if strict and (code == 141 or code in (1, 120) and b"BrokenPipeError" in err.read_bytes()):
        if not alone:  # but what follows it has not run
            return execute(command, cwd, project, max(1, limit - (time.time() - start)), tail, tick, proof=False)
        code = 0
    secs = time.time() - start
    streams = [f.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n") for f in (log, err)]
    err.unlink(missing_ok=True)
    out = streams[0] + streams[1]
    if timed_out:
        out += f"\n[stopped after {limit:g}s by its time limit]"
    c.write_text(log, f"$ {command}\n[exit {code} in {secs:.1f}s]\n{out}")
    # On success one stream only: the tail of stdout and stderr glued together
    # can put a stray "FAILED" from stderr under an "ok".
    shown = (streams[0] if streams[0].strip() else streams[1]).splitlines()[-3:] if code == 0 else failing_lines(out, tail)
    return {"exit": code, "seconds": round(secs, 1), "log": str(log), "lines": len(out.splitlines()), "timed_out": timed_out,
            "shown": [l[:240] for l in shown]}  # truncated, not re-spaced: output is shown as it was


def failing_lines(out: str, tail: int = 6) -> list[str]:
    """The first failures of a red run, which are usually the cause, and its end."""
    lines = out.splitlines()
    hits = [i for i, l in enumerate(lines) if ERROR_RE.search(l) and not PASS_RE.search(l)]
    keep = set(range(max(0, len(lines) - tail), len(lines)))
    for i in hits[:3]:
        keep.update(range(i, min(len(lines), i + 2)))
    idx = sorted(keep)
    if len(idx) > MAX_LINES:
        idx = idx[: MAX_LINES // 2] + idx[-MAX_LINES // 2:]
    shown, prev = [], None
    for i in idx:
        if prev is not None and i != prev + 1:
            shown.append("  …")
        shown.append(lines[i])
        prev = i
    return shown


def run_filtered(command: str, cwd: Path, project: Path | None, tail: int = 6, timeout: float | None = None,
                 default: float = DEFAULT_TIMEOUT, proof: bool = True) -> dict:
    """``execute`` with a learned limit, for commands that are not gates.

    Without an explicit ``timeout`` the command gets its timebox (engine/
    timebox.py): learned from its earlier runs, never above ``default``, and
    doubled after each timeout in a row. Each run is folded back in."""
    from . import timebox
    key, box = timebox.for_command(command, project, default, explicit=timeout)
    r = execute(command, cwd, project, box["limit"], tail, proof=proof)
    # Only a success says how long the work takes; a quick failure would pull
    # the timebox down and kill the fixed run (a timeout is censored).
    if r["exit"] == 0 or r["timed_out"]:
        timebox.observe(timebox.store_path(project), key, r["seconds"], timed_out=r["timed_out"], label=command)
    if r["timed_out"]:
        r["shown"].append(f"its limit was {box['basis']}; pass --timeout <seconds> to allow longer")
    return dict(r, timebox=box["limit"])


def print_digest(command: str, r: dict, lead: str = "") -> None:
    """How a command ended, in one line, then the lines that say why."""
    if r["exit"] == 0:
        word = "ok"
    elif r.get("timed_out"):
        word = "STOPPED by its time limit (exit 124)"
    else:
        word = f"FAILED (exit {r['exit']})"
    box = f" of a {r['timebox']:g}s timebox" if r.get("timebox") else ""
    say(f"{lead}{word} in {r['seconds']}s{box} · {r['lines']} lines · full output: {r['log']}")
    for l in r["shown"]:
        say("  " + l)


# ---------------------------------------------------------------- gates
def _git_file(project: Path, name: str) -> Path:
    """A file in this working folder's git directory: never committed, and
    present in repositories the brain does not manage."""
    return Path(project) / (br.out(project, "rev-parse", "--git-path", name) or f".git/{name}")


def gates_path(project: Path) -> Path:
    if br.is_brain(project):  # public, and without a .brain/ of its own
        return _git_file(project, "brain-gates.jsonl")
    return Path(project) / ".brain" / "log" / "gates.jsonl"


def head_commit(project: Path) -> str:
    return br.sha_of(project, "HEAD")


def tree_dirty(project: Path) -> bool:
    is_record = record_test(project)
    return any(not is_record(f) for _, f in br.changed(project))


GENERATED = re.compile(r"(^|/)(next-env\.d\.ts|[^/]+\.tsbuildinfo)$")  # tools rewrite these at every build


def aside_test(project: Path):
    """The function that knows the files no gate needs to look at: records of
    the work, its evidence (`paths.evidence`), what a build writes every time."""
    kept = (c.load_manifest(project).get("paths") or {}).get("evidence") or []
    kept = tuple(f"{str(k).strip('/')}/" for k in (kept if isinstance(kept, list) else [kept]) if str(k).strip("/"))
    is_record = record_test(project)
    return lambda path: is_record(path) or path.startswith(kept) or bool(GENERATED.search(path))


def places(g: dict) -> list[str]:
    """What a gate says it looks at (``files``): folders, files, patterns.
    Anything else than a list of names is no such word: then it looks at all."""
    named = g.get("files")
    if not isinstance(named, list) or not all(isinstance(p, str) for p in named):
        return []
    return [p.strip().removeprefix("./").strip("/") for p in named if p.strip().strip("./")]


def _in(path: str, named: list[str]) -> bool:
    return any(path == p or path.startswith(p + "/") or fnmatch.fnmatchcase(path, p) for p in named)


def work_id(project: Path, commit: str = "HEAD", g: dict | None = None) -> str:
    """The code at a commit as one short id, "" when git cannot say: every
    file a gate has to do with. The manifest counts without its live address,
    which says where to look, not what is right. Two commits with one id need
    the gates once, whatever their history. With a gate that names its files:
    only these, and every file that no gate names, for nobody else looks at
    it. The manifest is not among them, its command is compared by itself."""
    mine = places(g or {})
    others = [p for x in effective_gates(project) for p in places(x)] if mine else []
    r = br.run(project, "ls-tree", "-r", "-z", commit)
    if r.returncode != 0:
        return ""
    aside = aside_test(project)
    rows = []
    for row in r.stdout.split("\0"):
        path = row.partition("\t")[2]
        if not path or aside(path):
            continue
        if mine and (path == ".brain/project.json" or not _in(path, mine) and _in(path, others)):
            continue
        if path == ".brain/project.json":
            try:
                m = json.loads(br.out(project, "show", f"{commit}:{path}"))
                for k in ("live_url", "live_expect"):
                    m.get("release", {}).pop(k, None)
                row = json.dumps(m, sort_keys=True)
            except (ValueError, AttributeError):
                pass
        rows.append(row)
    return c.sha256_text("\0".join(rows))[:16]


def folder_tree(project: Path) -> str:
    """The files as they lie here, committed or not, as one git tree, "" when
    git cannot say. Not in it: what never gets committed, such as keys,
    installed folders and very large files."""
    if not tree_dirty(project):
        return br.out(project, "rev-parse", "--verify", "--quiet", "HEAD^{tree}")
    never = []
    for code, f in br.changed(project):
        path = Path(project) / f
        if f.endswith("/") or br.left_out(f) or (code == "??" and path.is_file() and path.stat().st_size > br.BIG):  # "/": a repository inside this one
            never.append(f)
    with tempfile.TemporaryDirectory(prefix="brain-index-") as d:
        index, own = Path(d) / "index", _git_file(project, "index")
        if own.is_file():
            shutil.copyfile(own, index)
        env = {**os.environ, "GIT_INDEX_FILE": str(index)}
        spec = "\n".join([".", *[f":(exclude,literal){f}" for f in never]]) + "\n"
        if br.run(project, "add", "-A", "--pathspec-from-file=-", env=env, text_in=spec).returncode != 0:
            return ""
        return br.run(project, "write-tree", env=env).stdout.strip()


def folder_id(project: Path) -> str:
    """``work_id`` of the files as they lie here, "" when unknown. A check
    tests these files: when they are committed afterwards as they are, the
    commit has this id and the result counts for it."""
    tree = folder_tree(project)
    return work_id(project, tree) if tree else ""


def rewritten(project: Path, before: str, late: bool = False) -> list[str]:
    """Work files that are no longer as they were at ``before``, a
    ``folder_tree`` from when a run started: the run saw a mix of the two.
    What git does not track counts as the run's own output, but with ``late``
    a new file beside files of the project counts too: the run may be green
    only because of it, and it would not go out."""
    after = folder_tree(project)
    if not before or not after or before == after:
        return []
    aside, new = aside_test(project), {f for code, f in br.changed(project) if code == "??"}
    r = br.run(project, "diff-tree", "-r", "-z", "--name-only", "--no-renames", before, after)
    names = [f for f in r.stdout.split("\0") if f and not aside(f)]
    if not late or not new.intersection(names):
        return [f for f in names if f not in new]
    there = set(br._names(br.out(project, "ls-tree", "-r", "-z", "--name-only", before)))
    folders = {f.rpartition("/")[0] for f in br._names(br.out(project, "ls-files", "-z"))}
    return [f for f in names if f not in new or (f not in there and f.rpartition("/")[0] in folders)]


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


_B = "BRAIN_NO_NETWORK=1 python3 "
# The brain's own gates. The quick ones first: a red one costs seconds.
BRAIN_GATES = [{"id": i, "kind": "command", "command": _B + f"bin/brain {i}"} for i in ("doctor", "lint", "items check")] + \
              [{"id": f"tests {n + 1} of 8", "kind": "command", "command": _B + f"tests/shard.py {n} 8", "parallel": True} for n in range(8)]
# Eight parts on a machine of four cores: the tests wait for a browser or a page most of the time; with four parts the cores stood idle at 88%.


def effective_gates(project: Path) -> list[dict]:
    """The manifest's gates, with an empty command gate filled from the
    project's own check (project_check)."""
    if br.is_brain(project):
        return BRAIN_GATES
    m = c.load_manifest(project)
    out = []
    for g in m.get("gates", []) if isinstance(m.get("gates"), list) else []:
        if isinstance(g, dict) and g.get("kind") == "command" and not (g.get("command") or "").strip():
            cmd = project_check(project)
            if cmd:
                g = dict(g, command=cmd, source="project check")
        out.append(g)
    return out


def gate_limit(g: dict) -> float:
    """A gate's own ``timeout``, else an hour. Never learned from earlier
    runs: a gate that had grown from 3 to 11 minutes was once killed for it."""
    t = g.get("timeout")
    return t if isinstance(t, (int, float)) and not isinstance(t, bool) and t > 0 else DEFAULT_TIMEOUT


def _run_gate(project: Path, g: dict, seen: dict, tick) -> dict:
    rec = {"gate": g.get("id"), "kind": g.get("kind"), "at": c.now_iso(), "session": c.session_id(), **seen}
    if places(g):
        rec["work"] = work_id(project, seen["commit"], g)
        if seen.get("files"):
            rec["files"] = work_id(project, seen["tree"], g)
    rec.pop("tree", None)
    if g.get("kind") != "command":
        return dict(rec, exit=None, note="manual gate: needs a person")
    if not (g.get("command") or "").strip():
        return dict(rec, exit=None, note="no command set in .brain/project.json yet")
    r = execute(g["command"], project, project, gate_limit(g), tick=lambda secs, log: tick(g["id"], secs, log))
    log = Path(r["log"])
    try:  # relative, so the record means the same on another machine
        log_ref = str(log.relative_to(Path(project)))
    except ValueError:
        log_ref = log.name
    rec.update({"command": g["command"], "exit": r["exit"], "seconds": r["seconds"], "log": log_ref, "_digest": r, "_limit": gate_limit(g)})
    if g.get("source"):
        rec["source"] = g["source"]
    if r["exit"] != 0:  # the log stays on this machine; why it failed goes with the record
        rec["shown"] = [c.clip(c.strip_secrets(l), 160) for l in r["shown"][:4]]
        if g.get("env_failures") is not None:
            j = judge_env(c.read_text(log), r["exit"], g)
            rec["failed_tests"] = j["failed"]
            if j["env_only"]:
                rec["env_only"] = True
                rec["env_failures"] = j["env"]
    return rec


def run_gates(project: Path, only: str | None = None, gates: list[dict] | None = None, stop: bool = False,
              loud: bool = False) -> tuple[int, list[dict]]:
    """Run the gates and record each. ``stop``: not past a red one. ``loud``:
    say what starts, once a minute that it still runs, and how it ended."""
    todo = [g for g in (effective_gates(project) if gates is None else gates) if not only or g.get("id") == only]
    began, spoke, still = time.time(), [time.time()], {}

    def tick(gid, secs, log):
        still[gid] = secs
        if loud and time.time() - spoke[0] >= PROGRESS:
            spoke[0] = time.time()
            say(f"still running after {_mins(time.time() - began)}: {', '.join(still)}")

    results, worst = [], 0
    if loud and any(g.get("command") for g in todo):
        say("until they end, change nothing in this folder: other work belongs in a folder of its own")
    while todo:
        n = next((i for i, g in enumerate(todo) if not g.get("parallel")), len(todo)) or 1
        batch, todo = todo[:n], todo[n:]
        tree = folder_tree(project)
        seen = {"commit": head_commit(project), "work": work_id(project), "dirty": tree_dirty(project)}
        if seen["dirty"]:
            seen.update(files=work_id(project, tree) if tree else "", tree=tree)
        if loud and any(g.get("command") for g in batch):
            last = max(_last_green(project, g) for g in batch)
            say(f"running {', '.join('gate ' + str(g.get('id')) for g in batch)}" + (f"; the last green run took {_mins(last)}" if last else ""))
        _holding(f"gate {', '.join(str(g.get('id')) for g in batch)}, output in {log_dir(project)}")
        if len(batch) == 1:
            done = [_run_gate(project, batch[0], seen, tick)]
        else:
            _stop_with_us()
            with ThreadPoolExecutor(len(batch)) as pool:
                done = list(pool.map(lambda g: _run_gate(project, g, seen, tick), batch))
        changed = rewritten(project, tree, late=True)
        for rec in done:
            still.pop(rec["gate"], None)
            if changed:  # it tested a mix of two versions, which proves neither
                rec.update(dirty=True, files="", changed=changed[:8])
            worst = worst or rec["exit"] or 0
            results.append(rec)
            c.append_jsonl(gates_path(project), {k: v for k, v in rec.items() if not k.startswith("_")})
            if loud:
                print_gate(rec)
        if changed and loud:
            say(f"changed here while the gates ran: {_list(changed)}. So this run proves neither version")
        if worst and stop:
            if todo:
                say("not run: " + ", ".join(str(g.get("id")) for g in todo))
            break
    return worst, results


def print_gate(rec: dict) -> None:
    if rec["exit"] is None:
        say(f"gate {rec['gate']}: {rec['note']}")
        return
    r = rec["_digest"]
    if r["exit"] == 0:
        say(f"gate {rec['gate']}: ok in {_mins(r['seconds'])}" + (f" · {c.clip(r['shown'][-1], 100)}" if r["shown"] else ""))
        return
    print_digest(rec["command"], r, f"gate {rec['gate']}: ")
    if r["timed_out"]:
        say(f"  the limit was {rec['_limit']:g} s; if the gate really needs longer, set its \"timeout\" (seconds) in .brain/project.json")
    if rec.get("env_only"):
        say("  only declared environment failures: " + "; ".join(f"{e['test']} ({e['reason']})" for e in rec["env_failures"]) +
            " (counted as the work's pass for learning; release still needs exit 0)")


def _mins(seconds: float) -> str:
    return f"{seconds:.0f} s" if 1 <= seconds < 90 else f"{seconds:.1f} s" if seconds < 90 else f"{seconds / 60:.0f} min"


# ---------------------------------------------------------------- what is proved
def _runs(project: Path, g: dict) -> list[dict]:
    """Every recorded run of this gate, oldest first: its own, and `brain
    check` runs of the same command from the project's folder."""
    from .orient import CHECKS
    rows = [r for r in c.read_jsonl(gates_path(project)) if r.get("gate") == g.get("id")]
    rows += [r for r in c.read_jsonl(Path(project) / CHECKS) if r.get("command") == g.get("command") and r.get("cwd") == "."]
    return sorted(rows, key=lambda r: str(r.get("at", "")))


def _last_green(project: Path, g: dict) -> float:
    """Seconds the last green run took, 0 when there was none."""
    return next((float(r["seconds"]) for r in reversed(_runs(project, g))
                 if r.get("exit") == 0 and isinstance(r.get("seconds"), (int, float))), 0.0)


def proof(project: Path, commit: str = "HEAD") -> tuple[list[tuple[dict, dict]], list[tuple[dict, str]]]:
    """([(gate, its green run on this very code)], [(gate, why it has none)])."""
    whole, green, open_ = work_id(project, commit), [], []
    ids: dict[str, str] = {}

    def on(r: dict) -> str:  # records from before the ``work`` field name a commit only
        if r.get("dirty"):  # it ran first, and exactly these files were committed afterwards, or not
            return str(r.get("files") or "")
        sha = str(r.get("commit") or "")
        if r.get("work") or not sha:
            return str(r.get("work") or "")
        if sha not in ids:
            ids[sha] = work_id(project, sha)
        return ids[sha]

    for g in effective_gates(project):
        if g.get("kind") != "command" or not (g.get("command") or "").strip():
            continue
        rows = _runs(project, g)[-40:]
        same = {whole, work_id(project, commit, g) if places(g) else whole} - {""}
        here = [r for r in rows if r.get("command", g["command"]) == g["command"] and on(r) in same]
        if here and here[-1].get("exit") == 0:
            green.append((g, here[-1]))
            continue
        name = f"gate {g.get('id')}"
        if not rows:
            why = f"{name} has never run"
        elif here and here[-1].get("env_only"):
            names = ", ".join(f"{e['test']} ({e['reason']})" for e in here[-1].get("env_failures") or [])
            why = f"{name} failed only on declared environment failures: {names}; release needs a real exit 0, so run it where those pass"
        elif here:
            r = here[-1]
            how = "was stopped by its time limit" if r.get("exit") == 124 else f"failed (exit {r.get('exit')})"
            why = f"{name} {how} on this code after {_mins(float(r.get('seconds') or 0))}, at {str(r.get('at'))[:16]}; log {r.get('log')}" \
                + "".join("\n     " + l for l in r.get("shown") or [])
        elif rows[-1].get("changed"):
            why = f"{name} last ran while files changed under it ({_list(rows[-1]['changed'], 3)}), so it proved neither version"
        elif rows[-1].get("dirty"):
            why = f"{name} ran with uncommitted changes, and other files were committed afterwards"
        else:
            why = f"{name} last ran on other code ({str(rows[-1].get('commit'))[:7]}, exit {rows[-1].get('exit')}); the work has changed since"
        open_.append((g, why))
    return green, open_


NO_GATE = ("no command gate is defined and no project check is recorded, so nothing proves this commit works; "
           "record one with `brain check smoke -- <command>`")


def green_at_head(project: Path) -> tuple[bool, list[str]]:
    """True when every command gate is green on exactly the committed code."""
    green, open_ = proof(project)
    why = [w for _, w in open_] if green or open_ else [NO_GATE]
    return (not why), why


# ---------------------------------------------------------------- is it live?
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
    if live and not expect:
        msg += "; which version it serves was not checked (release.live_expect names a text to look for, {commit} for the commit)"
    say(("live check: " if live else "LIVE CHECK FAILED: ") + msg)
    if not live:
        say("tell the owner this first, with click steps; do not keep polling")
        return 4
    return 0


def set_live(project: Path, url: str) -> str:
    """Record the address the released work is served at, as a commit of its
    own: "" or what is wrong."""
    if not re.match(r"https?://[^\s/]+\.[^\s]+$", url):
        return f"not an address: {url} (it starts with https://)"
    m = c.load_manifest(project)
    if (m.get("release") or {}).get("live_url") == url:
        return ""
    path = ".brain/project.json"
    if path in [f for _, f in br.changed(project)]:
        return f"{path} has uncommitted changes: commit them first"
    half = br.under_way(project)
    if half:
        return f"{half} is half done here; finish it or end it first, `git status` says how"
    m.setdefault("release", {})["live_url"] = url
    c.write_json(Path(project) / path, m)
    made = br.run(project, "commit", "-q", "--no-verify", "-m", "chore(brain): the live address", "--", path, env=br.identity_env(project))
    return "" if made.returncode == 0 else "the address was written but not committed: " + c.clip(made.stderr or made.stdout, 120)


# ---------------------------------------------------------------- one at a time
_held: list = []


@contextlib.contextmanager
def only_one(project: Path, what: str):
    """True while no other gate run or release works in this folder. The lock
    ends with its process, however that ends."""
    path = _git_file(project, "brain-release.lock")
    with open(path, "a+", encoding="utf-8") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            now = c.read_json(path, {}) or {}
            say(f"already running here: {now.get('what', 'a release')}, started {str(now.get('at', 'a moment ago'))[:16]}, now at {now.get('now', 'its start')}. "
                "Its own output will say how it ended; wait for it, nothing was started")
            yield False
            return
        _held[:] = [f, {"what": what, "at": c.now_iso(), "pid": os.getpid()}]
        _holding("its start")
        try:
            yield True
        finally:
            _held.clear()


MERGE = "a merge"
MERGING = "a merge is being checked in this folder, and this would put it on the server before its check has passed"


CHECK_LOCK = "brain-check.lock"


@contextlib.contextmanager
def checking(project: Path):
    """While a recorded check runs, nothing of the brain's rewrites the files
    it looks at. Several checks may run at once, also beside a release."""
    path = _git_file(project, CHECK_LOCK)
    if not path.parent.is_dir():  # no git repository
        yield
        return
    with open(path, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        yield


def running(project: Path) -> str:
    """What works in this folder at the moment ("a release", "a merge", "a check"), or ""."""
    for name in ("brain-release.lock", CHECK_LOCK):
        path = _git_file(project, name)
        if not path.exists():
            continue
        with open(path, "a+", encoding="utf-8") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return "a check" if name == CHECK_LOCK else str((c.read_json(path, {}) or {}).get("what") or "a release")
    return ""


def _holding(now: str) -> None:
    """What the run that holds the lock is doing, for whoever asks."""
    if _held:
        f, info = _held
        f.seek(0)
        f.truncate()
        f.write(json.dumps(dict(info, now=now)))
        f.flush()


# ---------------------------------------------------------------- release
ROUNDS = 3        # full or fast checks, and lost pushes, before it says what to do
LONG = 300        # seconds; what takes longer for every change is worth splitting
FOREGROUND = 480  # seconds; a chat's command is ended after 10 minutes unless it runs in the background
AGAIN = "BRAIN release --run-gates --push"


def _list(files: list[str], n: int = 5) -> str:
    return ", ".join(files[:n]) + (f" (+{len(files) - n})" if len(files) > n else "")


def _files(project: Path, a: str, b: str) -> set[str]:
    """The work that differs between two commits. When git cannot say, a name
    that both sides share, so the caller takes them for overlapping."""
    r = br.run(project, "diff", "--name-only", "-z", "--no-renames", a, b)
    if r.returncode != 0:
        return {"(git could not compare)"}
    is_record = record_test(project)
    return {f for f in r.stdout.split("\0") if f and not is_record(f)}


def take_main(project: Path, ref: str, branch: str) -> tuple[str, set[str], set[str]]:
    """Merge what others put on the release branch: (problem, their files,
    their files that this branch changed too)."""
    before, tip = br.sha_of(project, "HEAD"), br.sha_of(project, ref)
    if not tip or br.contains(project, before, tip):
        return "", set(), set()
    br.related(project, before, tip)  # a cloud clone may lack the common past
    start = br.out(project, "merge-base", before, tip)
    ok, why = br.merge(project, ref)
    if not ok:
        return (f"{branch} has {br.out(project, 'rev-list', '--count', f'{before}..{tip}')} commit(s) this branch lacks and they do not merge: {why}. "
                f"The merge was undone. Do it by hand: `git merge {ref}`, settle those files, commit, then `{AGAIN}`"), set(), set()
    theirs = _files(project, start, tip)
    both = theirs & _files(project, start, before)
    say(f"merged {branch} into this branch first: {len(theirs)} file(s) of other chats" + (f", {len(both)} of them changed here too: {_list(sorted(both))}" if both else ""))
    return "", theirs, both


def prove(project: Path, run: bool) -> bool:
    """The gates on the committed code; one that is already green on it is
    named, not run again. True when all are green."""
    green, open_ = proof(project)
    if not green and not open_:
        say(f"refusing to release: {NO_GATE}")
        return False
    for g, r in green:
        say(f"gate {g['id']}: already green on {'its files' if places(g) else 'this code'}, {str(r.get('at'))[:16]} on {str(r.get('commit'))[:7]}"
            + (f" in {_mins(float(r['seconds']))}" if r.get("seconds") else "") + "; not run again")
    if not open_:
        return True
    if not run:
        say("refusing to release: no recorded green gate for this code")
        for _, w in open_:
            say(" - " + w)
        say(f"run them with `{AGAIN}`")
        return False
    gates = [g for g, _ in open_]
    parallel = [_last_green(project, g) for g in gates if g.get("parallel")]
    expected = sum(_last_green(project, g) for g in gates if not g.get("parallel")) + max(parallel, default=0)
    if expected > FOREGROUND:
        say(f"this takes about {_mins(expected)}, longer than a chat's command may run in the foreground (10 min): start it in the background with `timeout` 7200000")
    if not br.is_brain(project):
        for g in gates:
            if not places(g) and _last_green(project, g) > LONG:
                say(f"gate {g['id']} takes that long for every change, however small. Split, a release runs only what the change touches: in `gates` of "
                    '.brain/project.json one entry for each part, {"id", "kind": "command", "command", "files": [the folders it looks at, shared ones too], '
                    '"parallel": true where they do not disturb each other}, quick ones first; a file that no list names counts for all of them')
    return _passed(project, gates, f"a gate is red on {head_commit(project)[:7]}")


def _passed(project: Path, gates: list[dict], red: str) -> bool:
    """Run them: True when all are green on files that stayed the same. A
    version that was committed meanwhile is for the next round to prove."""
    worst, results = run_gates(project, gates=gates, stop=True, loud=True)
    if worst:
        say(f"refusing to release: {red}. Nothing was pushed. Fix it, commit, then `{AGAIN}`")
        return False
    now = {f for _, f in br.changed(project)}
    half = sorted({f for r in results for f in r.get("changed") or [] if f in now})
    if half:
        say(f"refusing to release: {_list(half)} changed or appeared while the gates ran and is not committed, so they did not test what would go out. Nothing was pushed. "
            f"Commit the change or put the file back, then `{AGAIN}`. A file that a gate itself writes belongs in .gitignore, or its folder in "
            "`paths.evidence` of .brain/project.json")
    return not half


def unproved(project: Path) -> str:
    """The gates no release can run by itself: they must not pass for green."""
    rows = [f"{g.get('id')} ({'needs a person' if g.get('kind') != 'command' else 'has no command'})" for g in effective_gates(project)
            if g.get("kind") != "command" or not (g.get("command") or "").strip()]
    return f"; not run: {', '.join(rows)}" if rows else ""


def fast_check(project: Path) -> bool:
    """The last resort when main keeps moving: after a clean merge of files
    nobody changed here, on code whose gates are green, the project's fast
    check, or nothing when it has none."""
    cmd = str((c.load_manifest(project).get("commands") or {}).get("check_fast") or "").strip()
    if not cmd:
        say("main moved each time the gates ran. They passed on this branch and the merged files are other ones: this time they do not run again")
        return True
    say("main moved each time the gates ran. They passed on this branch and the merged files are other ones: this time only the fast check runs")
    return _passed(project, [{"id": "check_fast", "kind": "command", "command": cmd}], "the fast check is red after merging main")


RACE = re.compile(r"non-fast-forward|fetch first|cannot lock ref|failed to update ref|stale info", re.I)
REFUSALS = [
    (r"GH009|push protection|cannot contain secrets",
     "the service found a key in the commits. Take it out of the commits and replace it with a new one"),
    (r"protected branch|GH006|GH013|rule violation|repository rule",
     "a rule on the service protects this branch. In the repository on GitHub: Settings, Rules (or Branches), the rule for this branch: allow Claude's app to push, or remove the rule"),
    (r"\b40[13]\b|denied|not authorized|authentication|could not read username",
     "Claude has no write access to this branch. On GitHub: Settings, Applications, Claude, Configure: give it this repository with write access"),
    (r"hook declined", "a rule on the server refuses this branch: whoever runs the server must allow this push"),
]


def push_main(project: Path, sha: str, branch: str) -> tuple[str, str]:
    """Push one commit to the release branch and read it back: ("done" |
    "moved" | "refused" | "hook" | "unsure", words)."""
    r = br.run(project, "push", "origin", f"{sha}:refs/heads/{branch}", timeout=900)
    problem = br.fetch(project)
    tip = br.sha_of(project, f"origin/{branch}")
    if problem:
        return ("unsure" if r.returncode == 0 else "refused"), c.clip(r.stderr, 300) if r.returncode else problem
    if br.contains(project, tip, sha):  # also when the answer to the push was lost on the way
        return "done", "" if tip == sha else f"{branch} has moved on since, to {tip[:7]}"
    if (tip and not br.contains(project, sha, tip)) or (r.returncode and RACE.search(r.stderr)):
        return "moved", ""
    if r.returncode == 0:
        return "unsure", f"the push was accepted, but origin/{branch} is at {tip[:7] or 'nothing'}"
    if _git_file(project, "hooks/pre-push").is_file() and "rejected]" not in r.stderr and "remote:" not in r.stderr and "failed to push some refs" in r.stderr:
        lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and not l.startswith("error: failed to push")]
        return "hook", "\n".join("  " + l[:200] for l in failing_lines("\n".join(lines)))
    lines = [l.strip() for l in r.stderr.splitlines() if l.strip() and not re.match(r"\s*(To |error: failed to push|hint:)", l)]
    return "refused", c.clip(" | ".join(lines) or r.stderr, 500)


RELEASES = ".brain/log/releases.jsonl"  # every version main has held: what "go back" chooses from


def _released(project: Path, ref: str) -> list[str]:
    """The rows of the releases that are on the release branch."""
    r = br.run(project, "show", f"{ref}:{RELEASES}")
    return [l for l in r.stdout.splitlines() if l.strip()] if r.returncode == 0 else []


def _rows(text: str) -> list[dict]:
    from .orient import parse_checks
    return parse_checks(text)


def drop_unreleased(project: Path, ref: str) -> None:
    """A release that was cut off before its push left its row here: take it
    out, or "go back" could choose a version that nobody ever had."""
    path = Path(project) / RELEASES
    if path.is_file():
        rows, known = path.read_text(encoding="utf-8").splitlines(), set(_released(project, ref))
        # Earlier versions wrote the row after the push: it stands only here, and its commit is on the release branch.
        went_out = lambda l: any(br.contains(project, ref, sha) for r in _rows(l) for sha in [br.sha_of(project, str(r.get("commit") or ""))] if sha)
        kept = [l for l in rows if l in known or went_out(l)]
        if len(kept) != len(rows):
            c.write_text(path, "".join(l + "\n" for l in kept))


def record_release(project: Path, branch: str, tested: str, was: str) -> str:
    """The records of a release, committed so that they go out with it.
    ``was``: what the release branch held until now, "" when nothing. "Go
    back" needs it: other chats and scheduled jobs put versions there that no
    row names."""
    from .state import write_status
    back = br.out(project, "log", "-1", f"--format=%(trailers:key={BACK_TO},valueonly)", f"--grep=^{BACK_TO}: ", f"{was}..{tested}" if was else tested)
    c.append_jsonl(Path(project) / RELEASES, {"at": c.now_iso(), "commit": tested, "was": was, "branch": branch, "session": c.session_id(),
                                              # Taken back is only what main held last; a "go back" that he cancelled before its release is none.
                                              **({"back": back} if back and was and br.contains(project, was, back) and files_id(project, back) != files_id(project, was) else {})})
    write_status(project)
    return commit_records(project, f"chore(brain): release to {branch}")[1]


def unrecord_release(project: Path, tested: str, sha: str) -> None:
    """The push did not land: take the release row back, keep the gates'."""
    if sha != tested and br.sha_of(project, "HEAD") == sha:
        br.run(project, "reset", "-q", "--soft", tested)
    path = Path(project) / RELEASES
    c.write_text(path, "".join(path.read_text(encoding="utf-8").splitlines(keepends=True)[:-1]))
    commit_records(project)


# ---------------------------------------------------------------- going back
STAYS = (".brain", "NEEDS_YOU.md", "STATUS.md", "CLAUDE.md", ".claude", ".gitignore")  # his words, the records and how the chats work
BRAIN_STAYS = (*(z.rstrip("/") for z in c.LEARNED_ZONE), ".claude/rules/owner.md", "NEEDS_YOU.md")  # in the brain CLAUDE.md, the skills and the hooks are the work: they belong to the engine
UNRELEASED = 8  # so many pieces of unreleased work are named when he goes back
BACK_TO = "Back-To"  # the line in the commit that says which version it brought back


def _stays(project: Path) -> tuple[str, ...]:
    return BRAIN_STAYS if br.is_brain(project) else STAYS


def files_id(project: Path, commit: str) -> str:
    """The version of the project at a commit, without what stays when he
    goes back. Two commits with one id are the same version to him."""
    stays = _stays(project)
    inside = tuple(f"{s}/" for s in stays)
    rows = [(l, l.partition("\t")[2]) for l in br._names(br.out(project, "ls-tree", "-r", "-z", commit))]
    return c.sha256_text("\0".join(l for l, f in rows if f not in stays and not f.startswith(inside)))


def _only_begun(project: Path, commit: str) -> bool:
    """Nothing but a read-me: the start of a project is no version of it."""
    names = [l.partition("\t")[2] for l in br._names(br.out(project, "ls-tree", "-z", commit))]
    return all(n in STAYS or re.fullmatch(r"(?i)(readme|licen[cs]e)(\.\w+)?|\.gitattributes", n) for n in names)


def go_back(project: Path, branch: str, to: str = "") -> int:
    """Bring the files back as an earlier release had them, in one new commit
    on this branch. Merges make ``git revert`` of a range fail, so the files
    are taken from that commit; nothing is erased, and what is in ``_stays``
    stays as it is now. Without ``to``: what the release branch held before
    the first release of the files it has today, so "go back" said again goes
    further back and never to the version he has just rejected. Where no
    record says what that was, nothing is chosen: in two real projects the
    release before on record was a month of work ago."""
    from . import orient, said
    dirty = [f for _, f in br.changed(project) if not record_test(project)(f)]
    if dirty:
        say(f"refusing: uncommitted changes in {_list(dirty)}. Commit them first, so that nothing is lost")
        return 1
    br.fetch(project)
    if br.sha_of(project, f"origin/{branch}"):
        drop_unreleased(project, f"origin/{branch}")
    # What others released comes in first: else the release afterwards merges it, and with it the version he rejected.
    problem = commit_records(project)[1] or take_main(project, f"origin/{branch}", branch)[0]
    if problem:
        say("not done: " + problem.replace(AGAIN, "BRAIN release --back" + (f" {to}" if to else "")))
        return 1
    work = [":(top)", *(f":(top,exclude){f}" for f in _stays(project))]
    now = br.sha_of(project, f"origin/{branch}") or br.sha_of(project, branch) or head_commit(project)
    ids: dict[str, str] = {}

    def version(sha: str) -> str:
        if sha not in ids:
            ids[sha] = files_id(project, sha)
        return ids[sha]
    rows = []  # newest first: (day and hour, commit, row)
    for _, _, r in sorted(((str(r.get("at")), i, r) for i, r in enumerate(_rows(c.read_text(Path(project) / RELEASES)))), key=lambda x: x[:2], reverse=True):
        sha = br.sha_of(project, str(r.get("commit") or "")) if r.get("commit") else ""
        if sha:
            rows.append((said.miami(str(r.get("at"))), sha, r))
    at = max((i for i, x in enumerate(rows) if version(x[1]) == version(now)), default=-1)

    def versions(part: list) -> list[tuple[str, str]]:
        found, seen = [], {version(now)}
        for t, s, _ in part:
            if version(s) not in seen:
                seen.add(version(s))
                found.append((t, s))
        return found
    older, newer = versions(rows[at + 1:]), versions(rows[:max(at, 0)])
    here = rows[at][2] if at >= 0 else {}
    # What a "go back" replaced is newer than what it brought back, also when that is on record only since then.
    last = rows[0][2] if rows else {}
    gone = br.sha_of(project, str(last.get("was") or "")) if last.get("back") else ""
    if gone and version(gone) != version(now) and (at < 0 or here.get("back") or version(gone) not in {version(s) for _, s in older}):
        entry = next(((t, s) for t, s, _ in rows if version(s) == version(gone)), (said.miami(br.out(project, "log", "-1", "--format=%cI", gone)), gone))
        kept = str(last["back"])  # what came after it went with it: another chat may have released on top of the version he rejected
        undone = {version(s) for _, s, _ in rows if br.contains(project, gone, s) and not br.contains(project, kept, s)} | {version(gone)}
        newer = [entry, *(x for x in older if version(x[1]) in undone - {version(gone)}), *(x for x in newer if version(x[1]) != version(gone))]
        older = [x for x in older if version(x[1]) not in undone]
    else:
        gone = ""

    def others(but: str = "", words: str = "other releases on record" if to else "releases before that one") -> None:
        """The other versions he may mean, each with the commit to pass."""
        for text, part in ((words, older), ("newer ones, for \"no, bring it back\"", newer)):
            part = [x for x in part if version(x[1]) != but][:5]
            if part:
                say(f"{text} (`BRAIN release --back <commit>`):")
            for t, s in part:
                say(f"  {s[:9]}  {t}  {c.clip(br.out(project, 'log', '-1', '--format=%s', s), 70)}" + (" (the one just taken back)" if gone and version(s) == version(gone) else ""))

    def day(sha: str) -> str:
        return next((t for t, s, _ in reversed(rows) if version(s) == version(sha)), said.miami(br.out(project, "log", "-1", "--format=%cI", sha)))

    def named(sha: str) -> bool:
        """The records say that this version was a release."""
        held = (br.sha_of(project, str(r[k])) for k in ("commit", "was", "back") for _, _, r in rows if r.get(k))
        return any(s and version(s) == version(sha) for s in held)
    if to:
        target = br.sha_of(project, to)
        if not target:
            say(f"there is no commit {to} here")
            return 1
    elif "was" in here and (not here["was"] or _only_begun(project, str(here["was"]))):
        say(f"what is on {branch} now is the first release: there is none before it")
        others()
        return 1
    else:
        target = br.sha_of(project, str(here.get("was") or "")) if here.get("was") and not here.get("back") else ""
    if not target:
        say(f"no record says what {branch} held before this version, so nothing was changed. Take the one he means by its day and pass it: `BRAIN release --back <commit>`")
        others(words="releases on record")
        say("a line below can be a step in the middle of some chat's work, which nobody released like that")
        say(f"the last changes on {branch}, whoever made them:")
        for l in br.out(project, "log", "-15", "--format=%h%x09%cI%x09%s", now, "--", *work).splitlines():
            sha, when, subject = (l.split("\t", 2) + ["", ""])[:3]
            say(f"  {sha}  {said.miami(when)}  {c.clip(subject, 70)}")
        return 1
    when, short = day(target), target[:7]
    if version(target) == files_id(project, "HEAD"):
        say(f"{branch} has the files of {when} ({short}) already" if version(target) == version(now) else
            f"this branch already has the files of {when} ({short}); they are not released yet: `{AGAIN}`")
        others(version(target))
        return 0
    was, released = head_commit(project), named(target)
    lost = _unreleased(project, now, target, work) if files_id(project, "HEAD") != version(now) else []
    files = [f for f in br._names(br.out(project, "diff", "--name-only", "-z", "HEAD", target, "--", *work))]
    r = br.run(project, "restore", f"--source={target}", "--staged", "--worktree", "--", *work, timeout=300)
    if r.returncode == 0:
        subject = f"Back to the release of {when} ({short})" if released else f"Back to commit {short} of {when}"
        # From here on the brain runs its older command, which may know less about what has to stay.
        body = ["-m", f"To bring the newer version back: `git revert --no-edit` with this commit, then `{AGAIN}` with `--brain`. The older `--back` can erase rules he gave since."] * br.is_brain(project)
        r = br.run(project, "commit", "-q", "--no-verify", "-m", subject, *body, "-m", f"{BACK_TO}: {target}", env=br.identity_env(project))
    if r.returncode != 0:
        br.run(project, "restore", "--source=HEAD", "--staged", "--worktree", "--", *work, timeout=300)
        say(f"not done: {c.clip(r.stderr or r.stdout, 200)}")
        return 1
    made = head_commit(project)
    _features_of(project, target)
    what = f"as released on {when} ({short})" if released else \
        f"as in commit {short} of {when}, which no release names: look at it closely, parts of other chats may be missing in it"
    notes = Path(project) / ".brain" / "DECISIONS.md"
    if lost and c.is_managed(project):  # the next chat has only this to find it by
        have = c.read_text(notes)
        names = "; ".join(l.replace("|", "/") for l in lost[-UNRELEASED:])
        c.write_text(notes, have + ("" if have.endswith("\n") or not have else "\n") +
                     f"| - | {c.today()} | Going back to the files of {when} ({short}) also put aside {len(lost)} piece(s) of work that were never released: {names} | "
                     "to bring one back, once this is released: `git cherry-pick <commit>`, for a merge `git cherry-pick -m 1 <commit>` | open |\n")
    commit_records(project)
    say(f"the files are again {what}. {len(files)} changed: {_list(files)}. What was here before is commit {was[:7]}; "
        f"nothing is erased. Look at it, then `{AGAIN}`")
    if lost:
        say(f"{len(lost)} piece{'s' if len(lost) > 1 else ''} of work on this branch {'were' if len(lost) > 1 else 'was'} never released and "
            f"{'are' if len(lost) > 1 else 'is'} out of sight now too, the oldest first" + (f" (the newest {UNRELEASED} of them; all: `git log --first-parent --oneline {now[:9]}..{was[:9]}`)" if len(lost) > UNRELEASED else "") + ":")
        for l in lost[-UNRELEASED:]:
            say("  " + l.replace(" ", "  ", 1))
        say("to bring one back, after this is released, `git cherry-pick <commit>`, or `git cherry-pick -m 1 <commit>` for a merge" +
            (". The list is in .brain/DECISIONS.md too. A conflict in the records alone (.brain, STATUS.md, NEEDS_YOU.md) is none of the work: "
             "`git checkout --ours -- <those files>`, `git add` them, `git -c core.editor=true cherry-pick --continue`" if c.is_managed(project) else ""))
    if br.is_brain(project):
        say(f"to bring the newer version back later: `git revert --no-edit {made[:9]}`, then `{AGAIN}`, not `BRAIN release --back`. That is the older command now, and it can erase rules he gave since")
    then, today = (_gate_commands(orient.show(project, ref, ".brain/project.json")) for ref in (target, ""))
    if then and then != today:
        say(f"note: that version was released with other gates ({c.clip('; '.join(then), 160)}). When one of today's cannot run on it because its script came later, "
            "put the old command back in .brain/project.json and commit")
    others(version(target))
    return 0


def _unreleased(project: Path, now: str, target: str, work: list[str]) -> list[str]:
    """The work of this branch that is neither on the release branch nor in
    the version that comes back, oldest first, as "id subject". A merged part
    of another chat is one line; a merge of the release branch brings nothing
    of its own."""
    out = []
    for l in br.out(project, "log", "--first-parent", "--reverse", "--format=%h%x09%P%x09%s", "--invert-grep", f"--grep=^{BACK_TO}: ",
                    "HEAD", "--not", now, target).splitlines():
        sha, parents, subject = (l.split("\t", 2) + ["", ""])[:3]
        others = parents.split()[1:]
        # Asked commit by commit: a log limited to some files leaves out a merge whose own start is released already.
        if not any(br.contains(project, now, p) for p in others) and br.run(project, "diff", "--quiet", f"{sha}^", sha, "--", *work).returncode:
            out.append(f"{sha} {c.clip(subject, 70)}" + (" (a merge)" if others else ""))
    return out


def _gate_commands(manifest: str | None) -> list[str]:
    try:
        return [str(g.get("command") or "") for g in json.loads(manifest or "{}").get("gates") or [] if isinstance(g, dict)]
    except (ValueError, AttributeError):
        return []


def _features_of(project: Path, target: str) -> None:
    """The code is the one of ``target`` again, so its features pass or fail
    as they did there: what was built since may not go on passing, and what
    came back does not have to be proven a second time."""
    from . import orient
    then = {str(f.get("id")): f for f in orient.parse_features(orient.show(project, target, orient.FEATURES))}
    path = Path(project) / orient.FEATURES
    data = c.read_json(path, None)
    before = json.dumps(data)
    for f in (data.get("features", []) if isinstance(data, dict) else data if isinstance(data, list) else []):
        old = then.get(str(f.get("id")), {}) if isinstance(f, dict) else {}
        if isinstance(f, dict) and f.get("passes") is True and old.get("passes") is not True:
            f["passes"] = False
        elif old.get("passes") is True and old.get("check") == f.get("check"):
            f["passes"] = True
    if json.dumps(data) != before:
        c.write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def land(project: Path, branch: str, run: bool, push: bool, kind: str = "project") -> tuple[int, str]:
    """Bring this branch to the release branch: (exit code, commit pushed).

    In this order: the tree is clean, what others released is merged, nothing
    in it looks like a key, the gates prove the result, one push. When
    the release branch moved in the meantime it starts again: two parts that
    are each green can break each other without sharing a file. ``kind``:
    project (gates and records), brain (gates), plain (a repository the brain
    does not manage: neither)."""
    remote = br.has_remote(project)
    if not br.sha_of(project, "HEAD"):
        say("refusing: this repository has no commit yet")
        return 1, ""
    if not remote and kind == "project":
        say("refusing to release: this project has no remote, so there is no place to release to")
        return 1, ""
    ref = f"origin/{branch}" if remote else f"refs/heads/{branch}"
    # A repository without the brain has no records: its STATUS.md is its owner's.
    is_record = record_test(project) if kind != "plain" else (lambda f: f.startswith(".brain/"))
    fine, rounds, races = "", 0, 0  # fine: the code that may go out, as work_id
    how, looked, searched = "", False, ("", "")

    def key_goes_out(sha: str, tip: str) -> bool:
        """Says why not when this commit would bring a live key, or when nobody can tell."""
        nonlocal searched
        if not remote or searched == (sha, tip):
            return False
        try:
            keyed = leaks.found(project, tip, sha)
        except leaks.Unsure as e:
            say(f"refusing to release: whether a live key would go out could not be looked at to the end ({e}). Nothing was pushed. Run `{AGAIN}` again")
            return True
        if keyed:
            say(f"refusing to release: {_list(keyed, 40)} would bring a live key along. Nothing was pushed. Take it out, commit, then `{AGAIN}`: the code reads a key from an "
                "environment variable, and one that was written down counts as leaked, so he has to replace it where it comes from (NEEDS_YOU.md)"
                + (". The commits named are only here yet: undo them with `git reset --soft <the commit before>` and commit again without the key" if any(" (commit " in k for k in keyed) else "")
                + ". Only made up, for a test? Put it together from two parts in the test, or name the file in `release.harmless` of .brain/project.json")
            return True
        searched = (sha, tip)
        return False
    while True:
        status = br.run(project, "status", "--porcelain")
        if status.returncode != 0:
            say(f"refusing to release: git cannot read this folder ({c.clip(status.stderr, 120)})")
            return 1, ""
        dirty = [f for _, f in br.changed(project) if not is_record(f)]
        if dirty and not rounds:
            say(f"refusing: uncommitted changes in {_list(dirty)}. Commit them (or add them to .gitignore), then `{AGAIN}`")
            return 1, ""
        problem = br.fetch(project)
        behind = not br.contains(project, "HEAD", br.sha_of(project, ref) or "HEAD")
        if kind == "project" and not looked and not problem:
            drop_unreleased(project, ref)
        if kind != "plain" and (behind or not looked):  # git merges only into a clean folder; the records of the gates wait for the release's own
            trouble = commit_records(project)[1]
            if trouble:
                say(f"refusing to release: the brain's records could not be committed ({trouble})")
                return 1, ""
        looked = True
        if problem:
            say(f"refusing to release: could not reach origin, so what is on {branch} is unknown ({problem}). Nothing was pushed; try again later")
            return 1, ""
        head, tip, work = br.sha_of(project, "HEAD"), br.sha_of(project, ref), work_id(project)
        if tip and br.contains(project, tip, head):
            say(f"nothing to release: everything committed here is already in {branch} ({tip[:7]})")
            return 0, ""
        if not push and not run and tip and not br.contains(project, head, tip):
            say(f"{branch} has commits this branch lacks; they are merged and checked first by `{AGAIN}`")
            return 1, ""
        problem, theirs, both = take_main(project, ref, branch)
        if problem:
            say("refusing to release: " + problem)
            return 1, ""
        now = work_id(project)
        if not now:
            say("refusing to release: git cannot list the files of this commit")
            return 1, ""
        if kind == "plain":
            how = "not a managed project, so no brain gates"
            if both:
                say(f"nothing checked the two together: run the project's own check, then `{AGAIN}` once more")
                return 1, ""
        elif tip and now == work_id(project, tip):
            how = f"only records and settings; the code is what {branch} already had"
        elif now != fine:
            if rounds == ROUNDS:
                say(f"not released: the code changed again each of the {ROUNDS} times it was checked, so other chats are releasing now. "
                    f"Nothing was pushed and all their work is merged here. Let them finish, then `{AGAIN}`")
                return 1, ""
            if key_goes_out(br.sha_of(project, "HEAD"), tip):  # before the gates: they can take half an hour
                return 1, ""
            rounds += 1
            light = rounds == ROUNDS and fine and fine == work and not both and not any(f.startswith(".brain/") for f in theirs)
            if not (fast_check(project) if light else prove(project, run)):
                return 1, ""
            how = "gates green"
            if light:
                fast = (c.load_manifest(project).get("commands") or {}).get("check_fast")
                how += " before the last merge of other files, which nothing " + ("but the fast check has tested" if fast else "has tested together")
            how += ("" if kind == "brain" else unproved(project))
            if work_id(project) == now:
                fine = now
            continue  # look at the release branch again: a gate takes time
        tested = br.sha_of(project, "HEAD")
        if not push:
            say(f"ready to release {tested[:7]} to {branch}: " + how + ". Run again with --push to push")
            return 0, ""
        if dirty:
            say(f"note: changed while this ran and not in this release: {_list(dirty)}")
        if key_goes_out(tested, tip):
            return 1, ""
        books_only = how.startswith("only records")  # no version of its own: nobody goes back to it
        problem = "" if kind != "project" else commit_records(project)[1] if books_only else record_release(project, branch, tested, tip)
        if problem:
            say(f"refusing to release: its records could not be committed ({problem})")
            return 1, ""
        sha = br.sha_of(project, "HEAD")
        if not remote:
            return _land_here(project, sha, branch)
        end, words = push_main(project, sha, branch)
        if end == "done":
            _after(project, sha, branch, words, how)
            return 0, sha
        if end == "unsure":
            say(f"NOT confirmed: {words}. Check with `git fetch origin {branch} && git log -1 origin/{branch}` before saying it is released")
            return 1, ""
        if kind == "project" and not books_only:
            unrecord_release(project, tested, sha)
        if end == "moved":
            races += 1
            if races < ROUNDS:
                continue
            say(f"not released: another chat pushed to {branch} first, {ROUNDS} times. Nothing is lost; run `{AGAIN}` again")
            return 1, ""
        if end == "hook":  # it is the project's own guard, so nothing goes around it
            say(f"NOT released: this project's own check before every push refused. It said:\n{words}\nFix what it names, commit, then `{AGAIN}`")
            note = br.snapshot(project)
            if note:
                say(note)
            return 1, ""
        say(f"NOT released: the push to {branch} was refused. The service said: {words}")
        fix = next((t for p, t in REFUSALS if re.search(p, words, re.I)), "")
        if fix:
            say(f"what he would have to change: {fix}. Then `{AGAIN}`")
        me = br.current_branch(project)
        if me and me != branch and br.run(project, "push", "-q", "-u", "origin", me, timeout=300).returncode == 0:
            say(f"the work itself is safe on the remote, on {me}")
        return 1, ""


def _after(project: Path, sha: str, branch: str, words: str, how: str) -> None:
    """Say it, and bring this chat's branch and the local copy to the same commit."""
    say(f"released {sha[:7]} to {branch} and read back from the remote ({how})" + (f"; {words}" if words else ""))
    me = br.current_branch(project)
    if me and me != branch:
        if br.run(project, "push", "-q", "-u", "origin", me, timeout=300).returncode != 0:
            say(f"note: the branch {me} on the remote holds other commits and was left as it is")
        if br.sha_of(project, f"refs/heads/{branch}"):
            br.run(project, "fetch", "-q", ".", f"origin/{branch}:refs/heads/{branch}")  # only forward
            own = br.out(project, "rev-list", "--count", f"origin/{branch}..refs/heads/{branch}")
            if own not in ("", "0"):
                say(f"note: the local {branch} has {own} commit(s) that are on no remote and not in this release: `git log origin/{branch}..{branch}`")


def _land_here(project: Path, sha: str, branch: str) -> tuple[int, str]:
    if br.current_branch(project) != branch:
        r = br.run(project, "fetch", "-q", ".", f"HEAD:refs/heads/{branch}")
        if r.returncode != 0:
            say(f"not released: the local {branch} could not be moved ({c.clip(r.stderr, 160)})")
            return 1, ""
    say(f"released {sha[:7]} to {branch} on this machine only: the repository has no remote to push to")
    return 0, sha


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
    r = run_filtered(command, cwd, project, args.tail, args.timeout, proof=False)  # for looking around
    print_digest(command, r)
    return r["exit"]


def cmd_gate(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    with only_one(project, "a gate run") as free:
        if not free:
            return 3
        worst, results = run_gates(project, args.id, loud=True)
    if not results:
        print(f"no gate {'named ' + args.id if args.id else 'defined'} in .brain/project.json")
        return 1
    for d in diff_detectors(project):
        print("check this before calling it done:", d)
    if any(r.get("dirty") for r in results if r["exit"] == 0):
        print("note: ran with uncommitted changes; commit and run again before a release")
    return 1 if worst else 0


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
        return None  # only the owner's project beside the brain; any other repository is released as it is
    if tree_dirty(p):
        return p  # refused by the release itself, before anything is added
    main = br.main_branch(p)
    if not br.fetch(p) and br.out(p, "cat-file", "-t", f"origin/{main}:.brain/project.json"):
        problem = take_main(p, f"origin/{main}", main)[0]  # another chat adopted it already
        if problem:
            say(problem)
        return p
    from . import contract
    if c.is_empty_repo(p):
        made = contract.init(p, p.name, "software", new=True)
    else:
        _, made = contract.adopt(p)
    problem = contract.commit_new(p, made)
    if problem:
        say(f"adopted {p.name}, but its files could not be committed: {problem}")
        return p
    say(f"adopted {p.name} first: added {len(made)} file(s), changed none of the existing ones")
    return p


def _who_leads(project: Path) -> None:
    """A word when a newer main chat is at work on another branch: he moved
    there, and this one may be the old chat. Nothing is lost either way."""
    if br.fetch(project):
        return
    other = br.lead_line(project)
    if other and other.source != "only open branch" and other.name not in ("", br.current_branch(project)):
        say(f"note: the newest main chat is on {other.name}, {br.age(other.when)} ago, not here. If he moved there, let that one release")


def _release(project: Path, branch: str, args, kind: str) -> tuple[int, str]:
    with only_one(project, "a release") as free:
        if not free:
            return 3, ""
        if kind == "project" and args.push:
            _who_leads(project)
        code, sha = land(project, branch, args.run_gates, args.push, kind)
        if kind == "project" and not sha:  # what the gates found is worth keeping when nothing was released
            commit_records(project)
        return code, sha


def cmd_release(args) -> int:
    global _for_brain
    brain = Path(c.BRAIN_ROOT).resolve()
    asked = args.project or os.environ.get("BRAIN_PROJECT") or ""
    found = c.resolve_project(args.project)
    _for_brain = bool(args.brain) or found == brain
    if getattr(args, "back", None) is not None:
        from .orient import check_project
        p = brain if args.brain else found or check_project(args.project)
        if p is None or not (p / ".git").exists():
            say("which project? Pass `--project <folder>`")
            return 1
        return go_back(p, (c.load_manifest(p).get("release") or {}).get("branch") or br.main_branch(p), args.back)
    if args.brain or found == brain:
        return _release(brain, "main", args, "brain")[0]
    if (found is None or not c.is_managed(found)) and not (args.check_live or args.live):
        # The owner's project beside the brain is adopted, so it keeps its state;
        # any other repository goes to main as it is, with no brain files.
        adopted = None if asked in c.NO_PROJECT else adopt_for_release(args.project)
        if adopted is not None and not c.is_managed(adopted):
            say(f"refusing: uncommitted changes in {_list([f for _, f in br.changed(adopted)])}. Commit them, then `{AGAIN}`" if tree_dirty(adopted)
                else f"not released: {adopted.name} is not set up yet")
            return 1
        if adopted is None:
            top = git(found if found is not None else Path.cwd(), "rev-parse", "--show-toplevel")
            if top and Path(top).resolve() != brain and not c.is_managed(Path(top)):
                return _release(Path(top), br.main_branch(Path(top)), args, "plain")[0]
            beside = [p.name for p in c.sibling_dirs() if (p / ".git").exists()]
            if not beside or asked in c.NO_PROJECT:
                return _release(brain, "main", args, "brain")[0]
            if found is None:
                say(f"which one? `--project <folder>` for one of {_list(beside)}, or `--brain` for a change of the brain itself")
                return 1
    project = c.need_project(args)
    if not project:
        return 1
    rel = c.load_manifest(project).get("release", {}) or {}
    rule, branch = rel.get("rule", "none"), rel.get("branch", "main")
    if args.live:
        problem = set_live(project, args.live)
        if problem:
            print(problem)
            return 1
        rel["live_url"] = args.live
        print(f"the live address is {args.live}")
        tip = br.sha_of(project, f"origin/{branch}") if rule == "main-on-green" and not br.fetch(project) else ""
        if not args.push and tip and work_id(project) == work_id(project, tip) and not tree_dirty(project):
            args.push = True  # nothing but this setting: it goes out now, no gate needed
        elif not args.push:
            print("it goes to the remote with the next release")
            args.check_live = True
    if args.check_live:
        if not rel.get("live_url"):
            print("no live address is set: `BRAIN release --live <address>`")
            return 1
        tip = br.sha_of(project, f"origin/{branch}") or head_commit(project)
        return live_report(project, rel, tip, args.live_wait)
    if rule == "none":
        print("this project has no release rule (release.rule is 'none' in .brain/project.json)")
        return 0
    if rule == "pr":
        print("release rule is 'pr': open a pull request when the owner asks for one; nothing pushed")
        return 0
    code, sha = _release(project, branch, args, "project")
    if code or not (sha or args.live):
        return code
    if rel.get("live_url"):
        return live_report(project, rel, sha or br.sha_of(project, f"origin/{branch}"), args.live_wait)
    if c.load_manifest(project).get("family", "software") == "software":
        say("nothing checked the site: no live address is set. If this is served somewhere: `BRAIN release --live <address>`")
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
    p = sub.add_parser("release", help="merge main in, prove the result with the gates, push it to main; never force")
    c.add_project_arg(p)
    p.add_argument("--push", action="store_true", help="actually push (without it: report only)")
    p.add_argument("--run-gates", action="store_true", help="run the gates that are not green on this code yet")
    p.add_argument("--brain", action="store_true", help="release the brain itself, also when a project is attached")
    p.add_argument("--back", nargs="?", const="", metavar="COMMIT", help="bring the files back as the release before had them (or as this commit has them), in one new commit")
    p.add_argument("--live", metavar="ADDRESS", help="set the address where the released work is served, and check it")
    p.add_argument("--check-live", action="store_true", help="only re-check the live address; push nothing")
    p.add_argument("--live-wait", type=float, default=None, help="seconds to wait for the live address; default: learned from earlier deployments (at most 120)")
    p.set_defaults(func=cmd_release)
