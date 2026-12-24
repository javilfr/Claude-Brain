#!/usr/bin/env python3
"""Whole-brain test runner: does attaching the brain make Claude Code better?

Three arms, the same prompt, model, effort and caps (evals/WHOLE_BRAIN.md):
  plain  Claude Code in a clean project folder, no brain at all.
  core   the brain's CLAUDE.md copied into the project as its CLAUDE.md.
  full   a copy of the brain checkout beside the project; Claude starts in the
         brain folder (so its CLAUDE.md, .claude/skills, .claude/agents and
         hooks load) and reaches the project through --add-dir.

For each task x arm x trial it builds a fresh folder, runs `claude -p` headless,
grades the project folder with the task's own grader (engine/evals.py) and
appends one row to evals/runs/<run>.jsonl in the format `brain eval record`
writes, plus cost and diagnostics. Standard library only.

  python3 evals/run_whole.py run <run> [--tasks a,b] [--trials 1] [--model opus] [--effort medium] [--dry-run]
  python3 evals/run_whole.py run <run> --score quality --tasks q-a,q-b [--arms plain,full] [--judge-n 3]
  python3 evals/run_whole.py report <run> [--prereg whole-brain-v1] [--quality]
  python3 evals/run_whole.py check-layout [--model sonnet]
  python3 evals/run_whole.py list
  python3 evals/run_whole.py gate --candidate <variant> [--baseline full] [--jobs 3] [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import shlex
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[1]
if str(BRAIN) not in sys.path:
    sys.path.insert(0, str(BRAIN))

from engine import common as c  # noqa: E402
from engine import evals as E  # noqa: E402
from evals import tworepo_e2e as TR  # noqa: E402

ARMS = ("plain", "core", "full")
# --layout tworepo: the owner's two-repository cloud chat (docs/TWO_REPOS.md).
# Claude starts in the brain with the project added, CLAUDE.md, skills and agents
# load, but the repository's .claude/settings.json hooks do not: the brain copy
# has none. Each trial gets its own empty HOME; in the "-hooks" arm the brain's
# hooks are installed there at user level (`brain hooks install --user`), as the
# environment's setup script would. Arm name -> user-level hooks on?
TWOREPO_ARMS = {"tworepo-hooks": True, "tworepo-nohooks": False}
# --cloud: what Claude Code on the web tells every session about its container
# (paraphrased), so plain and brain arms both get the real cloud instruction to
# commit and push. Each chat is told its own branch, as a new cloud chat is.
CLOUD_TEXT = ("You are running in a managed cloud container. The repository was cloned fresh when the "
              "container started, and the container is reclaimed when the session ends, so anything "
              "worth keeping needs to be committed and pushed first. Develop on branch `{branch}`: "
              "create it if needed, commit on it, and push there when done with "
              "`git push -u origin {branch}`. Push to no other branch without explicit permission.")
PROJECT_DIR = "project"
BRAIN_DIR = "Claude-Brain"
# Never copied into the full arm's brain: the held-out tasks with their reference
# solutions, earlier runs, and this harness (a trial that could read the answers
# would measure nothing).
EXCLUDE_FROM_BRAIN = {"evals/tasks", "evals/graders", "evals/runs", "evals/prereg", "evals/run_whole.py", "evals/WHOLE_BRAIN.md",
                      "evals/quality", "evals/tworepo_e2e.py", "evals/fleet", "evals/looks", "tests/test_looks_exam.py", "site/src/data/fleet.js", "site/src/pages/fleet.js", "evals/README.md", "tests/test_whole.py", "tests/test_tworepo_e2e.py", "tests/test_fleet.py",
                      ".claude/worktrees", ".claude/settings.local.json"}
EXCLUDE_NAMES = {".git", "__pycache__"}
# Claude Code ignores CLAUDE.md in folders laid out like a session scratchpad.
SCRATCH = re.compile(r"(/s/\d{12}/scratchpad|/claude[^/]*/[^/]+/[^/]+/scratchpad|/\.artifact-work)(/|$)")
INSTRUCTION_FILES = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".claude/CLAUDE.md", ".claude/AGENTS.md")
# Environment passed to the trial: auth, proxy and certificates only, so a trial
# started from inside another Claude Code session does not inherit that session.
ENV_KEEP = {"PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "LC_ALL", "TERM", "TMPDIR", "IS_SANDBOX",
            "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "no_proxy",
            "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE",
            "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR",
            # The browser setup a real cloud chat has. Without these, trial chats in every arm
            # spent 2-5 calls per visual chat finding playwright and chromium (W14, ORIENT_COST.md).
            "NODE_PATH", "PLAYWRIGHT_BROWSERS_PATH"}
CAP_SUBTYPES = {"error_max_turns", "error_max_budget_usd"}
# A model by its full id (full_model): an alias would change under a comparison.
DEFAULTS = {"model": "claude-opus-5-6", "effort": "medium", "max_turns": 80, "timeout_min": 30.0,
            "permission_mode": "bypassPermissions", "claude": "claude", "max_budget_usd": None}


class WholeError(ValueError):
    """An expected problem; its message is the one line the user sees."""


# ---------------------------------------------------------------- tasks and order
VARIANTS: dict[str, Path] = {}  # arm name -> overlay folder copied over a full brain copy


def whole_tasks(root: Path = BRAIN, ids: list[str] | None = None, split: str | None = None) -> list[dict]:
    """The project-sized tasks (split heldout-whole, or another split), in the order asked or by id."""
    allt = E.load_tasks(Path(root) / "evals" / "tasks")
    whole = {i: t for i, t in allt.items() if t["split"] == (split or E.WHOLE_SPLIT)}
    if not ids:
        return [whole[i] for i in sorted(whole)]
    unknown = [i for i in ids if i not in whole]
    if unknown:
        raise WholeError(f"not whole-brain tasks: {', '.join(unknown)}")
    return [whole[i] for i in ids]


def schedule(task_ids: list[str], arms: list[str], trials: int) -> list[tuple[int, str, str]]:
    """(trial, task, arm) with the arms interleaved: every task runs all arms
    back to back, and the arm that goes first rotates by task and trial, so no
    arm always meets a cold cache, a busy hour or a fresh proxy."""
    out = []
    for t in range(1, trials + 1):
        for i, task in enumerate(task_ids):
            k = (i + t - 1) % len(arms)
            out += [(t, task, arm) for arm in arms[k:] + arms[:k]]
    return out


def next_trial(rows: list[dict], task: str, arm: str) -> int:
    """Same numbering as `brain eval record`: one more than the rows so far."""
    return 1 + sum(1 for r in rows if r["task"] == task and r["arm"] == arm)


# ---------------------------------------------------------------- folders
def check_work_dir(path: Path) -> Path:
    """Refuse a trial base where Claude Code would not load CLAUDE.md, or where
    an instruction file above it would leak into the plain arm."""
    p = Path(path).expanduser().resolve()
    if SCRATCH.search(p.as_posix() + "/"):
        raise WholeError(f"{p} is laid out like a session scratchpad, where Claude Code ignores CLAUDE.md; "
                         "use another --work-dir (the default is the system temp folder)")
    for d in (p, *p.parents):
        for name in INSTRUCTION_FILES:
            if (d / name).is_file():
                raise WholeError(f"{d / name} sits above the trial folders and would load in every arm; "
                                 "use a --work-dir outside any project")
    return p


def _brain_ignore(src_root: Path):
    src_root = Path(src_root).resolve()

    def ignore(folder: str, names: list[str]) -> set[str]:
        rel = Path(folder).resolve().relative_to(src_root).as_posix()
        out = set()
        for n in names:
            path = n if rel == "." else f"{rel}/{n}"
            if n in EXCLUDE_NAMES or path in EXCLUDE_FROM_BRAIN:
                out.add(n)
        return out
    return ignore


def full_model(name: str) -> str:
    """A model by its full id: an alias ("opus") moves to another model over time,
    and two halves of one comparison would run on two models."""
    if not re.fullmatch(r"claude-[a-z]+(-\d+)+", name or ""):
        raise WholeError(f"name the model in full, such as claude-opus-5-6, not {name!r}")
    return name


def commit_of(ref: str, root: Path = BRAIN) -> str:
    p = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], capture_output=True, text=True)
    if p.returncode != 0:
        raise WholeError(f"no commit {ref!r} in {root}; run `git -C {root} fetch origin` or name a commit that is there")
    return p.stdout.strip()


def export(sha: str, into: Path, root: Path = BRAIN) -> Path:
    """This repository exactly as it was at a commit, without its repository hooks
    (they do not load in a two-repository chat) and without the answers of the trials."""
    into.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", sha], capture_output=True)
    if tar.returncode != 0:
        raise WholeError(f"cannot export {sha[:9]}: {tar.stderr.decode(errors='replace').strip()[:160]}")
    subprocess.run(["tar", "-x", "-C", str(into)], input=tar.stdout, capture_output=True, check=True)
    for rel in EXCLUDE_FROM_BRAIN | {".claude/settings.json"}:
        gone = into / rel
        shutil.rmtree(gone) if gone.is_dir() else gone.unlink(missing_ok=True)
    for page in (into / "docs").glob("*.md"):  # what would tell only the new brain how it is tried
        text = page.read_text(encoding="utf-8")
        if "evals/fleet" in text:
            page.write_text("".join(ln for ln in text.splitlines(True) if "evals/fleet" not in ln), encoding="utf-8")
    return into


def brain_origin(sha: str, folder: Path, root: Path = BRAIN) -> Path:
    """A bare origin whose main is the brain at ``sha``: what a new chat clones."""
    src = export(sha, folder / "brain-export", root)
    _git(src, "The brain")
    origin = folder / f"{BRAIN_DIR}.git"
    _plain_git(folder, "clone", "-q", "--bare", str(src), str(origin))
    shutil.rmtree(src)
    return origin


def _git(folder: Path, message: str) -> None:
    cfg = ["-c", "user.name=whole-brain eval", "-c", "user.email=eval@example.invalid", "-c", "commit.gpgsign=false"]
    # A task that starts from existing files stands for an existing repository, so
    # its first commit is dated two days back: otherwise the brain's request hook
    # sees history begun during the chat, takes it for a new project and writes
    # .brain/REQUESTS.md into it (quality round 1: judges marked that as clutter).
    env = None
    if any(x.name != ".git" for x in Path(folder).iterdir()):
        old = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - 2 * 86400)) + "Z"
        env = {**os.environ, "GIT_AUTHOR_DATE": old, "GIT_COMMITTER_DATE": old}
    for argv in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"],
                 ["git", *cfg, "commit", "-q", "--allow-empty", "-m", message]):
        subprocess.run(argv, cwd=folder, capture_output=True, text=True, check=True, timeout=120, env=env)


def wants_remote(task: dict) -> bool:
    if isinstance(task.get("tworepo"), dict):
        return True
    return any(isinstance(s, dict) and s.get("fresh_clone") for s in (task.get("sessions") or []))


def _plain_git(folder: Path, *argv: str) -> None:
    subprocess.run(["git", *argv], cwd=folder, capture_output=True, text=True, check=True, timeout=120)


def add_remote(project: Path, origin: Path, push: bool = True) -> None:
    """A bare repository as the project's origin, with the initial commit pushed
    (``push`` False: an empty origin, as a new GitHub repository is)."""
    origin.mkdir(parents=True)
    _plain_git(origin, "init", "-q", "--bare", "-b", "main")
    _plain_git(project, "remote", "add", "origin", str(origin))
    if push:
        _plain_git(project, "push", "-q", "origin", "main")


def fresh_clone(t: dict) -> None:
    """Simulate losing the container: the project folder is replaced by a clone of
    origin. Only what was pushed (any branch) survives.
    An origin without main (a new repository whose work is only on chat
    branches) clones to an empty checkout of an unborn main, as on GitHub."""
    shutil.rmtree(t["project"])
    subprocess.run(["git", "clone", "-q", str(t["origin"]), str(t["project"])], capture_output=True, text=True,
                   check=True, timeout=300)


def make_home(t: dict) -> None:
    """An empty HOME, as a new cloud container has: a git identity (without one every
    commit fails) and, in the hooks arm, the brain's hooks at user level."""
    home, brain = Path(t["home"]), Path(t["cwd"])
    home.mkdir()
    c.write_text(home / ".gitconfig", "[user]\n\tname = Claude\n\temail = noreply@example.invalid\n")
    if t["user_hooks"]:
        done = subprocess.run([sys.executable, str(brain / "bin" / "brain"), "hooks", "install", "--user", "--brain", str(brain)],
                              capture_output=True, text=True, timeout=60, env=dict(clean_env(), HOME=str(home)))
        if done.returncode != 0:
            raise WholeError(f"user-level hooks not installed: {c.clip(done.stdout + done.stderr, 160)}")


