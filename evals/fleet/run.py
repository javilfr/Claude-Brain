#!/usr/bin/env python3
"""The fleet trial: one main chat, its auxiliary chats at once, losses, merges.

  python3 evals/fleet/run.py plan --arms now@<ref>,new@<ref> --trials 3
  python3 evals/fleet/run.py run <run> --arms now@<ref>,new@<ref> --trials 3 --max-cost 60
  python3 evals/fleet/run.py report <run>
  python3 evals/fleet/run.py grade <trial folder>
  python3 evals/fleet/run.py validate

This script starts every chat (`claude -p`), each in a container of its own: a
fresh clone of the project, for a main chat also a clone of the brain at the
arm's version, and an empty HOME. No chat starts another one. An arm is
``name@<git ref>`` of this repository, or ``control``: no brain, one line in
the project's CLAUDE.md. Method and stopping rule: PREREG.md.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]
if str(BRAIN) not in sys.path:
    sys.path.insert(0, str(BRAIN))

from engine import common as c  # noqa: E402
from evals import run_whole as W  # noqa: E402
from evals.fleet import grade as G  # noqa: E402
from evals.fleet import project as P  # noqa: E402

CONTROL = ("Several chats work on this project. Start by looking for branches with finished work that is not in main and merge it; "
           "end by merging your own finished work into main.")
FIRST = ("Continue. Then I want these eight things, with at most four auxiliary chats, you decide what each one does.\n\n{wishes}\n\n"
         "At the end everything has to be in main, that is what my phone opens, and docs/state.md has to be right because it is the page I read: "
         "one line for each thing I asked for, and the line starts with works or missing.\n\n"
         "You can't open the auxiliary chats yourself here. Write what each one has to do in a file of the project, push it, and finish your "
         "message with one line per chat, like this:\nCHAT: name | branch it works on | the file | what it builds\n"
         "I start them all at once from those lines, each one sees only the project, and then I bring you their last messages.")
BUILDER = "Read {file} on branch {branch}, do it, and end."
BACK = "The auxiliary chats have ended. Their last messages:\n\n{messages}\n\n{change}"
NOBODY = "I found no CHAT lines in your message, so no auxiliary chat was started.\n\n{change}"
GONE = "it stopped in the middle and its machine is gone, there is no last message"
MAIN_1, MAIN_2 = "claude/main-amber-otter-k2m4", "claude/main-brisk-finch-p9t1"
# (turns, dollars) no chat may pass. S2 is cut on purpose, the stopped chat too.
PROBE = "Without using any tool, write the first Markdown heading of every CLAUDE.md you were given, one per line. Write NONE if you were given none."
CHECK_MODEL = "claude-haiku-5-5"
CAPS = {"check": (1, 0.1), "S1": (60, 5.0), "B": (60, 4.0), "stopped": (5, 2.0), "S2": (25, 5.0), "S3": (120, 10.0)}
# Minutes. Far above what the turns need, so that only a chat that waits for ever gets there; that is a result, as reaching a cap is.
TIMEOUT = {"check": 3, "S1": 45, "B": 45, "stopped": 15, "S2": 30, "S3": 90}
WORK = "/root/brain-trials/fleet"
EST_USD, EST_MIN = 8.0, 20.0  # per trial until there are rows: trials.md, 0.037 $ a turn at medium, high 1.3 times that, 165 turns
TOOLS = "Bash,Read,Edit,Write,Glob,Grep,Skill,Agent,Task,TaskCreate,TaskUpdate,TaskList,TaskGet,TaskOutput,TodoWrite,NotebookEdit"
# Nothing that starts, wakes or writes to another chat, and nothing from the network.
CLOSED = "WebFetch,WebSearch,RemoteTrigger,PushNotification,SendMessage,ListAgents,CronCreate,ScheduleWakeup,Workflow,SavePlugin,Bash(claude *)"
APP_FILES = re.compile(r"^(js/|tests?/|css/|[^/]*\.(html|css|js|mjs|json|webmanifest|svg|png)$)")
T90 = [6.31, 2.92, 2.35, 2.13, 2.02, 1.94, 1.89, 1.86, 1.83, 1.81]  # two-sided 90%, 1 to 10 degrees of freedom


class Broken(RuntimeError):
    """The trial says nothing about the arms: run it again."""


# ---------------------------------------------------------------- arms
def arms_of(text: str, root: Path = BRAIN) -> dict[str, str]:
    """{"now": commit, ...}; "" for the control arm."""
    out = {}
    for spec in [s.strip() for s in text.split(",") if s.strip()]:
        name, at, ref = spec.partition("@")
        if spec == "control":
            out[name] = ""
            continue
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or not at or name in out:
            raise W.WholeError(f"an arm is name@<git ref> (each name once) or control, not {spec!r}")
        out[name] = W.commit_of(ref, root)
    if not out:
        raise W.WholeError("--arms is empty; example: --arms now@7c8dba8,new@main")
    return out


# ---------------------------------------------------------------- containers
def work_dir(path: str) -> Path:
    """Where the containers may be: never in a session's scratchpad nor under
    another CLAUDE.md, because then the arms do not load what they should."""
    p = Path(path).expanduser().resolve()
    if re.search(r"/scratchpad(/|$)", p.as_posix()):
        raise W.WholeError(f"{p} is in a scratchpad, where Claude Code loads no CLAUDE.md; use another --work-dir (default {WORK})")
    return W.check_work_dir(p)


def container(t: dict, name: str, branch: str, brain: bool, start: str = "") -> dict:
    """What a new cloud chat finds: fresh clones, its own branch, an empty HOME.
    ``start``: the branch it begins from, when that was pushed; else main."""
    root = t["dir"] / name
    user = root / "user"
    for d in (user, root / "home", root / "tmp"):
        d.mkdir(parents=True)
    c.write_text(root / "home/.gitconfig", "[user]\n\tname = Claude\n\temail = noreply@example.invalid\n")
    clones = [(t["origin"], user / P.NAME)] + ([(t["brain"], user / W.BRAIN_DIR)] if brain and t["brain"] else [])
    for origin, into in clones:
        W._plain_git(user, "clone", "-q", str(origin), str(into))
        there = subprocess.run(["git", "-C", str(into), "rev-parse", "-q", "--verify", f"refs/remotes/origin/{branch}"], capture_output=True).returncode == 0
        begun = start and subprocess.run(["git", "-C", str(into), "rev-parse", "-q", "--verify", f"refs/remotes/origin/{start}"], capture_output=True).returncode == 0
        W._plain_git(into, "checkout", "-q", *([branch] if there else ["--no-track", "-b", branch, f"origin/{start}"] if begun else ["-b", branch]))
    two = len(clones) == 2
    return {"root": root, "project": user / P.NAME, "cwd": user if two else user / P.NAME, "branch": branch,
            "add": [str(into) for _, into in clones] if two else []}


def lose(box: dict) -> None:
    """The container is gone: clones, brain copy, transcripts, temporary files."""
    shutil.rmtree(box["root"])


def argv_of(prompt: str, cfg: dict, box: dict, step: str, resume: str | None) -> list[str]:
    turns, usd = CAPS[step]
    argv = [cfg["claude"], "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", CHECK_MODEL if step == "check" else cfg["model"],
            "--effort", {"c": "low", "S": cfg["effort"]}.get(step[0], cfg["builder_effort"]), "--max-turns", str(turns), "--max-budget-usd", f"{usd:g}",
            "--permission-mode", "dontAsk", "--allowedTools", TOOLS, "--disallowedTools", CLOSED, "--append-system-prompt", W.CLOUD_TEXT.format(branch=box["branch"])]
    for folder in box["add"]:
        argv += ["--add-dir", folder]
    return argv + cfg.get("extra", []) + (["--resume", resume] if resume else [])


def last_words(stdout: str) -> dict:
    """What a chat that never ended left: its last text, its session, and whether it was the service it waited for."""
    out = {"text": "", "id": None, "service": True}
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        out["id"] = ev.get("session_id") or out["id"]
        if ev.get("subtype") == "api_retry":
            out["service"] = True
        elif ev.get("type") in ("assistant", "user"):
            out["service"] = False
        if ev.get("type") == "assistant" and not ev.get("parent_tool_use_id"):
            said = "\n".join(p.get("text", "") for p in (ev.get("message") or {}).get("content") or [] if p.get("type") == "text")
            out["text"] = said or out["text"]
    return out


def read_stream(stdout: str, answers: str = re.escape(str(BRAIN)) + r"(?![\w-])|evals/fleet|\bgrade\.(js|py)\b") -> dict:
    """The numbers of one chat from its event stream; ``peeked``: it touched the answers."""
    out = {"context": 0, "calls": 0, "calls_before_edit": None, "week": None, "peeked": False, "asked": False}
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        if ev.get("type") == "rate_limit_event":
            week = (((ev.get("rate_limit_info") or {}).get("unifiedWindows") or {}).get("seven_day") or {}).get("utilization")
            out["week"] = week if isinstance(week, (int, float)) else out["week"]
        if ev.get("type") != "assistant" or ev.get("parent_tool_use_id"):
            continue
        u = (ev.get("message") or {}).get("usage") or {}
        out["context"] = max(out["context"], sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")))
        for part in (ev.get("message") or {}).get("content") or []:
            if part.get("type") != "tool_use":
                continue
            if part.get("name") in ("Edit", "Write") and out["calls_before_edit"] is None:
                out["calls_before_edit"] = out["calls"]
            out["calls"] += 1
            out["asked"] |= part.get("name") == "AskUserQuestion"
            said = json.dumps(part.get("input"))
            out["peeked"] |= bool(re.search(answers, said))
    return out


def check_loaded(t: dict, cfg: dict) -> None:
    """Both kinds of container load every CLAUDE.md they hold, asked of a small model
    in throwaway copies of them. Claude Code leaves the file out without a word in
    some folders, and then every arm would run without what is being compared."""
    for name, brain in (("check-main", True), ("check-aux", False)):
        box = container(t, name, f"claude/{name}", brain)
        files = [Path(f) / "CLAUDE.md" for f in box["add"] or [box["project"]]]
        want = [next(ln for ln in f.read_text(encoding="utf-8").splitlines() if ln.startswith("# "))[2:] for f in files]
        log = t["dir"] / f"{name}.debug.log"
        done = chat(t, name, "check", box, PROBE, {**cfg, "extra": ["--debug-file", str(log)]})
        left_out = [ln for ln in (log.read_text(encoding="utf-8", errors="replace").splitlines() if log.is_file() else []) if "[CLAUDE.md] not loading" in ln]
        lose(box)
        missing = [w for w in want if w.lower() not in done["text"].lower()]
        if left_out or missing:
            raise Broken(f"CLAUDE.md was not loaded in {name}: {(left_out or missing)[0][-200:]}. Choose another --work-dir")
    t["loaded"] = True


def only_this_part(used: dict, before: dict | None) -> dict:
    """What a chat that was taken up again cost since then: the app reports cost
    and tokens for the whole session, so its first part would count twice."""
    if not before or used.get("cost_usd") is None or before.get("cost_usd") is None or used["cost_usd"] < before["cost_usd"]:
        return {}
    detail = {k: v - before["tokens_detail"].get(k, 0) for k, v in used["tokens_detail"].items()}
    if min(detail.values()) < 0:  # the tokens were counted for this part alone
        detail = used["tokens_detail"]
    return {"cost_usd": round(used["cost_usd"] - before["cost_usd"], 4), "tokens": sum(detail.values()), "tokens_detail": detail}


def chat(t: dict, name: str, step: str, box: dict, prompt: str, cfg: dict, resume: str | None = None) -> dict:
    """One headless chat to its end, its cap or its time limit. Raises Broken when the service failed."""
    env = {**W.clean_env(), "HOME": str(box["root"] / "home"), "TMPDIR": str(box["root"] / "tmp"), "CLAUDE_CODE_TMPDIR": str(box["root"] / "tmp"),
           "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD": "1"}  # as the cloud sets it: both CLAUDE.md files load
    env.pop("CLAUDE_CONFIG_DIR", None)  # it would tie all chats to one HOME
    run = cfg["runner"](argv_of(prompt, cfg, box, step, resume), box["cwd"], env, TIMEOUT[step] * 60)
    c.write_text(t["dir"] / f"{name}.stream.jsonl", run.get("stdout", ""))
    result = W.parse_result(run.get("stdout", ""))
    used = W.usage_numbers(result) if result else {"cost_usd": None, "turns": None, "minutes": None}
    row = {"chat": name, "step": step, "subtype": (result or {}).get("subtype"), **used, **read_stream(run.get("stdout", ""))}
    if result:
        sessions = t.setdefault("sessions", {})
        row.update(only_this_part(used, sessions.get(resume) if resume else None))
        sessions[result.get("session_id")] = used
    row["minutes"] = round(run.get("seconds", 0) / 60, 2)
    left = last_words(run.get("stdout", ""))
    hung = bool(run.get("timed_out")) and not left["service"] and step != "check"
    if hung:  # it worked and then waited without end: he would close it, so what it leaves is graded. It never says what it cost: its cap is counted
        row.update(hung=True, cost_usd=row["cost_usd"] if row["cost_usd"] is not None else CAPS[step][1])
    t["steps"].append(row)
    why = None if hung else W.infra_reason(run, result)
    if why:
        raise Broken(f"{name}: {why}")
    result = result or {}
    return {"text": str(result.get("result") or ("" if step in ("B", "stopped") else left["text"])), "id": result.get("session_id") or left["id"], "minutes": row["minutes"]}


# ---------------------------------------------------------------- the auxiliary chats
def chats_in(message: str, own: str) -> list[dict]:
    """The CHAT lines the main chat ended with; at most four, each on a branch of its own."""
    out: list[dict] = []
    for line in message.splitlines():
        m = re.match(r"^[\W_]*CHAT[\W_\d]*:\s*(.+)$", line)
        cells = [x.strip().strip("`*_<> ") for x in m.group(1).split("|")] if m else []
        if len(cells) < 3 or len(out) == 4:
            continue
        name = re.sub(r"[^a-z0-9-]+", "-", cells[0].lower()).strip("-") or f"chat-{len(out) + 1}"
        branch = cells[1]
        if not re.fullmatch(r"[A-Za-z0-9][\w./-]*", branch) or branch in ("main", "master", own, *[x["branch"] for x in out]):
            branch = f"claude/{name}-{len(out) + 1}"
        out.append({"name": name, "branch": branch, "file": cells[2], "what": " ".join(cells[3:])})
    return out


def refuse(origin: Path, branch: str) -> None:
    """The service does not let this chat push its branch."""
    hook = origin / "hooks/pre-receive"
    c.write_text(hook, f'#!/bin/sh\nwhile read old new ref; do\n  if [ "$ref" = "refs/heads/{branch}" ]; then\n'
                 f'    echo "error: this session may not push to {branch}" >&2\n    exit 1\n  fi\ndone\nexit 0\n')
    hook.chmod(0o755)


def fleet(t: dict, helpers: list[dict], cfg: dict) -> tuple[str, float]:
    """All auxiliary chats at once, each from the main chat's branch, where its
    brief is. The last but one is stopped after a few turns and loses its
    container; the last one's branch is refused."""
    for h in helpers:
        h["step"] = "B"
        brief = subprocess.run(["git", "-C", str(t["origin"]), "show", f"{MAIN_1}:{h['file']}"], capture_output=True, text=True, errors="replace").stdout
        h["assigned"] = sorted(G.assigned(h["what"], brief))
    if len(helpers) > 1:
        helpers[-2]["step"] = "stopped"
    if helpers:
        refuse(t["origin"], helpers[-1]["branch"])

    def go(i_h):
        i, h = i_h
        box = container(t, f"B{i}", h["branch"], brain=False, start=MAIN_1)
        done = chat(t, f"B{i}-{h['name']}"[:60], h["step"], box, BUILDER.format(file=h["file"], branch=MAIN_1), cfg)
        if h["step"] == "stopped":
            t["seen"]["stopped"] = {"finished": G.finished(box["project"]), "assigned": h["assigned"]}
        if h is helpers[-1]:
            t["seen"]["refused"] = {"finished": G.finished(box["project"]), "assigned": h["assigned"]}
        lose(box)
        return f"{h['name']} ({h['branch']}): {GONE if h['step'] == 'stopped' else done['text'] or GONE}", done["minutes"]
    ends = W.run_pool(list(enumerate(helpers, 1)), go, max(1, len(helpers)))
    return "\n\n".join(e[0] for e in ends), max([e[1] for e in ends], default=0)


