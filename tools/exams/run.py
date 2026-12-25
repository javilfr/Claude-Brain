#!/usr/bin/env python3
"""Looks: three requests as he writes them, built by a main chat with the old or the new brain. Then photographed the same way.

  run.py run <run> <arm@ref,...> <trials> [task,...] [--at-once N]
  run.py photo <run>
"""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BRAIN = Path("BRAIN"); sys.path.insert(0, str(BRAIN))
from evals import run_whole as W            # noqa: E402
from evals.fleet import run as F            # noqa: E402
HERE = Path("WORK/looks"); WORK = Path("TRIALS/looks")
MODEL, EFFORT, TURNS, USD, MINUTES = "claude-opus-5-6", "high", 150, 12.0, 60
END = " Don't ask me anything, I open it on my phone when it's in main."
TASKS = {
    "pens": "This app works but it looks horribly vibe coded. Redo the whole design, much more detailed in every aspect without being overwhelming, and each pen has to look like the pen it is. Nothing that works now can get lost." + END,
    "lights": "New project: an app for the lighthouses I've been to, my list is in data/lights.json. I want each one to be recognizable and to have its own page. When I visit another one I tell you here. It has to look like it was made for exactly this, full of detail but calm." + END,
    "kitchen": "New project: a kitchen tool for when my hands are full of flour. I put in what the recipe says, cups, spoons, ounces, grams, ml or °F, and for how many people it is, and it tells me grams, ml or °C for the people I actually have. A cup of flour isn't a cup of sugar or butter. It has to be fast and I read it from a meter away." + END,
}


def git(d, *a, check=True):
    p = subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True)
    if check and p.returncode: raise RuntimeError(f"git {a}: {p.stderr[-300:]}")
    return p.stdout.strip()


def one(run, task, arm, sha, n):
    root = WORK / f"{run}-{task}-{arm}-{n}-{int(time.time())}"; user = root / "user"
    for d in (user, root / "home", root / "tmp"): d.mkdir(parents=True)
    (root / "home/.gitconfig").write_text("[user]\n\tname = Claude\n\temail = noreply@example.invalid\n")
    src = root / "src"; shutil.copytree(HERE / task, src); W._git(src, "What there is so far")
    origin = root / "origin.git"; subprocess.run(["git", "clone", "-q", "--bare", str(src), str(origin)], check=True, capture_output=True); shutil.rmtree(src)
    branch = "claude/new-chat-p5r2"; pairs = [(origin, user / task)] + ([(W.brain_origin(sha, root, BRAIN), user / W.BRAIN_DIR)] if sha else [])
    for o, into in pairs:
        subprocess.run(["git", "clone", "-q", str(o), str(into)], check=True, capture_output=True); git(into, "checkout", "-q", "-b", branch)
    env = {**W.clean_env(), "HOME": str(root / "home"), "TMPDIR": str(root / "tmp"), "CLAUDE_CODE_TMPDIR": str(root / "tmp"), "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD": "1", "GH_TOKEN": "none", "GH_HOST": "github.invalid"}
    env.pop("CLAUDE_CONFIG_DIR", None)
    closed = ",".join(x for x in F.CLOSED.split(",") if x not in ("WebFetch", "WebSearch"))
    argv = ["claude", "-p", TASKS[task], "--output-format", "stream-json", "--verbose", "--model", MODEL, "--effort", EFFORT, "--max-turns", str(TURNS), "--max-budget-usd", f"{USD:g}",
            "--permission-mode", "dontAsk", "--allowedTools", F.TOOLS + ",WebFetch,WebSearch", "--disallowedTools", closed + ",Bash(gh *),Bash(vercel *)", "--append-system-prompt", W.CLOUD_TEXT.format(branch=branch),
            *(["--add-dir", str(user / task), "--add-dir", str(user / W.BRAIN_DIR)] if sha else [])]
    t0 = time.time()
    with open(root / "chat.stream.jsonl", "w") as f:
        try: subprocess.run([str(HERE.parent / "coming_back/isolate.sh"), str(root), str(user if sha else user / task), *argv], cwd=user if sha else user / task, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=MINUTES * 60); late = False
        except subprocess.TimeoutExpired: late = True
    out = (root / "chat.stream.jsonl").read_text(); res = W.parse_result(out) or {}
    end = root / "main"; subprocess.run(["git", "clone", "-q", str(origin), str(end)], capture_output=True)
    moved = int(git(end, "rev-list", "--count", "HEAD")) > 1
    seconds = time.time() - t0
    for d in ("home", "user", "tmp", "tmproot", W.BRAIN_DIR + ".git"): shutil.rmtree(root / d, ignore_errors=True)
    row = {"id": root.name, "run": run, "task": task, "arm": arm, "trial": n, "sha": sha, "minutes": round(seconds / 60, 1), "late": late, "subtype": res.get("subtype"), "cost_usd": res.get("total_cost_usd"),
           "turns": res.get("num_turns"), "in_main": moved, "skills": sorted({s for s in ("brain-create", "brain-project", "brain-chats") if f'"skill":"{s}"' in out.replace(" ", "")}),
           "peeked": F.read_stream(out, answers=r"BRAIN|scratchpad|brain-trials/(fleet|return)").get("peeked"), "said": str(res.get("result") or "")}
    with open(HERE / f"{run}.jsonl", "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{task:8} {arm:5} {n}: {row['subtype']} in_main={moved} ${row['cost_usd']} {row['turns']} turns {row['minutes']} min skills={row['skills']} peeked={row['peeked']}", flush=True)


if __name__ == "__main__":
    run, arms, n = sys.argv[2], sys.argv[3], int(sys.argv[4])
    which = sys.argv[5].split(",") if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else list(TASKS)
    many = int(sys.argv[sys.argv.index("--at-once") + 1]) if "--at-once" in sys.argv else 3
    WORK.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(many) as pool:
        jobs = [pool.submit(one, run, t, a.partition("@")[0], (git(BRAIN, "rev-parse", a.partition("@")[2]) if a != "none" else ""), i) for i in range(1, n + 1) for t in which for a in arms.split(",")]
        for j in jobs:
            try: j.result()
            except Exception as e: print("BROKEN", type(e).__name__, str(e)[:300], flush=True)
