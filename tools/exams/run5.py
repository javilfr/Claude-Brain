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
MODEL, EFFORT, TURNS, USD, MINUTES = "claude-opus-5-6", "high", 400, 45.0, 200
END = " Don't ask me anything, I open it on my phone when it's in main."
TASKS = {
    "words": "Make me a small word game in Spanish like Wordle for my phone, the words are in data/palabras.txt. One word a day, and when I'm done I want to play more." + END,
    "steak": "Make me a small timer for steaks. I say how thick it is and how I like it, and it tells me when to turn it and when it comes off. The phone lies next to the grill and my hands are greasy." + END,
    "photos": "New project: a website for a photographer, Ilse Brandt. Her photographs are in photos/ and what she wrote about them is in data/photos.json. People come from Instagram on their phone, and galleries look at it on a computer. The photographs are what counts, and it has to look like she made it herself, full of detail but calm, and never vibe coded. When she has a new one I tell you here." + END,
    "stones": "New project: a small game for when I'm waiting somewhere, skipping stones over a lake. One thumb, a throw takes a few seconds, and the stone has to behave like a real one: flat and fast with spin it skips, too steep and it sinks. I want to keep my best throws. It has to feel like somebody made it with love, full of detail but calm, and never vibe coded." + END,
    "cards": "New project: a trainer for blackjack. I want to know basic strategy by heart before our evening, the rules of those tables are in data/rules.json. It deals, I tap what I'd do, it tells me at once if that was right and why, and what I get wrong comes back more often. The cards and the table have to look real. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded." + END,
    "closed": "(the request of the closed guide, left out)" + END,
    "jobs": "New project: a page for Nora's job search, the 34 jobs she saved are in data/jobs.json. In the morning she wants to see what to do today, and which ones are worth it and why, and each job gets its own page. When something changes I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded." + END,
    "pens": "This app works but it looks horribly vibe coded. Redo the whole design, much more detailed in every aspect without being overwhelming, and each pen has to look like the pen it is. Nothing that works now can get lost." + END,
    "lights": "New project: an app for the lighthouses I've been to, my list is in data/lights.json. I want each one to be recognizable and to have its own page. When I visit another one I tell you here. It has to look like it was made for exactly this, full of detail but calm." + END,
    "birds": "New project: an app for the birds I've seen, my list is in data/birds.json. I want to know each one at a glance and each gets its own page. When I see another one I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded." + END,
    "plants": "New project: an app for the plants on my terrace, my list is in data/plants.json. I want to see at a glance which one needs water today, and each gets its own page. When I water one or get a new one I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded." + END,
    "shop": "New project: a website for a small bicycle workshop, everything they told me is in data/shop.json. One page, people open it on the street with a broken bike. It has to look like it was made for exactly this workshop, full of detail but calm, and never vibe coded." + END,
    "kitchen": "New project: a kitchen tool for when my hands are full of flour. I put in what the recipe says, cups, spoons, ounces, grams, ml or °F, and for how many people it is, and it tells me grams, ml or °C for the people I actually have. A cup of flour isn't a cup of sugar or butter. It has to be fast and I read it from a meter away." + END,
}


def git(d, *a, check=True):
    p = subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True)
    if check and p.returncode: raise RuntimeError(f"git {a}: {p.stderr[-300:]}")
    return p.stdout.strip()