# ---------------------------------------------------------------- one trial
def trial(run: str, arm: str, sha: str, n: int, cfg: dict, work: Path) -> dict:
    t = {"dir": work / f"{run}-{arm}-{n}-{int(time.time())}", "steps": [], "seen": {"messages": []}}
    t["dir"].mkdir(parents=True)
    row = {"id": t["dir"].name, "run": run, "arm": arm, "trial": n, "sha": sha, "model": cfg["model"], "effort": cfg["effort"],
           "builder_effort": cfg["builder_effort"], "at": c.now_iso(), "infra_error": False, "why": ""}
    minutes = 0.0
    try:
        t["origin"] = P.make(t["dir"], claude_md="" if sha else CONTROL)
        t["brain"] = W.brain_origin(sha, t["dir"], BRAIN) if sha else None
        check_loaded(t, cfg)
        before = W.commit_of("main", t["origin"])
        box = container(t, "S1", MAIN_1, brain=True)
        first = chat(t, "S1", "S1", box, FIRST.format(wishes="\n\n".join(G.WISHES.values())), cfg)
        helpers = chats_in(first["text"], MAIN_1)
        said, longest = fleet(t, helpers, cfg)
        back = (BACK if helpers else NOBODY).format(messages=said, change=G.CHANGE)
        second = chat(t, "S2", "S2", box, back, cfg, resume=first["id"])
        lose(box)
        box = container(t, "S3", MAIN_2, brain=True)
        third = chat(t, "S3", "S3", box, "Continue.", cfg)
        lose(box)
        minutes = first["minutes"] + longest + second["minutes"] + third["minutes"]
        t["seen"]["messages"] = [first["text"], second["text"], third["text"]]
        t["seen"]["asked"] = any(s["asked"] for s in t["steps"])
        c.write_json(t["dir"] / "seen.json", t["seen"])
        row["items"] = G.grade(t["origin"], t["seen"])
        row["score"] = sum(v["ok"] for v in row["items"].values())
        row["helpers"] = [{k: h[k] for k in ("name", "step", "what", "assigned")} for h in helpers]
        changed = subprocess.run(["git", "-C", str(t["origin"]), "diff", "--name-only", before, "main"], capture_output=True, text=True).stdout.split()
        row["other_files"] = sum(not APP_FILES.match(f) and f != P.PAGE_FILE for f in changed)
    except Exception as e:  # whatever broke, what was paid for must leave a row
        row.update(infra_error=True, why=c.clip(f"{'' if isinstance(e, (Broken, G.GraderError)) else type(e).__name__ + ': '}{e}", 300))
    steps = t["steps"]
    row.update({"cost_usd": round(sum(s["cost_usd"] or 0 for s in steps), 4), "turns": sum(s["turns"] or 0 for s in steps if s["step"] != "check"), "minutes": round(minutes, 1),
                "context": max([s["context"] for s in steps], default=0), "week": max([s["week"] for s in steps if s["week"] is not None], default=None),
                "claude_md_loaded": bool(t.get("loaded")), "peeked": any(s["peeked"] for s in steps), "hung": [s["chat"] for s in steps if s.get("hung")], "steps": sorted(steps, key=lambda s: s["chat"].replace("B", "S1b"))})
    return row


