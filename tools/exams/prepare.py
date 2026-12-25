"""Photographs every build of a run the same way and hides its arm behind a letter: prepare.py <run>
-> shots/<run>/<task>/<letter>/*.png, code/<run>/<task>/<letter> (a copy of what is in main, without git), keys outside."""
import json, random, shutil, subprocess, sys
from pathlib import Path
H = Path(__file__).parent; run = sys.argv[1]; WORK = Path("TRIALS/looks"); random.seed(run + "-looks")
OPEN = {"pens": "Souverän,Custom 823", "lights": "Hatteras,La Jument", "kitchen": ""}
rows = [json.loads(l) for l in open(H / f"{run}.jsonl")]; key = {}
for task in OPEN:
    rs = [r for r in rows if r["task"] == task]; random.shuffle(rs)
    for i, r in enumerate(rs):
        lab = chr(65 + i); key[f"{task}-{lab}"] = r["id"]
        shots, code = H / "shots" / run / task / lab, H / "code" / run / task / lab
        for d in (shots, code): shutil.rmtree(d, ignore_errors=True)
        src = WORK / r["id"] / "main"
        shutil.copytree(src, code, ignore=shutil.ignore_patterns(".git", ".brain", "node_modules", "CLAUDE.md", "STATUS.md", "NEEDS_YOU.md", ".claude"))
        p = subprocess.run(["node", str(H / "photo.js"), str(src), str(shots), OPEN[task]], capture_output=True, text=True, timeout=240)
        print(task, lab, (p.stdout.strip() or p.stderr.strip())[-420:], flush=True)
K = Path("TRIALS/keys"); K.mkdir(exist_ok=True); (K / f"looks-{run}.json").write_text(json.dumps(key, indent=1))