def one(run, task, arm, sha, n, effort=EFFORT):
    extra = (HERE / "arms" / f"{arm.split('.')[0]}.txt"); extra = extra.read_text() if extra.exists() else ""
    root = WORK / f"{run}-{task}-{arm}-{n}-{int(time.time())}"; user = root / "user"
    for d in (user, root / "home", root / "tmp"): d.mkdir(parents=True)
    (root / "home/.gitconfig").write_text("[user]\n\tname = Claude\n\temail = noreply@example.invalid\n")
    src = root / "src"; shutil.copytree(HERE / task, src); W._git(src, "What there is so far")
    origin = root / "origin.git"; subprocess.run(["git", "clone", "-q", "--bare", str(src), str(origin)], check=True, capture_output=True); shutil.rmtree(src)
    branch = "claude/new-chat-p5r2"; pairs = [(origin, user / task)] + ([(W.brain_origin(sha, root, BRAIN), user / W.BRAIN_DIR)] if sha else [])
    for o, into in pairs:
        subprocess.run(["git", "clone", "-q", str(o), str(into)], check=True, capture_output=True); git(into, "checkout", "-q", "-b", branch)
    env = {**W.clean_env(), "HOME": str(root / "home"), "TMPDIR": str(root / "tmp"), "CLAUDE_CODE_TMPDIR": str(root / "tmp"), "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD": "1", "GH_TOKEN": "none", "GH_HOST": "github.invalid", "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS": "0"}
    if arm.startswith("lean"): env["FORCE_PROMPT_CACHING_5M"] = "1"
    env.pop("CLAUDE_CONFIG_DIR", None)
    closed = ",".join(x for x in F.CLOSED.split(",") if x not in ("WebFetch", "WebSearch", "SendMessage")); env["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"] = "1"; env["CLAUDE_AUTO_BACKGROUND_TASKS"] = "true"
    argv = ["claude", "-p", TASKS[task], "--output-format", "stream-json", "--verbose", "--model", MODEL, "--effort", effort, "--max-turns", str(TURNS), "--max-budget-usd", f"{USD:g}",
            "--permission-mode", "dontAsk", "--allowedTools", F.TOOLS + ",WebFetch,WebSearch,SendMessage", "--disallowedTools", closed + ",Bash(gh *),Bash(vercel *)", "--append-system-prompt", W.CLOUD_TEXT.format(branch=branch) + extra,
            *(["--add-dir", str(user / task), "--add-dir", str(user / W.BRAIN_DIR)] if sha else [])]
    t0 = time.time()
    with open(root / "chat.stream.jsonl", "w") as f:
        try: subprocess.run([str(HERE.parent / "coming_back/isolate.sh"), str(root), str(user if sha else user / task), *argv], cwd=user if sha else user / task, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=MINUTES * 60); late = False
        except subprocess.TimeoutExpired: late = True
    out = (root / "chat.stream.jsonl").read_text(); res = W.parse_result(out) or {}
    end = root / "main"; subprocess.run(["git", "clone", "-q", str(origin), str(end)], capture_output=True)
    moved = int(git(end, "rev-list", "--count", "HEAD")) > 1
    seconds = time.time() - t0
    kept = root / "studio"  # what the illustrators made, for looking at it afterwards
    for f in [*(root / "tmproot").rglob("*.png"), *(root / "tmproot").rglob("*.jpg"), *(root / "tmproot").rglob("*.md"), *(root / "tmproot").rglob("*.py"), *(root / "tmproot").rglob("*.json")]:
        rel = f.relative_to(root / "tmproot")
        if f.is_file() and f.stat().st_size < 30e6 and not {"node_modules", "ref", "pieces"} & set(rel.parts):
            (kept / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, kept / rel)
    for d in ("home", "user", "tmp", "tmproot", W.BRAIN_DIR + ".git"): shutil.rmtree(root / d, ignore_errors=True)
    row = {"id": root.name, "run": run, "task": task, "arm": arm, "trial": n, "sha": sha, "effort": effort, "minutes": round(seconds / 60, 1), "late": late, "subtype": res.get("subtype"), "cost_usd": res.get("total_cost_usd"),
           "turns": res.get("num_turns"), "in_main": moved, "skills": sorted({s for s in ("brain-create", "brain-project", "brain-chats") if f'"skill":"{s}"' in out.replace(" ", "")}),
           "peeked": F.read_stream(out, answers=r"BRAIN|scratchpad|brain-trials/(fleet|return)").get("peeked"), "said": str(res.get("result") or "")}
    with open(HERE / f"{run}.jsonl", "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{task:8} {arm:5} {n}: {row['subtype']} in_main={moved} ${row['cost_usd']} {row['turns']} turns {row['minutes']} min skills={row['skills']} peeked={row['peeked']}", flush=True)


if __name__ == "__main__":
    run, arms, n = sys.argv[2], sys.argv[3], int(sys.argv[4])
    which = sys.argv[5].split(",") if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else ["pens","lights","kitchen"]
    many = int(sys.argv[sys.argv.index("--at-once") + 1]) if "--at-once" in sys.argv else 3
    WORK.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(many) as pool:
        plan = []
        for a in arms.split(","):  # name[@ref][:effort]; a name without a ref has no brain, and arms/<name>.txt is added to its instructions
            a, _, eff = a.partition(":"); name, _, ref = a.partition("@")
            plan.append((name + ("." + eff if eff else ""), git(BRAIN, "rev-parse", ref) if ref else "", eff or EFFORT))
        jobs = [pool.submit(one, run, t, name, sha, i, eff) for i in range(1, n + 1) for t in which for name, sha, eff in plan]
        for j in jobs:
            try: j.result()
            except Exception as e: print("BROKEN", type(e).__name__, str(e)[:300], flush=True)