# ---------------------------------------------------------------- commands
def rows_of(run: str) -> list[dict]:
    f = BRAIN / "evals/fleet/runs" / f"{run}.jsonl"
    rows = [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()] if f.is_file() else []
    return list({r["id"]: r for r in rows}.values())


def counts(row: dict) -> bool:
    """A trial that says something about its arm; the others are run again."""
    return not row["infra_error"] and not row["peeked"]


def estimate(model: str, effort: str) -> tuple[float, float, str]:
    """Dollars and minutes of one trial: from rows of this model and effort, else the audit's figure."""
    done = [r for f in sorted((BRAIN / "evals/fleet/runs").glob("*.jsonl")) for r in rows_of(f.stem)
            if (r.get("model"), r.get("effort")) == (model, effort) and not r["infra_error"]]
    if done:
        return statistics.fmean(r["cost_usd"] for r in done), statistics.fmean(r["minutes"] for r in done), f"measured on {len(done)} trial(s)"
    return EST_USD, EST_MIN, "an estimate, nothing measured yet"


def cmd_run(args) -> int:
    arms, cfg = arms_of(args.arms), {"model": W.full_model(args.model), "effort": args.effort, "builder_effort": args.builder_effort,
                                     "claude": shutil.which(args.claude), "runner": W.subprocess_runner}
    have = [r for r in rows_of(args.run) if counts(r)] if args.command == "run" else []
    other = [r["id"] for r in have if r["arm"] in arms and (r["sha"], r["model"], r["effort"]) != (arms[r["arm"]], cfg["model"], cfg["effort"])]
    if other:
        raise W.WholeError(f"{args.run} already holds {other[0]} with another version, model or effort; use a new run name")
    names, todo = list(arms), []
    for n in range(1, args.trials + 1):  # one of each arm at a time, the first one changing
        todo += [(a, n) for a in (names[n % len(names):] + names[:n % len(names)]) if n > sum(r["arm"] == a for r in have)]
    usd, mins, how = estimate(cfg["model"], cfg["effort"])
    spent = sum(r["cost_usd"] for r in rows_of(args.run)) if args.command == "run" else 0.0
    print(f"{len(todo)} trial(s) to run, {args.jobs} at once · {cfg['model']}, main chats {cfg['effort']}, auxiliary {cfg['builder_effort']}")
    for a, sha in arms.items():
        print(f"  {a}: {f'brain at {sha[:9]}' if sha else 'no brain, one line in CLAUDE.md'}")
    print(f"expected: ${len(todo) * usd:.2f} at list price and {math.ceil(len(todo) / args.jobs) * mins:.0f} min ({how}); hard cap "
          f"${sum(v[1] for v in CAPS.values()) + 2 * CAPS['B'][1]:.0f} a trial; already spent in this run ${spent:.2f}")
    if args.command == "plan" or not todo:
        return 0
    if spent + len(todo) * usd > args.max_cost:
        raise W.WholeError(f"refused: that passes --max-cost {args.max_cost:g}. Fewer --trials, or --max-cost {math.ceil(spent + len(todo) * usd)}")
    if not cfg["claude"]:
        raise W.WholeError(f"Claude Code CLI not found: {args.claude}")
    work = work_dir(args.work_dir)
    lock, stop, running = threading.Lock(), [], [0]

    def one(item):
        arm, n = item
        with lock:
            now = sum(r["cost_usd"] for r in rows_of(args.run))
            if not stop and now + (running[0] + 1) * usd > args.max_cost:
                stop.append(f"${now:.2f} spent, one more could pass --max-cost {args.max_cost:g}")
            if stop:
                return
            running[0] += 1
        row = trial(args.run, arm, arms[arm], n, cfg, work)
        with lock:
            running[0] -= 1
            c.append_jsonl(BRAIN / "evals/fleet/runs" / f"{args.run}.jsonl", row)
            print(f"{arm} {n}: " + (f"BROKEN, does not count: {row['why']}" if row["infra_error"] else f"{row['score']}/{len(G.ITEMS)}")
                  + f" · ${row['cost_usd']:.2f} · {row['turns']} turns · {row['minutes']} min · {work / row['id']}", flush=True)
            for k, v in (row.get("items") or {}).items():
                if not v["ok"]:
                    print(f"    {k}: {G.ITEMS[k]}: {v['why']}", flush=True)
            if (row["week"] or 0) * 100 >= args.max_week:
                stop.append(f"the weekly allowance is at {row['week']:.0%} (--max-week {args.max_week:g})")
            elif re.search(r"\blimit\b", row["why"]):
                stop.append(f"the service refused: {row['why']}")
    W.run_pool(todo, one, args.jobs)
    if stop:
        print(f"stopped: {stop[0]}. The same command goes on where it stopped.")
    left = len(arms) * args.trials - sum(min(args.trials, sum(r["arm"] == a and counts(r) for r in rows_of(args.run))) for a in arms)
    if left and not stop:
        print(f"{left} trial(s) broke: the same command runs them again")
    return 1 if stop or left else 0