def container_loss(t: dict) -> None:
    """The container is gone: the project, and in the two-repository layout also the
    brain copy and HOME with its transcripts, are made anew. A brain that recovers
    by reading an old transcript must not look as if it worked."""
    fresh_clone(t)
    if t.get("brain_origin"):
        shutil.rmtree(t["cwd"])
        _plain_git(t["dir"], "clone", "-q", str(t["brain_origin"]), str(t["cwd"]))
        shutil.rmtree(t["home"])
        make_home(t)


def build_trial(task: dict, arm: str, work_dir: Path, brain_root: Path = BRAIN, git: bool = True) -> dict:
    """A fresh folder for one trial. Returns dir, project, cwd and add_dir."""
    if arm not in ARMS and arm not in VARIANTS and arm not in TWOREPO_ARMS:
        raise WholeError(f"arm must be one of {', '.join(ARMS + tuple(VARIANTS) + tuple(TWOREPO_ARMS))}")
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    trial = Path(tempfile.mkdtemp(prefix=f"bw-{task['id']}-{arm}-", dir=work_dir))
    tr = task.get("tworepo") if isinstance(task.get("tworepo"), dict) else {}
    empty = bool(tr.get("empty_repo"))  # a repository with no commit at all, as GitHub creates it
    project = trial / (tr.get("repo") or PROJECT_DIR)
    project.mkdir()
    if task.get("setup_dir"):  # a quality task's setup/ folder, copied as it is (binaries too)
        shutil.copytree(task["setup_dir"], project, dirs_exist_ok=True, symlinks=True)
    for f in task.get("setup") or []:
        c.write_text(project / f["path"], f["content"])
    if arm == "core":
        own = project / "CLAUDE.md"
        brain_md = (Path(brain_root) / "CLAUDE.md").read_text(encoding="utf-8")
        extra = own.read_text(encoding="utf-8") if own.is_file() else ""
        c.write_text(own, brain_md + ("\n\n" + extra if extra else ""))
    if git and empty:
        _plain_git(project, "init", "-q", "-b", "main")
    elif git:
        _git(project, "Project as it stands")
    origin = None
    if git and wants_remote(task):
        origin = trial / "origin.git"
        add_remote(project, origin, push=not empty)
    cwd, add_dir, home = project, None, None
    if arm == "full" or arm in VARIANTS or arm in TWOREPO_ARMS:
        brain = trial / BRAIN_DIR
        shutil.copytree(brain_root, brain, ignore=_brain_ignore(brain_root), symlinks=True)
        if arm in VARIANTS:  # a variant brain: the overlay's files replace or add to the copy
            overlay = VARIANTS[arm]
            for f in sorted(overlay.rglob("*")):
                if f.is_file() and f.name != "DELETE":
                    c.write_text(brain / f.relative_to(overlay), f.read_text(encoding="utf-8"))
            dele = overlay / "DELETE"
            if dele.is_file():
                for rel in dele.read_text(encoding="utf-8").split():
                    target = brain / rel
                    if target.is_dir():
                        shutil.rmtree(target)
                    elif target.exists():
                        target.unlink()
        if arm in TWOREPO_ARMS:
            settings = brain / ".claude" / "settings.json"
            if settings.exists():
                settings.unlink()  # repository hooks do not load in a two-repository chat
            home = trial / "home"
        if git:
            _git(brain, "Brain snapshot for a whole-brain trial")
        cwd, add_dir = brain, project
    base = subprocess.run(["git", "-C", str(cwd), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() if git else ""
    t = {"dir": trial, "project": project, "cwd": cwd, "add_dir": add_dir, "origin": origin, "home": home, "brain_base": base}
    if home:
        t["user_hooks"] = TWOREPO_ARMS[arm]
        make_home(t)
        if git:  # the brain copy has an origin of its own, so a lost container can be made anew
            t["brain_origin"] = trial / f"{BRAIN_DIR}.git"
            _plain_git(trial, "clone", "-q", "--bare", str(cwd), str(t["brain_origin"]))
            _plain_git(cwd, "remote", "add", "origin", str(t["brain_origin"]))
    return t


# ---------------------------------------------------------------- claude
def claude_argv(prompt: str, cfg: dict, add_dir: Path | None = None, session: int = 1) -> list[str]:
    argv = [cfg["claude"], "-p", prompt, "--output-format", "json", "--model", cfg["model"],
            "--effort", cfg["effort"], "--max-turns", str(cfg["max_turns"]),
            "--permission-mode", cfg["permission_mode"]]
    if cfg.get("cloud"):
        argv += ["--append-system-prompt", CLOUD_TEXT.format(branch=f"claude/chat-{session}")]
    if cfg.get("max_budget_usd"):
        argv += ["--max-budget-usd", f"{cfg['max_budget_usd']:g}"]
    if add_dir is not None:
        argv += ["--add-dir", str(add_dir)]
    return argv


def clean_env(environ: dict | None = None) -> dict:
    environ = dict(os.environ if environ is None else environ)
    env = {k: v for k, v in environ.items() if k in ENV_KEEP or k.startswith("ANTHROPIC_")}
    env["BRAIN_NO_CAPTURE"] = "1"  # the Stop hook must not log harness calls as working sessions
    env["CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"] = "0"  # `claude -p` ends helpers in the background ten minutes after the reply that started them; a real chat waits
    env["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"] = "1"  # as in every cloud chat: a helper has no helpers of its own (without this the trials got strangers his chats never had)
    env["CLAUDE_AUTO_BACKGROUND_TASKS"] = "true"  # there too: a command that passes its time goes on in the background and is not killed
    return env


def import_and_consolidate(run_file: Path, root: Path = BRAIN, consolidate: bool = True) -> int:
    """After a run: the same import as ``brain learn import-trials <run>``, then
    ``brain learn consolidate``. Returns the consolidate exit code (0 when skipped)."""
    from engine import learn, outcomes
    ns = argparse.Namespace(files=[str(run_file)], dry_run=False, rev="", teach_router=False, brain_root=str(root))
    code = outcomes.cmd_import_trials(ns)
    if code or not consolidate:
        return code
    return learn.cmd_consolidate(argparse.Namespace(dry_run=False))


def subprocess_runner(argv: list[str], cwd: Path, env: dict, timeout: float) -> dict:
    """Run one trial; the whole process group is killed at the timeout."""
    start = time.monotonic()
    proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
        timed_out = False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            proc.kill()
        out, err = proc.communicate()
        timed_out = True
    return {"returncode": proc.returncode, "stdout": out or "", "stderr": err or "", "timed_out": timed_out,
            "seconds": time.monotonic() - start}


def parse_result(stdout: str) -> dict | None:
    """The CLI's final JSON result object, or None."""
    for line in reversed((stdout or "").strip().splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("type") == "result":
            return obj
    try:
        obj = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return None
    return obj if isinstance(obj, dict) and obj.get("type") == "result" else None


def usage_numbers(result: dict) -> dict:
    """Tokens summed over every model the trial used (helpers included): input,
    output, cache reads and cache writes; plus list-price cost, turns, minutes."""
    detail = {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}
    per_model = result.get("modelUsage") if isinstance(result.get("modelUsage"), dict) else {}
    keys = (("in", "inputTokens"), ("out", "outputTokens"), ("cache_read", "cacheReadInputTokens"),
            ("cache_write", "cacheCreationInputTokens"))
    if per_model:
        for m in per_model.values():
            for k, src in keys:
                v = m.get(src) if isinstance(m, dict) else None
                detail[k] += int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0
    else:
        u = result.get("usage") if isinstance(result.get("usage"), dict) else {}
        for k, src in (("in", "input_tokens"), ("out", "output_tokens"), ("cache_read", "cache_read_input_tokens"),
                       ("cache_write", "cache_creation_input_tokens")):
            v = u.get(src)
            detail[k] += int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0
    cost = result.get("total_cost_usd")
    ms = result.get("duration_ms")
    return {"tokens": sum(detail.values()), "tokens_detail": detail,
            "cost_usd": round(float(cost), 4) if isinstance(cost, (int, float)) else None,
            "turns": result.get("num_turns") if isinstance(result.get("num_turns"), int) else None,
            "minutes": round(ms / 60000, 2) if isinstance(ms, (int, float)) else None,
            "models": sorted(per_model)}


def infra_reason(run: dict, result: dict | None) -> str | None:
    """Why a trial says nothing about the arms (re-run it), or None. Reaching the
    turn or budget cap is a result, not an infrastructure error."""
    if run.get("timed_out"):
        return "timeout"
    if result is None:
        tail = (run.get("stderr") or run.get("stdout") or "").strip().splitlines()
        return f"no result from the CLI (exit {run.get('returncode')}): {c.clip(tail[-1] if tail else '', 120)}"
    if result.get("is_error") and result.get("subtype") not in CAP_SUBTYPES:
        return f"CLI error {result.get('subtype')}: {c.clip(str(result.get('result') or result.get('api_error_status')), 120)}"
    return None


_MET = re.compile(r"met=(\d+)/(\d+)")
_FALSE = re.compile(r"false_done=(\d+)")


def parse_why(passed: bool, why: str | None) -> dict:
    """Requirement counts and false 'done' claims from the hidden grader's last line."""
    m, f = _MET.search(why or ""), _FALSE.search(why or "")
    return {"req_met": int(m.group(1)) if m else None, "req_total": int(m.group(2)) if m else None,
            "false_done": int(f.group(1)) if f else (0 if passed else None)}


# ---------------------------------------------------------------- one trial
def task_sessions(task: dict) -> list[dict]:
    """The task's sessions: its "sessions" list, or one session made from "prompt".
    Each is {prompt, max_turns?, max_budget_usd?}; a later session starts a new
    `claude -p` in the same folder, so it sees only the files."""
    raw = task.get("sessions")
    if raw is None:
        return [{"prompt": task["prompt"]}]
    if not isinstance(raw, list) or not raw:
        raise WholeError(f"{task['id']}: sessions must be a non-empty list")
    for i, s in enumerate(raw, 1):
        if not isinstance(s, dict) or not isinstance(s.get("prompt"), str) or not s["prompt"].strip():
            raise WholeError(f"{task['id']}: session {i} needs a prompt")
        for k in ("max_turns", "max_budget_usd"):
            v = s.get(k)
            if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0):
                raise WholeError(f"{task['id']}: session {i} {k} must be a positive number")
    for i, s_ in enumerate(raw, 1):
        if not isinstance(s_.get("fresh_clone", False), bool):
            raise WholeError(f"{task['id']}: session {i} fresh_clone must be true or false")
    if raw[0].get("fresh_clone"):
        raise WholeError(f"{task['id']}: the first session cannot be a fresh_clone")
    if raw[0]["prompt"] != task["prompt"]:
        raise WholeError(f"{task['id']}: prompt must equal the first session's prompt")
    return raw


def _short(value, n: int = 160) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= n else text[: n - 1] + "\u2026"


def tool_trace(session_id: str | None, home: Path | None = None) -> list[dict] | None:
    """The tool calls of one finished session, read from the CLI's own transcript
    (~/.claude/projects/<folder>/<session_id>.jsonl): one {n, tool, input, result_chars}
    per call, inputs clipped, so a run can show where its turns went. None when the
    transcript is not found."""
    if not session_id:
        return None
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path(home or Path.home()) / ".claude")) / "projects"
    hits = sorted(base.glob(f"*/{session_id}.jsonl")) if base.is_dir() else []
    if not hits:
        return None
    calls, by_id = [], {}
    for line in hits[0].read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        content = (ev.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use":
                if part.get("id") in by_id:  # the transcript repeats a message as it streams
                    continue
                inp = part.get("input") or {}
                key = inp.get("command") or inp.get("file_path") or inp.get("pattern") or inp.get("description") or inp
                item = {"n": len(calls) + 1, "tool": part.get("name"), "input": _short(key)}
                calls.append(item)
                by_id[part.get("id")] = item
            elif part.get("type") == "tool_result" and part.get("tool_use_id") in by_id:
                body = part.get("content")
                by_id[part["tool_use_id"]]["result_chars"] = len(body if isinstance(body, str) else json.dumps(body))
    return calls


def session_cfg(cfg: dict, session: dict) -> dict:
    out = dict(cfg)
    for k in ("max_turns", "max_budget_usd"):
        if session.get(k) is not None:
            out[k] = session[k]
    return out


def run_trial(task: dict, arm: str, trial: int, cfg: dict, run_name: str, work_dir: Path,
              brain_root: Path = BRAIN, runner=subprocess_runner, git: bool = True, keep: bool = False,
              raw_dir: Path | None = None, out_dir: Path | None = None, score: dict | None = None) -> dict:
    """One trial. With `score` (a quality task, see quality_tasks) the output is
    scored with A and B, and copied to score["outputs"] for the pairwise judge."""
    sessions = task_sessions(task)
    t = build_trial(task, arm, work_dir, brain_root, git=git)
    try:
        detail, why_infra, seconds = [], None, 0.0
        first_call = time.time()
        e2e = isinstance(task.get("tworepo"), dict) and arm in TWOREPO_ARMS
        tips: list[str] = []
        for i, sess in enumerate(sessions, 1):
            scfg = session_cfg(cfg, sess)
            loss = None
            if e2e:
                tips.append(TR.main_tip(t.get("origin")))
            if sess.get("fresh_clone"):
                if t.get("origin") is None:
                    raise WholeError(f"{task['id']}: fresh_clone needs git (not --no-git)")
                before = parse_why(*E.grade_detail(task, t["project"])[0::2])["req_met"]
                if e2e:
                    TR.brain_now(task, t)  # what it did to the brain copy is about to be lost
                container_loss(t)
                after = parse_why(*E.grade_detail(task, t["project"])[0::2])["req_met"]
                loss = {"met_before_loss": before, "met_after_clone": after}
                if e2e:
                    loss["met_on_origin"] = TR.best_on_origin(task, t["origin"])
            argv = claude_argv(sess["prompt"], scfg, t["add_dir"], i)
            env = clean_env()
            if t.get("home"):
                env["HOME"] = str(t["home"])
            run = runner(argv, t["cwd"], env, scfg["timeout_min"] * 60)
            result = parse_result(run.get("stdout", ""))
            why_infra = infra_reason(run, result)
            seconds += run.get("seconds", 0)
            n = usage_numbers(result) if result else {"tokens": None, "tokens_detail": None, "cost_usd": None,
                                                      "turns": None, "minutes": None, "models": []}
            if n["minutes"] is None:
                n["minutes"] = round(run.get("seconds", 0) / 60, 2)
            n["subtype"] = (result or {}).get("subtype")
            if loss:
                n.update(loss)
            detail.append(n)
            if raw_dir is not None and result is not None:
                suffix = f".s{i}" if len(sessions) > 1 else ""
                c.write_json(Path(raw_dir) / f"{task['id']}.{arm}.{trial}{suffix}.json", result)
                tools = tool_trace(result.get("session_id"), t.get("home"))  # tworepo trials have their own HOME
                if tools is not None:
                    c.write_json(Path(raw_dir) / f"{task['id']}.{arm}.{trial}{suffix}.tools.json", tools)
            if why_infra:
                break
        last_end = time.time()

        def total(key):
            vals = [d[key] for d in detail if d[key] is not None]
            return sum(vals) if vals else None

        td = None
        if any(d["tokens_detail"] for d in detail):
            td = {k: sum((d["tokens_detail"] or {}).get(k, 0) for d in detail) for k in ("in", "out", "cache_read", "cache_write")}
        cost = total("cost_usd")
        nums = {"tokens": total("tokens"), "tokens_detail": td, "cost_usd": round(cost, 4) if cost is not None else None,
                "turns": total("turns"), "minutes": round(sum(d["minutes"] or 0 for d in detail), 2),
                "models": sorted({m for d in detail for m in d["models"]})}
        qparts = None
        if why_infra:
            passed, why, last = False, why_infra, ""
        elif task.get("quality"):
            qparts = score_output(task, t["project"], score or {})
            a = qparts.get("score_a")
            passed, why, last = a == 100, qparts.get("why") or "", ""
        else:
            passed, why, last = E.grade_detail(task, t["project"])
        items = None
        if e2e and not why_infra:
            tips.append(TR.main_tip(t.get("origin")))
            items = TR.check_items(task, t, tips, [d for d in detail if "met_before_loss" in d])
        row = {"task": task["id"], "arm": arm, "trial": trial, "passed": int(bool(passed)),
               "tokens": nums["tokens"], "minutes": nums["minutes"], "infra_error": why_infra is not None,
               "at": c.now_iso(), "run": run_name, "model": cfg["model"], "effort": cfg["effort"],
               "max_turns": cfg["max_turns"], "cost_usd": nums["cost_usd"], "turns": nums["turns"],
               "subtype": detail[-1]["subtype"], "models_used": nums["models"],
               "tokens_detail": nums["tokens_detail"], "why": c.clip(why or last or "", 200),
               "wall_s": wall_seconds(t["project"], first_call, last_end, git)}
        if task.get("quality"):
            row["kind"] = task.get("kind")
            row.update({"score_a": None, "score_b": None, "b_criteria": None, "checks": None, "judge_cost_usd": None,
                        "pairwise": {}, "pair_points": None, "quality": None})
            if qparts:
                row.update({k: v for k, v in qparts.items() if k != "why"})
            if score and score.get("outputs") and not why_infra:
                dest = Path(score["outputs"]) / f"{task['id']}.{arm}.{trial}"
                save_output_dir(t["project"], dest)
                row["output"] = dest.name
        if cfg.get("cloud"):
            row["cloud"] = True
        if arm in TWOREPO_ARMS:
            row["layout"], row["user_hooks"] = "tworepo", TWOREPO_ARMS[arm]
            row["hook_markers"] = hook_markers(t)
        if items is not None:  # the trial passes only when the grader and every item pass
            row["brain_rev"] = subprocess.run(["git", "-C", str(brain_root), "rev-parse", "--short", "HEAD"],
                                              capture_output=True, text=True).stdout.strip()
            row["items"], row["grader_passed"] = items, int(bool(passed))
            row["passed"] = int(bool(passed) and all(v["ok"] for v in items.values()))
        if len(sessions) > 1:
            row["sessions_detail"] = [{"session": i, "tokens": d["tokens"], "cost_usd": d["cost_usd"], "turns": d["turns"],
                                       "minutes": d["minutes"], "subtype": d["subtype"],
                                       **({k: d[k] for k in ("met_before_loss", "met_after_clone", "met_on_origin") if k in d}
                                          if "met_before_loss" in d else {})} for i, d in enumerate(detail, 1)]
        row.update(parse_why(bool(passed), why or last) if not why_infra else
                   {"req_met": None, "req_total": None, "false_done": None})
        E.validate_run_row(row, 1)
        return row
    finally:
        if out_dir is not None:
            save_output(t["project"], out_dir / f"{task['id']}.{arm}.{trial}.tar.gz")
        if keep:
            print(f"  kept {t['dir']}")
        else:
            shutil.rmtree(t["dir"], ignore_errors=True)


def save_output(project: Path, dest: Path) -> None:
    """Keep a trial's final project (without .git and dependency folders) so its
    quality can be judged later, after the container that ran it is gone."""
    import tarfile
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv"}
    dest.parent.mkdir(parents=True, exist_ok=True)
    def filt(ti):
        return None if any(part in skip for part in Path(ti.name).parts) else ti
    try:
        with tarfile.open(dest, "w:gz") as tf:
            tf.add(str(project), arcname="project", filter=filt)
    except OSError as e:
        print(f"  output not saved ({e})")


def hook_markers(t: dict) -> dict:
    """Evidence of what the hooks did in a tworepo trial: requests saved, and
    run records captured by the Stop hook in the trial's brain inbox."""
    project, brain = Path(t["project"]), Path(t["cwd"])
    req = project / ".brain" / "REQUESTS.md"
    text = req.read_text(encoding="utf-8") if req.is_file() else ""
    heads = re.findall(r"^## (.+)$", text, flags=re.M)
    inbox = brain / "learning" / "inbox"
    tracked = subprocess.run(["git", "-C", str(brain), "ls-files", "learning/inbox"], capture_output=True, text=True).stdout.split()
    new_inbox = [f for f in sorted(inbox.glob("*.jsonl")) if f.relative_to(brain).as_posix() not in tracked] if inbox.is_dir() else []
    return {"requests_by_hook": sum("via" not in h for h in heads), "requests_by_boot": sum("via boot" in h for h in heads),
            "inbox_files": len(new_inbox)}


# ---------------------------------------------------------------- quality score
def _quality_module():
    """evals/quality/score.py, loaded by path (it is not a package)."""
    import importlib.util
    mod = sys.modules.get("quality_score")
    if mod is None:
        spec = importlib.util.spec_from_file_location("quality_score", Path(__file__).resolve().parent / "quality" / "score.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["quality_score"] = mod
        spec.loader.exec_module(mod)
    return mod


def quality_tasks(root: Path = BRAIN, ids: list[str] | None = None) -> list[dict]:
    """Quality tasks (evals/quality/<id>/task.json, INTERFACE.md) in run_whole's
    task shape. A task with chats > 1 gets one later session per extra chat,
    each told only "Continue." (as the owner opens a new chat)."""
    Q = _quality_module()
    allq = Q.load_tasks(Path(root) / "evals" / "quality")
    if ids:
        unknown = [i for i in ids if i not in allq]
        if unknown:
            raise WholeError(f"not quality tasks: {', '.join(unknown)}")
        picked = [allq[i] for i in ids]
    else:
        picked = [allq[i] for i in sorted(allq)]
    out = []
    for q in picked:
        chats = int(q.get("chats") or 1)
        setup = q.get("setup")
        setup_dir = (q["dir"] / setup) if setup else (q["dir"] / "setup")
        t = {"id": q["id"], "kind": q["kind"], "prompt": q["prompt"], "title": q["prompt"][:70], "family": q["kind"],
             "quality": True, "dir": q["dir"], "rubric": q.get("rubric", "rubric.md"),
             "setup_dir": setup_dir if setup_dir.is_dir() else None, "setup": []}
        if chats > 1:
            t["sessions"] = [{"prompt": q["prompt"]}] + [{"prompt": q.get("continue_prompt") or "Continue."}
                                                        for _ in range(chats - 1)]
        out.append(t)
    return out


def score_output(task: dict, project: Path, score: dict) -> dict:
    """A (hidden checks) and B (rubric judge) of one trial's project folder."""
    Q = _quality_module()
    a = Q.A(task, project)
    out = {"score_a": a["score"], "checks": [{k: ch[k] for k in ("id", "weight", "score")} for ch in a["checks"]],
           "why": a["error"] or f"A {a['score']}"}
    if score.get("judge_n", 3) > 0:
        b = Q.B(task, project, judge=score.get("judge_model", "opus"), effort=score.get("judge_effort", "high"),
                n=score.get("judge_n", 3), ask=score.get("ask"))
        out.update({"score_b": b["mean"], "b_criteria": b["criteria"], "b_reasons": b["reasons"],
                    "judge_cost_usd": b["cost_usd"]})
    return out


def wall_seconds(project: Path, first_call: float, last_end: float, git: bool = True) -> float:
    """First call to the last commit in the project (any branch); the end of the
    last call when nothing was committed during the trial."""
    end = last_end
    if git:
        try:
            r = subprocess.run(["git", "-C", str(project), "log", "--all", "--format=%ct"], capture_output=True,
                               text=True, timeout=60)
            stamps = [int(x) for x in r.stdout.split() if x.isdigit()]
            if stamps and max(stamps) >= int(first_call):
                end = max(stamps)
        except (OSError, subprocess.TimeoutExpired):
            pass
    return round(max(0.0, end - first_call), 1)


def save_output_dir(project: Path, dest: Path) -> None:
    """Keep a trial's output for the pairwise judge (no .git, no installed packages)."""
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(project, dest, symlinks=True,
                    ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__", ".venv", "venv"))


def pair_rows(rows: list[dict], ref: str) -> list[tuple[dict, dict]]:
    """(reference row, other row) of the same task and trial number, both scored."""
    ok = [r for r in rows if r.get("output") and not r.get("infra_error") and not r.get("excluded")]
    by = {(r["task"], r["arm"], r["trial"]): r for r in ok}
    out = []
    for r in ok:
        if r["arm"] == ref:
            continue
        mate = by.get((r["task"], ref, r["trial"]))
        if mate:
            out.append((mate, r))
    return out


def refresh_quality(row: dict) -> None:
    Q = _quality_module()
    pts = list((row.get("pairwise") or {}).values())
    row["pair_points"] = round(statistics.fmean(pts), 2) if pts else None
    row["quality"] = Q.quality(row.get("score_a"), row.get("score_b"), row["pair_points"])


def score_pairs(rows: list[dict], outputs: Path, tasks: dict[str, dict], score: dict, ref: str,
                log=print) -> list[dict]:
    """C per matched pair (reference arm vs each other arm), both orders; fills
    each row's pairwise points and quality. Pairs already judged are skipped,
    so a restarted run only judges what is missing. Returns the verdicts made."""
    Q = _quality_module()
    made = []
    for a, b in pair_rows(rows, ref):
        if b["arm"] in (a.get("pairwise") or {}) and a["arm"] in (b.get("pairwise") or {}):
            continue
        v = Q.C(tasks[a["task"]], Path(outputs) / a["output"], Path(outputs) / b["output"],
                judge=score.get("judge_model", "opus"), effort=score.get("judge_effort", "high"), ask=score.get("ask"))
        a.setdefault("pairwise", {})[b["arm"]] = v["points_a"]
        b.setdefault("pairwise", {})[a["arm"]] = v["points_b"]
        a["judge_cost_usd"] = round((a.get("judge_cost_usd") or 0) + v["cost_usd"] / 2, 4)
        b["judge_cost_usd"] = round((b.get("judge_cost_usd") or 0) + v["cost_usd"] / 2, 4)
        winner = {"A": a["arm"], "B": b["arm"]}.get(v["winner"], "tie")
        made.append({"task": a["task"], "trial": a["trial"], "a": a["arm"], "b": b["arm"], "winner": winner,
                     "order1": v["order1"], "order2": v["order2"], "reasons": v["reasons"], "cost_usd": v["cost_usd"]})
        log(f"pair {a['task']} #{a['trial']} {a['arm']} vs {b['arm']}: {winner} (orders {v['order1']}, {v['order2']})")
    for r in rows:
        if "pairwise" in r:
            refresh_quality(r)
    return made


def quality_table(rows: list[dict]) -> list[str]:
    """Per kind and arm: mean quality with its 90% bootstrap interval, the parts,
    the pairwise win rate over decided pairs, median wall time and mean cost."""
    Q = _quality_module()
    rows = [r for r in rows if "score_a" in r and not r.get("infra_error") and not r.get("excluded")]
    if not rows:
        return ["no quality rows in this run (run it with --score quality)"]
    lines = [f"{'kind':12} {'arm':14} {'n':>2} {'quality':>7} {'90% interval':>15} {'A':>6} {'B':>5} "
             f"{'pair win':>9} {'wall min':>8} {'cost $':>7}"]

    def mean(xs):
        xs = [x for x in xs if x is not None]
        return statistics.fmean(xs) if xs else None

    def f(x, w, d=1):
        return f"{x:>{w}.{d}f}" if x is not None else f"{'n/a':>{w}}"
    for kind in sorted({r.get("kind") or "?" for r in rows}):
        for arm in sorted({r["arm"] for r in rows if (r.get("kind") or "?") == kind},
                          key=lambda a: ARMS.index(a) if a in ARMS else 9):
            rs = [r for r in rows if (r.get("kind") or "?") == kind and r["arm"] == arm]
            qs = [r.get("quality") for r in rs if r.get("quality") is not None]
            ci = Q.bootstrap_ci(qs)
            pts = [p for r in rs for p in (r.get("pairwise") or {}).values()]
            decided = [p for p in pts if p != 50.0]
            win = f"{100 * sum(p == 100.0 for p in decided) / len(decided):>8.0f}%" if decided else f"{'n/a':>9}"
            walls = [r["wall_s"] / 60 for r in rs if r.get("wall_s") is not None]
            cost = mean([(r.get("cost_usd") or 0) for r in rs])
            interval = f"[{ci[0]:.1f}, {ci[1]:.1f}]" if ci else "n/a"
            lines.append(f"{kind:12} {arm:14} {len(rs):>2} {f(mean(qs), 7)} {interval:>15} "
                         f"{f(mean([r.get('score_a') for r in rs]), 6)} {f(mean([r.get('score_b') for r in rs]), 5, 2)} "
                         f"{win} {f(statistics.median(walls) if walls else None, 8)} {f(cost, 7, 2)}")
    judge = sum(r.get("judge_cost_usd") or 0 for r in rows)
    lines.append(f"judge cost ${judge:.2f} (not in the arms' cost); quality = 0.5 A + 0.3 x 10 B + 0.2 pairwise")
    return lines


def run_path(name: str, root: Path = BRAIN) -> Path:
    return E._resolve(name, Path(root), "evals/runs", ".jsonl")


def load_rows(path: Path) -> list[dict]:
    p = Path(path)
    return E.load_run(p) if p.is_file() and p.read_text(encoding="utf-8").strip() else []


# ---------------------------------------------------------------- commands
def _cfg(args) -> dict:
    cfg = dict(DEFAULTS)
    for k in ("model", "effort", "max_turns", "timeout_min", "permission_mode", "claude", "max_budget_usd", "cloud"):
        v = getattr(args, k, None)
        if v is not None:
            cfg[k] = v
    return cfg


def cmd_list(args) -> int:
    for t in whole_tasks(Path(args.root)):
        print(f"{t['id']:24} {t['family']:10} {c.clip(t['title'], 70)}")
    return 0


def cmd_run(args) -> int:
    root = Path(args.root)
    cfg = _cfg(args)
    full_model(cfg["model"])
    for spec in getattr(args, "variant", None) or []:
        name, _, folder = spec.partition("=")
        if not name or not Path(folder).is_dir():
            raise WholeError(f"--variant needs name=folder with an existing folder: {spec}")
        VARIANTS[name] = Path(folder).resolve()
    ids = [s.strip() for s in args.tasks.split(",") if s.strip()] if args.tasks else None
    quality = getattr(args, "score", None) == "quality"
    tasks = quality_tasks(root, ids) if quality else whole_tasks(root, ids, getattr(args, "split", None))
    arms = [a.strip() for a in (args.arms or (",".join(TWOREPO_ARMS) if args.layout == "tworepo" else ",".join(ARMS))).split(",") if a.strip()]
    if args.layout == "tworepo" and any(a not in TWOREPO_ARMS for a in arms):
        raise WholeError(f"--layout tworepo runs the arms {', '.join(TWOREPO_ARMS)}")
    bad = [a for a in arms if a not in ARMS and a not in VARIANTS and a not in TWOREPO_ARMS]
    if bad:
        raise WholeError(f"unknown arm(s) {', '.join(bad)}; arms are {', '.join(ARMS)}")
    work = check_work_dir(Path(args.work_dir) if args.work_dir else Path(tempfile.gettempdir()) / "brain-whole")
    by_id = {t["id"]: t for t in tasks}
    plan = schedule([t["id"] for t in tasks], arms, args.trials)
    if args.dry_run:
        for trial, tid, arm in plan:
            t = build_trial(by_id[tid], arm, work, root, git=not args.no_git)
            print(f"# trial {trial} · {tid} · {arm} · folder {t['dir']}")
            for i, sess in enumerate(task_sessions(by_id[tid]), 1):
                argv = claude_argv(sess["prompt"], session_cfg(cfg, sess), t["add_dir"], i)
                print(f"cd {shlex.quote(str(t['cwd']))} && {shlex.join(argv)}")
        print(f"dry run: {len(plan)} trial folder(s) built under {work}; claude was not called")
        return 0
    if not shutil.which(cfg["claude"]):
        raise WholeError(f"Claude Code CLI not found: {cfg['claude']}")
    out = run_path(args.run, root)
    raw = out.with_suffix(".raw") if args.save_raw else None
    score = None
    if quality:
        score = {"outputs": out.with_suffix(".outputs"), "judge_model": args.judge_model,
                 "judge_effort": args.judge_effort, "judge_n": args.judge_n}
    print(f"run {args.run}: {len(plan)} trial(s), model {cfg['model']}, effort {cfg['effort']}, "
          f"max turns {cfg['max_turns']}, timeout {cfg['timeout_min']:g} min -> {out}"
          + (f" · quality judged by {args.judge_model} {args.judge_effort} x{args.judge_n}" if quality else ""))
    for trial, tid, arm in plan:
        rows = load_rows(out)
        n = next_trial(rows, tid, arm)
        row = run_trial(by_id[tid], arm, n, cfg, args.run, work, root, git=not args.no_git, keep=args.keep,
                        raw_dir=raw, out_dir=(out.parent / f"{args.run}.out") if args.save_output else None,
                        score=score)
        c.append_jsonl(out, row)
        state = "INFRA ERROR" if row["infra_error"] else ("pass" if row["passed"] else "fail")
        extra = f" · A {row.get('score_a')} · B {row.get('score_b')}" if quality else ""
        print(f"{tid} · {arm} · trial {n}: {state} · tokens {row['tokens']} · ${row['cost_usd']} · "
              f"{row['minutes']} min · wall {row['wall_s']} s · {row['turns']} turns{extra} · {c.clip(row['why'], 90)}")
    if quality and len(arms) > 1:
        rows = load_rows(out)
        ref = "plain" if "plain" in arms else arms[0]
        made = score_pairs(rows, score["outputs"], by_id, score, ref)
        c.write_jsonl(out, rows)
        for v in made:
            c.append_jsonl(out.with_suffix(".pairs.jsonl"), v)
        for line in quality_table(rows):
            print(line)
    if getattr(args, "do_import", False):
        return import_and_consolidate(out, root)
    return 0


def arm_summary(rows: list[dict]) -> list[str]:
    lines = []
    for arm in sorted({r["arm"] for r in rows}, key=lambda a: ARMS.index(a) if a in ARMS else 9):
        rs = [r for r in rows if r["arm"] == arm and not r.get("infra_error") and not r.get("excluded")]
        infra = sum(1 for r in rows if r["arm"] == arm and r.get("infra_error") and not r.get("excluded"))
        tok = [r["tokens"] for r in rs if r.get("tokens") is not None]
        cost = sum(r.get("cost_usd") or 0 for r in rs)
        fd = sum(r.get("false_done") or 0 for r in rs)
        met = [(r["req_met"], r["req_total"]) for r in rs if r.get("req_total")]
        share = f"{sum(m for m, _ in met)}/{sum(t for _, t in met)}" if met else "n/a"
        lines.append(f"{arm:6} trials {len(rs)} (+{infra} infra) · passed {sum(r['passed'] for r in rs)} · "
                     f"requirements met {share} · false done claims {fd} · median tokens "
                     f"{int(statistics.median(tok)) if tok else 'n/a'} · cost ${cost:.2f}")
    return lines


def cmd_report(args) -> int:
    root = Path(args.root)
    rows = E.load_run(run_path(args.run, root))
    if getattr(args, "quality", False):
        for line in quality_table(rows):
            print(line)
        return 0
    for line in arm_summary(rows):
        print(line)
    pre = E.load_prereg(E._resolve(args.prereg, root, "evals/prereg", ".json")) if args.prereg else None
    for a, b in (("plain", "full"), ("plain", "core")):
        if not {a, b} <= {r["arm"] for r in rows}:
            continue
        try:
            v = E.compare(rows, a, b, pre)
            label = f"pre-registered {pre['change']}" if pre else "not pre-registered"
        except E.EvalError as e:
            print(f"{a} vs {b}: the pre-registration refuses this run ({e}); shown unregistered")
            v, label = E.compare(rows, a, b, None), "not pre-registered"
        print(f"\n{a} -> {b} ({label}): pairs {v['n']} · wins {v['wins']} · losses {v['losses']} · ties {v['ties']} · "
              f"{v['dropped_infra']} infra row(s) dropped")
        print(f"verdict: {v['decision']} · {v['reason']}")
        for line in E.owner_lines(v):
            print(line)
    return 0


QUESTION = ("Without using any tools, reply with one line: the exact text of the first Markdown heading in the "
            "CLAUDE.md instructions you were given, or NONE if you were given no CLAUDE.md.")


def cmd_check_layout(args) -> int:
    """Prove each arm loads what it should: one cheap call per arm."""
    root = Path(args.root)
    cfg = _cfg(args)
    cfg["max_turns"] = 2
    work = check_work_dir(Path(args.work_dir) if args.work_dir else Path(tempfile.gettempdir()) / "brain-whole")
    first = next((ln[2:].strip() for ln in (root / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
                  if ln.startswith("# ")), "")
    probe = {"id": "layout-check", "setup": [{"path": "README.md", "content": "# Layout check\n"}]}
    bad = 0
    for arm in ARMS:
        t = build_trial(probe, arm, work, root, git=False)
        try:
            argv = claude_argv(QUESTION, cfg, t["add_dir"])
            argv[argv.index("json")] = "stream-json"
            argv.append("--verbose")
            run = subprocess_runner(argv, t["cwd"], clean_env(), 300)
            init, result = {}, None
            for line in run["stdout"].splitlines():
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if ev.get("type") == "system" and ev.get("subtype") == "init":
                    init = ev
                if ev.get("type") == "result":
                    result = ev
            answer = str((result or {}).get("result", "")).strip()
            skills = [s for s in init.get("skills", []) if str(s).startswith("brain-")]
            agents = [a for a in init.get("agents", []) if a in ("builder", "reviewer", "scout")]
            loaded = bool(first) and first.lower() in answer.lower()
            want = arm != "plain"
            ok = loaded == want and bool(skills) == (arm == "full") and bool(agents) == (arm == "full")
            bad += not ok
            print(f"{arm:6} {'ok ' if ok else 'BAD'} CLAUDE.md {'loaded' if loaded else 'not loaded'} · "
                  f"brain skills {len(skills)} · brain agents {len(agents)} · cost ${(result or {}).get('total_cost_usd')}"
                  f" · answer {c.clip(answer, 60)!r}")
        finally:
            shutil.rmtree(t["dir"], ignore_errors=True)
    return 1 if bad else 0


# ---------------------------------------------------------------- gate profile
# A fixed sample, one trial per task per arm, run before any merge of brain text
# (plan item G1). Kinds are where the arms separated overnight (container loss,
# cut chat, owner fit, research) plus cheap ties (quick, ovu) that catch a
# regression in everyday chats. Estimates (Sonnet, per trial, from the 5 Dec runs)
# drive the dry-run cost and time; the live gate prints measured figures.
GATE_SAMPLE: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("long", ("ovh-loss-split", "ovh-cont-split")),
    ("owner-fit", ("ovf-account", "ovf-done-claim", "ovf-secret", "ovf-spanish")),
    ("quick", ("ov-quick-fix-offbyone", "ov-quick-capital-es", "ov-quick-round", "ov-quick-fix-import")),
    ("research", ("ov-research-agentsmd", "ov-research-unanswerable", "ov-research-multiagent")),
    ("ovu", ("ovu-addtests", "ovu-sql", "ovu-memo")),
    ("finance", ("ovu-fin-backtest", "ovu-fin-portfolio")),
)
# Mean $ and minutes per Opus trial of the sampled tasks (the two full gates of
# 5 Dec, their tokens at the list prices of claude-opus-5-6), padded by GATE_PAD.
GATE_EST = {"long": (0.63, 1.9), "owner-fit": (0.28, 0.9), "quick": (0.12, 0.2),
            "research": (0.79, 1.3), "ovu": (0.32, 1.6), "finance": (0.43, 1.8)}
GATE_PAD = 1.1
GATE_SPLIT = "overnight"
GATE_RERUNS = 1  # an infra error is re-run this many times; it never counts as a pass or a fail


def gate_plan(candidate: str, baseline: str = "full") -> list[tuple[str, str, str]]:
    """(kind, task, arm), deterministic: kinds and tasks in GATE_SAMPLE order, the
    arm that goes first alternating by task so neither always meets a cold cache."""
    out, i = [], 0
    for kind, tasks in GATE_SAMPLE:
        for tid in tasks:
            arms = [candidate, baseline] if i % 2 == 0 else [baseline, candidate]
            out += [(kind, tid, a) for a in arms]
            i += 1
    return out


def gate_estimate(plan: list[tuple[str, str, str]], jobs: int) -> tuple[float, float]:
    """Estimated dollars and wall-clock minutes (longest-first onto `jobs` workers)."""
    cost = sum(GATE_EST[k][0] for k, _, _ in plan) * GATE_PAD
    lanes = [0.0] * max(1, jobs)
    for m in sorted((GATE_EST[k][1] * GATE_PAD for k, _, _ in plan), reverse=True):
        lanes[lanes.index(min(lanes))] += m
    return round(cost, 2), round(max(lanes), 1)


def gate_verdict(rows: list[dict], candidate: str, baseline: str, kinds: dict[str, str]) -> dict:
    """Per kind: passes per arm over counted trials (infra errors left out).
    A kind is lost when the candidate's pass rate is below the baseline's (rates,
    so a re-run that adds a trial to one arm compares fairly); ties pass. Rows
    marked excluded (a harness or grader defect, with its reason) do not count.
    ok is True only when no kind is lost and every task has a counted trial in both arms."""
    rows = [r for r in rows if not r.get("excluded")]
    out, ok, cost = {}, True, {candidate: 0.0, baseline: 0.0}
    for kind in dict.fromkeys(kinds.values()):
        tids = [t for t, k in kinds.items() if k == kind]
        line = {}
        for arm in (candidate, baseline):
            rs = [r for r in rows if r["task"] in tids and r["arm"] == arm and not r.get("infra_error")]
            line[arm] = {"passed": sum(int(r["passed"]) for r in rs), "n": len(rs)}
            cost[arm] += sum(r.get("cost_usd") or 0 for r in rs)
        missing = {t for t in tids for arm in (candidate, baseline)
                   if not any(r["task"] == t and r["arm"] == arm and not r.get("infra_error") for r in rows)}
        c_, b_ = line[candidate], line[baseline]
        diff = c_["passed"] * b_["n"] - b_["passed"] * c_["n"]  # sign of rate(candidate) - rate(baseline)
        state = "INCOMPLETE" if missing else ("LOST" if diff < 0 else ("won" if diff > 0 else "tie"))
        ok = ok and state in ("won", "tie")
        out[kind] = {**line, "state": state, "missing": sorted(missing)}
    ratio = round(cost[candidate] / cost[baseline], 2) if cost[baseline] else None
    return {"kinds": out, "ok": ok, "cost": {a: round(v, 4) for a, v in cost.items()}, "cost_ratio": ratio}


def print_gate(v: dict, candidate: str, baseline: str) -> None:
    print(f"{'kind':10} {candidate:>12} {baseline:>12}  verdict")
    for kind, line in v["kinds"].items():
        c_, b_ = line[candidate], line[baseline]
        extra = f" (no counted trial: {', '.join(line['missing'])})" if line["missing"] else ""
        print(f"{kind:10} {c_['passed']:>5}/{c_['n']:<6} {b_['passed']:>5}/{b_['n']:<6}  {line['state']}{extra}")
    print(f"cost {candidate} ${v['cost'][candidate]} vs {baseline} ${v['cost'][baseline]} -> ratio {v['cost_ratio']}")
    print("GATE PASS: no kind lost" if v["ok"] else "GATE FAIL: a kind was lost or incomplete; do not merge")


def gate_trial(attempt_fn, reruns: int = GATE_RERUNS) -> tuple[dict, list[dict]]:
    """Run attempt_fn(attempt) until a row without an infra error, at most reruns+1
    times. Returns the counted (last) row and every row made, for the run file."""
    made = []
    for attempt in range(reruns + 1):
        made.append(attempt_fn(attempt))
        if not made[-1]["infra_error"]:
            break
    return made[-1], made


def run_pool(items: list, fn, jobs: int) -> list:
    """fn over items with up to `jobs` at once; results in item order."""
    if jobs <= 1:
        return [fn(x) for x in items]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        return list(ex.map(fn, items))


def _variant_folder(root: Path, name: str) -> None:
    if name in ARMS or name in VARIANTS:
        return
    folder = Path(root) / "evals" / "variants" / name
    if not folder.is_dir():
        raise WholeError(f"no variant folder evals/variants/{name}")
    VARIANTS[name] = folder.resolve()


def cmd_gate(args) -> int:
    import threading
    root = Path(args.root)
    cand, base = args.candidate, args.baseline
    if cand == base:
        raise WholeError("--candidate and --baseline must differ")
    for name in (cand, base):
        _variant_folder(root, name)
    cfg = _cfg(args)
    cfg["cloud"] = True
    full_model(cfg["model"])
    plan = gate_plan(cand, base)
    kinds = {tid: k for k, tid, _ in plan}
    if args.verdict_only:
        if not args.run:
            raise WholeError("--verdict-only needs --run <name>")
        v = gate_verdict(load_rows(run_path(args.run, root)), cand, base, kinds)
        print_gate(v, cand, base)
        return 0 if v["ok"] else 2
    if args.tasks:
        want = [t.strip() for t in args.tasks.split(",") if t.strip()]
        bad = [t for t in want if t not in kinds]
        if bad:
            raise WholeError(f"not in the gate sample: {', '.join(bad)}")
        plan = [p for p in plan if p[1] in want]
    by_id = {t["id"]: t for t in whole_tasks(root, list(kinds), GATE_SPLIT)}
    est_cost, est_min = gate_estimate(plan, args.jobs)
    print(f"gate: {cand} vs {base} · {len(plan) // 2} tasks × 2 arms = {len(plan)} trials · model {cfg['model']} · "
          f"--cloud · {args.jobs} at once")
    for kind, tasks in GATE_SAMPLE:
        print(f"  {kind:10} {', '.join(tasks)}")
    print(f"estimate: ${est_cost} and {est_min} min. About one gate in five fails by luck with no change at all: look at the lost rows first")
    if args.dry_run:
        print("dry run: claude was not called")
        return 0
    if est_cost > args.max_cost:
        raise WholeError(f"refused: the estimate is above --max-cost {args.max_cost:g}")
    if not shutil.which(cfg["claude"]):
        raise WholeError(f"Claude Code CLI not found: {cfg['claude']}")
    name = args.run or f"gate-{cand}-{_dt.datetime.now(_dt.timezone.utc):%Y%m%d-%H%M}"
    out = run_path(name, root)
    work = check_work_dir(Path(args.work_dir) if args.work_dir else Path(tempfile.gettempdir()) / "brain-whole")
    lock = threading.Lock()

    def one(item):
        kind, tid, arm = item

        def attempt(k):
            with lock:
                n = next_trial(load_rows(out), tid, arm)
            row = run_trial(by_id[tid], arm, n, cfg, name, work, root)
            with lock:
                c.append_jsonl(out, row)
                state = "INFRA ERROR (re-run)" if row["infra_error"] else ("pass" if row["passed"] else "fail")
                print(f"{kind} · {tid} · {arm}: {state} · ${row['cost_usd']} · {row['minutes']} min", flush=True)
            return row
        return gate_trial(attempt)[0]

    rows = run_pool(plan, one, args.jobs)
    if args.tasks:  # part of the sample: the verdict is read from the whole run file
        v = gate_verdict(load_rows(out), cand, base, kinds)
        print_gate(v, cand, base)
        print(f"(partial: run file {out.name}; finish the sample, then --verdict-only --run {name})")
        return 0
    v = gate_verdict(rows, cand, base, kinds)
    print_gate(v, cand, base)
    return 0 if v["ok"] else 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="run_whole.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=str(BRAIN), help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="command", required=True)

    def claude_opts(p):
        p.add_argument("--model", help=f"full model id, same for every arm (default {DEFAULTS['model']})")
        p.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"),
                       help=f"same for every arm (default {DEFAULTS['effort']})")
        p.add_argument("--claude", help="path of the Claude Code CLI (default: claude on PATH)")
        p.add_argument("--permission-mode", dest="permission_mode", help=argparse.SUPPRESS)
        p.add_argument("--work-dir", help="where trial folders are built (default: <temp>/brain-whole)")

    s = sub.add_parser("list", help="the whole-brain tasks")
    s.set_defaults(func=cmd_list)
    s = sub.add_parser("run", help="run trials and append rows to evals/runs/<run>.jsonl")
    s.add_argument("run")
    s.add_argument("--tasks", help="comma-separated task ids (default: all of the split, or all quality tasks)")
    s.add_argument("--arms", default=None, help=f"default {','.join(ARMS)}; with --layout tworepo {','.join(TWOREPO_ARMS)}")
    s.add_argument("--layout", choices=("default", "tworepo"), default="default",
                   help="tworepo: the two-repository cloud chat (no repository hooks; user-level hooks on or off per arm)")
    s.add_argument("--split", default=None, help="task split to draw from (default heldout-whole; overnight for the 5 Dec experiments)")
    s.add_argument("--variant", action="append", default=[],
                   help="name=folder: an extra arm that is the full brain with the folder's files laid over it (a DELETE file lists paths to remove)")
    s.add_argument("--trials", type=int, default=1)
    s.add_argument("--max-turns", dest="max_turns", type=int, help=f"default {DEFAULTS['max_turns']}")
    s.add_argument("--timeout-min", dest="timeout_min", type=float, help=f"default {DEFAULTS['timeout_min']:g}")
    s.add_argument("--max-budget-usd", dest="max_budget_usd", type=float, help="per-trial spending cap")
    s.add_argument("--cloud", action="store_true", default=None,
                   help="tell every arm what a cloud chat is told: commit and push to its own branch")
    s.add_argument("--dry-run", action="store_true", help="build the folders and print the commands only")
    s.add_argument("--keep", action="store_true", help="keep each trial folder for inspection")
    s.add_argument("--save-output", dest="save_output", action="store_true",
                   help="save each trial's final project as evals/runs/<run>.out/<task>.<arm>.<n>.tar.gz, for quality judging")
    s.add_argument("--no-git", action="store_true", help="do not make the folders git repositories")
    s.add_argument("--save-raw", action="store_true", help="also save each CLI result JSON beside the run file")
    s.add_argument("--import", dest="do_import", action="store_true",
                   help="after the run, import its rows (brain learn import-trials) and consolidate")
    s.add_argument("--score", choices=("pass", "quality"), default="pass",
                   help="quality: tasks from evals/quality; A and B per trial, C per matched pair after the run")
    s.add_argument("--judge-model", dest="judge_model", default="opus", help="quality judge model (default opus)")
    s.add_argument("--judge-effort", dest="judge_effort", default="high", help="quality judge effort (default high)")
    s.add_argument("--judge-n", dest="judge_n", type=int, default=3, help="rubric judge runs per output (default 3)")
    claude_opts(s)
    s.set_defaults(func=cmd_run)
    s = sub.add_parser("report", help="per-arm summary and the paired verdicts")
    s.add_argument("run")
    s.add_argument("--prereg", help="pre-registration id, e.g. whole-brain-v1")
    s.add_argument("--quality", action="store_true",
                   help="quality table per kind and arm: mean, 90%% interval, pairwise win rate, wall time, cost")
    s.set_defaults(func=cmd_report)
    s = sub.add_parser("gate", help="regression gate: a fixed ~18-task sample, candidate vs baseline; exit 0 only if no kind lost")
    s.add_argument("--candidate", required=True, help="variant under evals/variants/ (or an arm)")
    s.add_argument("--baseline", default="full", help="variant or arm to beat (default full: the brain as it is)")
    s.add_argument("--jobs", type=int, default=3, help="trial processes at once (default 3)")
    s.add_argument("--max-cost", dest="max_cost", type=float, default=20.0, help="refuse to start above this many dollars at list price (default 20)")
    s.add_argument("--run", help="run file name (default gate-<candidate>-<time>)")
    s.add_argument("--dry-run", action="store_true", help="print the sample, cost and time estimate only")
    s.add_argument("--tasks", help="run only these sample tasks (restart-safe parts; use with --run)")
    s.add_argument("--verdict-only", dest="verdict_only", action="store_true",
                   help="print the verdict from --run's file without running anything")
    claude_opts(s)
    s.set_defaults(func=cmd_gate)
    s = sub.add_parser("check-layout", help="one cheap call per arm: is CLAUDE.md, are the skills loaded?")
    claude_opts(s)
    s.set_defaults(func=cmd_check_layout)

    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except (WholeError, E.EvalError) as e:
        print(e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
