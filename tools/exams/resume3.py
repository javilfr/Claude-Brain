#!/usr/bin/env python3
"""resume3.py <run> <task>[:<message kind>] ... [--at-once N]: picks chats up again that a restart of the machine cut off, each in its own box."""
import glob, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "WORK/looks")
import run3 as R                            # noqa: E402
W, F = R.W, R.F
SAY = {
    "helper": "The machine restarted while your helper was at work: it was stopped before it was done. What it had changed so far lies in the folder, not committed; the pictures and scripts in /tmp are still there. Carry on.",
    "self": "The machine restarted in the middle of your work. What you had written so far lies in the folder, and /tmp is still there. Carry on.",
}


def spent(root):
    """(dollars at list prices from the chat's own full records, seconds between the first and the last event of each part)"""
    seen = {}; secs = 0.0
    for f in glob.glob(f"{root}/home/.claude/projects/**/*.jsonl", recursive=True):
        for l in open(f):
            if '"usage"' not in l: continue
            try: m = json.loads(l).get("message") or {}
            except Exception: continue
            u = m.get("usage")
            if u and m.get("id") and u.get("output_tokens", 0) >= (seen.get(m["id"]) or {}).get("output_tokens", 0): seen[m["id"]] = u
    usd = 0.0
    for u in seen.values():
        c = u.get("cache_creation") or {}; hour = c.get("ephemeral_1h_input_tokens", 0); short = u.get("cache_creation_input_tokens", 0) - hour
        usd += (u.get("input_tokens", 0) * 4 + hour * 8 + short * 5 + u.get("cache_read_input_tokens", 0) * .2 + u.get("output_tokens", 0) * 20) / 1e6
    for f in glob.glob(f"{root}/chat*.stream.jsonl"):
        ts = []
        for l in open(f):
            try: e = json.loads(l)
            except Exception: continue
            if e.get("timestamp"): ts.append(datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp())
        if ts: secs += max(ts) - min(ts)
    return usd, secs


def again(run, task, kind):
    root = Path(sorted(glob.glob(f"TRIALS/looks/{run}-{task}-newest-1-*"))[-1]); user = root / "user"; origin = root / "origin.git"
    sid = sorted((root / "home/.claude/projects").glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime)[-1].stem
    env = {**W.clean_env(), "HOME": str(root / "home"), "TMPDIR": str(root / "tmp"), "CLAUDE_CODE_TMPDIR": str(root / "tmp"), "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD": "1", "GH_TOKEN": "none", "GH_HOST": "github.invalid", "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS": "0"}
    env.pop("CLAUDE_CONFIG_DIR", None)
    closed = ",".join(x for x in F.CLOSED.split(",") if x not in ("WebFetch", "WebSearch"))
    argv = ["claude", "-p", SAY[kind], "--resume", sid, "--output-format", "stream-json", "--verbose", "--model", R.MODEL, "--effort", R.EFFORT, "--max-turns", str(R.TURNS), "--max-budget-usd", f"{R.USD:g}",
            "--permission-mode", "dontAsk", "--allowedTools", F.TOOLS + ",WebFetch,WebSearch", "--disallowedTools", closed + ",Bash(gh *),Bash(vercel *)", "--append-system-prompt", W.CLOUD_TEXT.format(branch="claude/new-chat-p5r2"),
            "--add-dir", str(user / task), "--add-dir", str(user / W.BRAIN_DIR)]
    k = 2
    while (root / f"chat{k}.stream.jsonl").exists(): k += 1
    out = root / f"chat{k}.stream.jsonl"; late = False
    with open(out, "w") as f:
        try: subprocess.run([str(R.HERE.parent / "coming_back/isolate.sh"), str(root), str(user), *argv], cwd=user, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=R.MINUTES * 60)
        except subprocess.TimeoutExpired: late = True
    res = W.parse_result(out.read_text()) or {}
    end = root / "main"
    if not end.exists(): subprocess.run(["git", "clone", "-q", str(origin), str(end)], capture_output=True)
    moved = int(R.git(end, "rev-list", "--count", "HEAD")) > 1; usd, secs = spent(root)
    row = {"id": root.name, "run": run, "task": task, "arm": "newest", "trial": 1, "effort": R.EFFORT, "minutes": round(secs / 60, 1), "late": late, "subtype": res.get("subtype"), "cost_usd": round(usd, 2), "in_main": moved, "resumed": k - 1, "said": str(res.get("result") or "")}
    with open(R.HERE / f"{run}.jsonl", "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{run} {task:8} {row['subtype']} in_main={moved} ${row['cost_usd']} {row['minutes']} min, picked up {k - 1} time(s)", flush=True)


if __name__ == "__main__":
    many = int(sys.argv[sys.argv.index("--at-once") + 1]) if "--at-once" in sys.argv else 3
    todo = [a.partition(":") for a in sys.argv[2:] if not a.startswith("--") and not a.isdigit()]
    with ThreadPoolExecutor(many) as pool:
        for j in [pool.submit(again, sys.argv[1], t, k or "helper") for t, _, k in todo]:
            try: j.result()
            except Exception as e: print("BROKEN", type(e).__name__, str(e)[:300], flush=True)