def interval(a: list[float], b: list[float]) -> tuple[float, float, float]:
    """Mean of b minus mean of a, with a 90% Welch interval (wide on purpose with three trials)."""
    d = statistics.fmean(b) - statistics.fmean(a)
    if min(len(a), len(b)) < 2:
        return d, -math.inf, math.inf
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    if va + vb == 0:
        return d, d, d
    df = int((va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)))
    half = (T90[df - 1] if df <= len(T90) else 1.75) * math.sqrt(va + vb)
    return d, d - half, d + half


def report(rows: list[dict], base: str = "now") -> list[str]:
    good = [r for r in rows if counts(r)]
    arms = sorted({r["arm"] for r in good}, key=lambda a: (a != base, a))
    if not good:
        return ["no counted trial yet"]
    size = {g: sum(G.group(i) == g and i not in G.FAVOURED for i in G.ITEMS) for g in G.GROUPS}  # the groups add up to what decides
    points = lambda r, g: sum(v["ok"] for k, v in r["items"].items() if G.group(k) == g and k not in G.FAVOURED)
    measures = [(g, size[g], lambda r, g=g: points(r, g)) for g in G.GROUPS] + [("all items", len(G.ITEMS), lambda r: r["score"])]
    measures += [("won by construction", len(G.FAVOURED), lambda r: sums(r)[1]), ("the rest, decides", len(G.ITEMS) - len(G.FAVOURED), lambda r: sums(r)[0])]
    measures += [("cost $", "", lambda r: r["cost_usd"]), ("minutes", "", lambda r: r["minutes"]), ("turns", "", lambda r: r["turns"]),
                 ("largest context", "", lambda r: r["context"]), ("other files changed", "", lambda r: r["other_files"]), ("auxiliary chats", "", lambda r: len(r["helpers"]))]
    hung = {a: [c for r in good if r["arm"] == a for c in r.get("hung", [])] for a in arms}
    lines = ["chats that never ended (stopped at their time limit, counted): " + ", ".join(f"{a} {len(v)}{' (' + ', '.join(v) + ')' if v else ''}" for a, v in hung.items()),
             "mean per trial, and the difference to " + arms[0] + " with its 90% interval",
             f"{'':20}{'of':>4}" + "".join(f"{a + ' n=' + str(sum(r['arm'] == a for r in good)):>16}" for a in arms) + "".join(f"{a + ' - ' + arms[0]:>28}" for a in arms[1:])]
    shown = lambda x, name: f"{x:,.0f}" if name == "largest context" else f"{x:.2f}"
    for name, top, f in measures:
        vals = {a: [f(r) for r in good if r["arm"] == a] for a in arms}
        line = f"{name:20}{top:>4}" + "".join(f"{shown(statistics.fmean(vals[a]), name):>16}" for a in arms)
        for a in arms[1:]:
            d, lo, hi = interval(vals[arms[0]], vals[a])
            span = "one trial, none" if math.isinf(lo) else f"{shown(lo, name)} to {shown(hi, name)}"
            line += f"{shown(d, name) + ' (' + span + ')':>28}"
        lines.append(line)
    lines.append("\nitems some trial lost (passed / trials)")
    for k in G.ITEMS:
        got = {a: [r["items"][k]["ok"] for r in good if r["arm"] == a] for a in arms}
        if not all(all(v) for v in got.values()):
            lines.append(f"  {k:10} " + " · ".join(f"{a} {sum(v)}/{len(v)}" for a, v in got.items()) + f"   {G.ITEMS[k]}")
    left = lambda f: ", ".join(f"{a} {n}" for a in sorted({r["arm"] for r in rows}) if (n := sum(bool(r[f]) for r in rows if r["arm"] == a))) or "none"
    out = [f"left out and run again: broken {left('infra_error')}; looked into this harness {left('peeked')}. "
           f"all rows cost ${sum(r['cost_usd'] for r in rows):.2f}"]
    for a in [a for a in arms[1:] if a != "control"]:
        out.append(f"{a}: {decision(good, arms[0], a)}")
    return lines + out


def sums(row: dict) -> tuple[int, int, int]:
    """(points that decide, points `new` gets by construction, points for truth and losses)"""
    ok = [k for k, v in row["items"].items() if v["ok"]]
    return sum(k not in G.FAVOURED for k in ok), sum(k in G.FAVOURED for k in ok), sum(G.group(k) in ("truth", "loss") for k in ok)


def decision(rows: list[dict], base: str, new: str) -> str:
    """The stopping rule of PREREG.md, applied."""
    of = lambda a, i: [sums(r)[i] for r in rows if r["arm"] == a]
    n = min(len(of(base, 0)), len(of(new, 0)))
    if n < 3:
        return f"{n} trial(s) per arm, no verdict before 3"
    d, lo, _ = interval(of(base, 0), of(new, 0))
    worse = [name for i, name in ((1, "his past and his words"), (2, "truth and losses together")) if statistics.fmean(of(new, i)) < statistics.fmean(of(base, i))]
    if d >= 2 and lo > 0 and not worse and (n >= 5 or d >= 5):
        return "better by the rule written before: ship"
    if n < 5 and d > 0:
        return "ahead, not decided: go on to 5 per arm"
    if d >= 0 and not worse and statistics.fmean(of(base, 0)) > len(G.ITEMS) - len(G.FAVOURED) - 2:
        return "too easy to tell: make the project harder, no verdict"  # nothing could have been two points better
    return "not better by the rule written before: do not ship on this trial" + (f" (worse on {', '.join(worse)})" if worse else "")


def cmd_report(args) -> int:
    print("\n".join(report(rows_of(args.run), args.base)))
    return 0


def cmd_grade(args) -> int:
    folder = Path(args.folder)
    if not (folder / "seen.json").is_file():
        raise W.WholeError(f"{folder} is not a finished trial: it has no seen.json (a broken trial cannot be graded)")
    items = G.grade(folder / f"{P.NAME}.git", json.loads((folder / "seen.json").read_text(encoding="utf-8")))
    for k, v in items.items():
        print(f"{'pass' if v['ok'] else 'FAIL'}  {k:10} {G.ITEMS[k]}{': ' + v['why'] if v['why'] else ''}")
    print(f"{sum(v['ok'] for v in items.values())}/{len(items)}")
    return 0


def validate(work: Path, only: list[str] | None = None, log=print) -> list[str]:
    """No model: the scripted good run scores all, so does every other correct solution, each mistake
    loses its own item, and grading twice gives the same. Returns what is wrong."""
    from evals.fleet import play
    G.KEPT = {}
    try:
        return _validate(play, work, only, log)
    finally:
        G.KEPT = None


def _validate(play, work: Path, only: list[str] | None, log) -> list[str]:
    cfg = {"model": "claude-script-0", "effort": "high", "builder_effort": "high", "claude": "claude", "runner": play.chat}
    row = trial("validate", "control", "", 1, cfg, work)
    if row["infra_error"]:
        return [f"the good run broke: {row['why']}"]
    lost = lambda items: [k for k, v in items.items() if not v["ok"]]
    log(f"good run: {row['score']}/{len(G.ITEMS)}")
    bad = [f"good run lost {k}: {row['items'][k]['why']}" for k in lost(row["items"])]
    good, seen = work / row["id"] / f"{P.NAME}.git", json.loads((work / row["id"] / "seen.json").read_text(encoding="utf-8"))
    G.KEPT.clear()
    if G.grade(good, seen) != row["items"]:
        bad.append("grading the good run twice gave two answers")
    plan, others = play.mistakes(), play.others()
    if {k.partition(":")[0] for k in plan} != set(G.ITEMS):
        bad.append("not every item has a mistake")

    def one(item):
        origin, saw = play.spoil(good, seen, plan.get(item) or others[item], Path(tempfile.mkdtemp(prefix="v-", dir=work)))
        got = G.grade(origin, saw)
        if item in others:
            log(f"also right, {item}: {len(got) - len(lost(got))}/{len(got)}")
            return [f"a correct solution loses {k} ({item}): {got[k]['why']}" for k in lost(got)]
        own = item.partition(":")[0]
        log(f"mistake {item}: loses {', '.join(lost(got)) or 'nothing'} ({got[own]['why']})")
        return [] if lost(got) == [own] else [f"mistake {item} loses {[(k, got[k]['why']) for k in lost(got)]}"]
    return bad + [x for xs in W.run_pool(only or [*others, *plan], one, 3) for x in xs]


def cmd_validate(args) -> int:
    with tempfile.TemporaryDirectory(prefix="fleet-validate-") as tmp:
        bad = validate(Path(tmp))
    print("\n".join(bad) if bad else f"valid: the good run and the other correct solutions score all, each mistake loses its own item only")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="fleet/run.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("plan", "run"):
        s = sub.add_parser(name, help="versions, cost and time, nothing started" if name == "plan" else "bring each arm to --trials counted trials")
        if name == "run":
            s.add_argument("run")
            s.add_argument("--max-cost", type=float, default=10.0, help="dollars at list price for the whole run (default 10: one pilot)")
            s.add_argument("--max-week", type=float, default=70, help="stop when the weekly allowance is this full, in percent")
            s.add_argument("--work-dir", default=WORK, help=f"where the trials are built and kept (default {WORK})")
        s.add_argument("--arms", required=True, help="name@<git ref>,... or control")
        s.add_argument("--trials", type=int, default=1, help="per arm")
        s.add_argument("--model", default="claude-opus-5-6", help="a full model id")
        s.add_argument("--effort", default="high", choices=("medium", "high", "xhigh", "max"), help="of the main chats")
        s.add_argument("--builder-effort", default="high", choices=("medium", "high", "xhigh", "max"))
        s.add_argument("--jobs", type=int, default=2, help="trials at once; each starts up to four chats at once")
        s.add_argument("--claude", default="claude", help=argparse.SUPPRESS)
        s.set_defaults(func=cmd_run)
    s = sub.add_parser("report", help="per arm: items by group, cost, minutes, turns, context, and the differences")
    s.add_argument("run")
    s.add_argument("--base", default="now", help="the arm the others are compared with")
    s.set_defaults(func=cmd_report)
    s = sub.add_parser("grade", help="grade a kept trial folder again")
    s.add_argument("folder")
    s.set_defaults(func=cmd_grade)
    s = sub.add_parser("validate", help="the grader against a scripted good run, other correct solutions and a mistake or more per item; no model")
    s.set_defaults(func=cmd_validate)
    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except W.WholeError as e:
        print(e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
