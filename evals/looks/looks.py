#!/usr/bin/env python3
"""The blind exam on looks: the same short requests, built by several makers, photographed one way, read without names.

  build <run> <maker@ref,…> [task,…] [--trials N] [--at-once N] [--model id] [--effort e] [--go]
        a maker without @ref works without the brain; without --go it only says what it would start and what that costs
  photo <run> [task or build,…] [--with '<json>'] [--anyway]
  photo <run> <task> <name>=<folder of an app> …   an app that is there already, built elsewhere
  pairs <run> <task>:<name>=<picture or folder> … [--each 6]
        openings side by side for readers who only choose; prints the call for the Workflow tool
  chosen <run> <output of the Workflow tool>   who was taken how often, and why
  letters <run> <task> [<name>=<folder> …]     without folders: every build of this run
  read <run> [task,…]                          prints the call for the readers who give marks
  marks <run> [-f] | marks --all               -f: what each reader found wrong
  keep <run>                                   adds the result to marks.jsonl

README.md says when and how. It works in LOOKS_WORK (/root/brain-trials/looks); only `keep` writes here."""
import argparse
import datetime as dt
import json
import math
import os
import random
import re
import shutil
import statistics as st
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRAIN = HERE.parents[1]
if str(BRAIN) not in sys.path:
    sys.path.insert(0, str(BRAIN))
from evals import run_whole as W  # noqa: E402
from evals.fleet import run as F  # noqa: E402

WORK = Path(os.environ.get("LOOKS_WORK", "/root/brain-trials/looks")).expanduser().resolve()
KEPT, BOX = HERE / "marks.jsonl", HERE / "box.sh"
ASKED = json.loads((HERE / "requests.json").read_text(encoding="utf-8"))
TASKS = ASKED["tasks"]
MODEL, EFFORT = "claude-opus-5-6", "high"
TURNS, USD, MINUTES = 400, 45.0, 200  # no build may pass these; one that does is cut
READER_USD = 0.4  # one reader of one request, in the exams of December 2026
# For two, three or four builds side by side: the letters of the builds and the order they are looked at, a line for each reader.
# Every build stands equally often under each letter and is equally often the first, and the first has not always the same letter.
READERS = {2: [("AB", (0, 1)), ("BA", (0, 1)), ("AB", (1, 0)), ("BA", (1, 0))],
           3: [("ABC", (0, 1, 2)), ("BCA", (1, 2, 0)), ("CAB", (2, 0, 1))],
           4: [("ABCD", (0, 1, 2, 3)), ("CDAB", (1, 0, 3, 2)), ("DCBA", (2, 3, 0, 1)), ("BADC", (3, 2, 1, 0))]}
CHOICES = ["whole", "detail", "creativity", "execution"]
MARKS = ["overall", "looks_generated", "detail", "calm", "true_to_the_thing", "own_character", "made_for_each_device"]
SHEETS = {1: ["phone-1", "phone-2", "phone-3", "phone-4"], 2: ["more-1", "more-2", "more-3", "more-4", "then-1", "then-2"],
          3: ["page1-1", "page1-2", "page1-3", "page2-1", "page2-2"], 4: ["dark-1", "dark-2"], 5: ["desk-1", "desk-2"]}
MONTHS = [dt.date(2000, m, 1).strftime("%B") for m in range(1, 13)]


def rows_in(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()] if path.is_file() else []


def add_row(path: Path, row: dict) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def git(folder: Path, *argv: str) -> str:
    p = subprocess.run(["git", "-C", str(folder), *argv], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(argv)}: {p.stderr.strip()[-300:]}")
    return p.stdout.strip()


def folder_of(run: str) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", run):
        raise SystemExit(f"a run has a short name in small letters, such as model-6, not {run!r}")
    if run in ("keys", "readers", "fetched"):
        raise SystemExit(f"{run} is a folder of the exam itself; give the run another name")
    return WORK / run


def tasks_in(text: str | None) -> list[str]:
    names = text.split(",") if text else list(TASKS)
    for t in names:
        if t not in TASKS:
            raise SystemExit(f"no request called {t!r}; there are {', '.join(TASKS)}")
    return names


# ---------------------------------------------------------------- what a project starts with
def days_moved(task: str, today: dt.date | None = None) -> int:
    """Some inputs age: jobs have deadlines, plants were watered some days ago. Their dates move with the calendar, by whole weeks
    (a trip by 52 of them, the day after it), so that a later build meets the same morning."""
    m = TASKS[task].get("moves")
    return max(0, ((today or dt.date.today()) - dt.date.fromisoformat(m["from"])).days // m["every"] * m["every"]) if m else 0


def moved(text: str, days: int, year: int = 2026) -> str:
    """Every 2026-12-18 and every "9 December" in a text, so many days later."""
    if not days:
        return text
    by = dt.timedelta(days=days)
    text = re.sub(r"\b\d{4}-\d\d-\d\d", lambda m: (dt.date.fromisoformat(m[0]) + by).isoformat(), text)

    def spoken(m):
        d = dt.date(year, MONTHS.index(m[2]) + 1, int(m[1])) + by
        return f"{d.day} {MONTHS[d.month - 1]}"
    return re.sub(rf"\b(\d{{1,2}}) ({'|'.join(MONTHS)})\b", spoken, text)


def fetched(url: str) -> Path:
    into = WORK / "fetched" / re.sub(r"\W+", "-", url.split("://")[1])
    if not into.is_file():
        into.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r:
            data = r.read()
        if data[:2] != b"\xff\xd8":
            raise RuntimeError(f"{url} gave no photograph")
        part = into.with_suffix(f".{os.getpid()}-{time.time_ns()}")
        part.write_bytes(data)
        part.replace(into)
    return into


def start_of(task: str, into: Path, days: int) -> None:
    shutil.copytree(HERE / "inputs" / task, into)
    for f in into.rglob("*.json") if days else []:
        f.write_text(moved(f.read_text(encoding="utf-8"), days), encoding="utf-8")
    for rel, url in TASKS[task].get("fetch", {}).items():
        (into / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fetched(url), into / rel)


# ---------------------------------------------------------------- build
def makers_of(text: str) -> list[dict]:
    out = []
    for word in text.split(","):
        name, _, ref = word.partition("@")
        if not re.fullmatch(r"[a-z][a-z0-9]*", name) or name in [m["maker"] for m in out]:
            raise SystemExit(f"each maker needs a name of its own in small letters, not {name!r}")
        sha = W.commit_of(ref, BRAIN) if ref else ""
        version = json.loads(git(BRAIN, "show", f"{sha}:VERSION.json"))["brain"] if sha else None
        out.append({"maker": name, "sha": sha, "brain": version})
    return out


def estimate(task: str, brain: str | None, rows: list[dict]) -> tuple[float, float]:
    """Dollars and minutes of one build, from the kept rows: those of this very brain, else of its line (0.13), else of the newest; of this task where there are some."""
    line = lambda r: tuple(map(int, r["brain"].split(".")[:2]))  # noqa: E731
    rows = [r for r in rows if bool(r["brain"]) == bool(brain) and r.get("price_usd")]
    if brain and rows:
        rows = [r for r in rows if r["brain"] == brain] or [r for r in rows if line(r) == line({"brain": brain})] or [r for r in rows if line(r) == max(map(line, rows))]
    rows = [r for r in rows if r["task"] == task] or rows
    return (st.mean(r["price_usd"] for r in rows), st.mean(r["minutes"] for r in rows)) if rows else (USD / 2, MINUTES / 2)


def hidden() -> str:
    """What no build may see: every copy of the brain on this machine, the other builds, the records of other chats."""
    trees = subprocess.run(["git", "-C", str(BRAIN), "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
    all_ = {ln.split(" ", 1)[1] for ln in trees.splitlines() if ln.startswith("worktree ")} | {str(BRAIN), str(WORK), "/root/brain-trials"}
    all_ |= {str(Path.home() / ".claude" / d) for d in ("projects", "file-history", "sessions", "tasks", "shell-snapshots", "session-env")}
    return ":".join(sorted(all_, key=len))


def keep_studio(made: Path, into: Path) -> None:
    """What the illustrators made, finished pictures, notes and programs, for a look at it afterwards: the rest of the build's /tmp is thrown away."""
    for f in made.rglob("*"):
        rel = f.relative_to(made)
        if f.suffix in (".png", ".jpg", ".md", ".py", ".json") and f.is_file() and f.stat().st_size < 30e6 and not {"node_modules", "ref", "pieces"} & set(rel.parts):
            (into / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, into / rel)


def build_one(run: str, task: str, m: dict, n: int, model: str, effort: str) -> dict:
    name = f"{task}-{m['maker']}-{n}"
    root, days = folder_of(run) / "builds" / name, days_moved(task)
    user, branch = root / "user", "claude/new-chat-p5r2"
    for d in (user, root / "home", root / "tmp"):
        d.mkdir(parents=True)
    (root / "home/.gitconfig").write_text("[user]\n\tname = Claude\n\temail = noreply@example.invalid\n")
    start_of(task, root / "src", days)
    W._git(root / "src", "What there is so far")
    origin = root / "origin.git"
    git(root, "clone", "-q", "--bare", str(root / "src"), str(origin))
    shutil.rmtree(root / "src")
    pairs = [(origin, user / task)] + ([(W.brain_origin(m["sha"], root, BRAIN), user / W.BRAIN_DIR)] if m["sha"] else [])
    for src, into in pairs:
        git(root, "clone", "-q", str(src), str(into))
        git(into, "checkout", "-q", "-b", branch)
    env = {**W.clean_env(), "HOME": str(root / "home"), "TMPDIR": str(root / "tmp"), "CLAUDE_CODE_TMPDIR": str(root / "tmp"), "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD": "1",
           "GH_TOKEN": "none", "GH_HOST": "github.invalid"}
    env.pop("CLAUDE_CONFIG_DIR", None)
    more = ("WebFetch", "WebSearch", "SendMessage")  # the last one wakes the illustrator whose picture was chosen
    closed = [x for x in F.CLOSED.split(",") if x not in more] + ["Bash(gh *)", "Bash(vercel *)"]
    cwd = user if m["sha"] else user / task
    argv = ["claude", "-p", TASKS[task]["request"] + ASKED["ending"], "--output-format", "stream-json", "--verbose", "--model", model, "--effort", effort, "--max-turns", str(TURNS),
            "--max-budget-usd", f"{USD:g}", "--permission-mode", "dontAsk", "--allowedTools", ",".join([F.TOOLS, *more]), "--disallowedTools", ",".join(closed),
            "--append-system-prompt", W.CLOUD_TEXT.format(branch=branch), *(["--add-dir", str(user / task), "--add-dir", str(user / W.BRAIN_DIR)] if m["sha"] else [])]
    t0, late = time.time(), False
    with open(root / "chat.stream.jsonl", "w") as f, open(root / "chat.errors.txt", "w") as e:
        try:
            subprocess.run([str(BOX), str(root), str(cwd), hidden(), *argv], cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=e, timeout=MINUTES * 60)
        except subprocess.TimeoutExpired:
            late = True
    minutes, out = (time.time() - t0) / 60, (root / "chat.stream.jsonl").read_text(encoding="utf-8", errors="replace")
    res, app = W.parse_result(out) or {}, root / "main"
    if not res and not late:  # the service failed: that says nothing about the maker
        raise RuntimeError((out + (root / "chat.errors.txt").read_text(errors="replace")).strip()[-250:] or "it ended without a word")
    git(root, "clone", "-q", str(origin), str(app))
    in_main = int(git(app, "rev-list", "--count", "HEAD")) > 1
    if not in_main:  # it stayed on a branch: that one is photographed, and the row says so
        others = [b for b in git(app, "for-each-ref", "--sort=-committerdate", "--format=%(refname:short)", "refs/remotes/origin").split() if b not in ("origin", "origin/HEAD", "origin/main")]
        if others:
            git(app, "checkout", "-q", others[0])
    keep_studio(root / "tmproot", root / "studio")
    for d in ("home", "user", "tmp", "tmproot", f"{W.BRAIN_DIR}.git"):
        shutil.rmtree(root / d, ignore_errors=True)
    row = {"build": name, "task": task, "maker": m["maker"], "trial": n, "sha": m["sha"], "brain": m["brain"], "model": model, "effort": effort, "minutes": round(minutes, 1),
           "price_usd": res.get("total_cost_usd"), "turns": res.get("num_turns"), "cut": late or res.get("subtype") != "success", "in_main": in_main, "moved_days": days,
           "peeked": F.read_stream(out, answers=re.escape(str(BRAIN)) + r"(?![\w-])|evals/looks|test_looks_exam").get("peeked")}
    add_row(folder_of(run) / "builds.jsonl", row)
    return row


def cmd_build(a) -> int:
    makers, tasks = makers_of(a.makers), tasks_in(a.tasks)
    shut = [t for t in tasks if TASKS[t].get("closed")]
    if shut and a.tasks:
        raise SystemExit("not built: " + "; ".join(f"{t}, {TASKS[t]['closed']}" for t in shut))
    tasks = [t for t in tasks if t not in shut]
    W.full_model(a.model)
    done = {r["build"] for r in rows_in(folder_of(a.run) / "builds.jsonl")}
    plan = [(t, m, n) for n in range(1, a.trials + 1) for t in tasks for m in makers if f"{t}-{m['maker']}-{n}" not in done]
    rows, usd, minutes, beside = rows_in(KEPT), 0.0, [], len(makers) * a.trials
    for t, m, n in plan:
        p, q = estimate(t, m["brain"], rows)
        usd, minutes = usd + p, [*minutes, q]
        print(f"  {t:8} {m['maker']} {n}  {'brain ' + m['brain'] + ' at ' + m['sha'][:7] if m['sha'] else 'without the brain'}: about ${p:.2f}, {q:.0f} minutes")
    if not plan:
        print("nothing to build: all of it is there")
        return 0
    wall = max(sum(minutes) / a.at_once, max(minutes))
    print(f"{len(plan)} builds on {a.model}, effort {a.effort}, {min(a.at_once, len(plan))} at once: about ${usd:.0f} and {wall:.0f} minutes, then about "
          f"${READER_USD * len(READERS.get(beside, READERS[3])) * len(tasks):.0f} for the readers. No build passes ${USD:g} or {MINUTES} minutes. The prices are those of {MODEL}; a large piece can take twice as much.")
    changed = git(BRAIN, "status", "--porcelain").splitlines() if any(m["sha"] for m in makers) else []
    if changed:
        print(f"NOT in these builds, because it is not committed: {', '.join(ln.split()[-1] for ln in changed[:4])}{f' and {len(changed) - 4} more' if len(changed) > 4 else ''}")
    if not a.go:
        print("Nothing was started. The same call with --go starts it.")
        return 0
    if subprocess.run(["unshare", "-m", "true"], capture_output=True).returncode:
        raise SystemExit("box.sh needs Linux and root: without it a build could read the brain and the other builds")
    W.check_work_dir(WORK)
    for t, m, n in plan:  # what a build left that never came to its end
        shutil.rmtree(folder_of(a.run) / "builds" / f"{t}-{m['maker']}-{n}", ignore_errors=True)
    broken = 0
    with ThreadPoolExecutor(a.at_once) as pool:
        for job, (t, m, n) in [(pool.submit(build_one, a.run, t, m, n, a.model, a.effort), (t, m, n)) for t, m, n in plan]:
            try:
                r = job.result()
                print(f"{r['build']}: ${r['price_usd'] or 0:.2f}, {r['minutes']} minutes, {'CUT, ' if r['cut'] else ''}{'in main' if r['in_main'] else 'left on a branch'}{', LOOKED AT THE EXAM' if r['peeked'] else ''}", flush=True)
            except Exception as e:  # one broken build must not end the others
                broken += 1
                print(f"{t}-{m['maker']}-{n} BROKEN: {type(e).__name__}: {str(e)[:300]}", flush=True)
    return 1 if broken else 0


# ---------------------------------------------------------------- photographs
def cmd_photo(a) -> int:
    root, named = folder_of(a.run), a.which.split(",") if a.which else []
    if os.getloadavg()[0] > (os.cpu_count() or 1) and not a.anyway:
        raise SystemExit(f"The machine is full (load {os.getloadavg()[0]:.1f} on {os.cpu_count()} processors): pictures taken now miss views. Wait until the builds are done, or add --anyway.")
    rows = rows_in(root / "builds.jsonl")
    if a.apps:
        task, apps = tasks_in(a.which)[0], named_folders(a.apps)
        rows, named = [{"build": f"{task}-{k}-app", "task": task, "app": Path(v).resolve()} for k, v in apps.items()], []
    unknown = [x for x in named if x not in {r["build"] for r in rows} | {r["task"] for r in rows}]
    if unknown or not rows:
        raise SystemExit(f"nothing called {', '.join(unknown)} in {a.run}" if rows else f"{a.run} has no builds; an app from elsewhere: photo {a.run} <task> <name>=<its folder>")
    jobs = [(r["build"], r.get("app") or root / "builds" / r["build"] / "main", r) for r in rows if not named or r["build"] in named or r["task"] in named]
    if not named and not a.apps:
        jobs = [j for j in jobs if not (root / "pictures" / j[0] / "log.json").is_file()]
    for t in dict.fromkeys(j[2]["task"] for j in jobs):
        if TASKS[t].get("before") and not (root / "pictures" / f"{t}-before" / "log.json").is_file():
            jobs.append((f"{t}-before", HERE / "inputs" / t, {"task": t, "moved_days": 0}))
    bad = 0
    for name, app, r in jobs:
        x = dict(TASKS[r["task"]]["photo"])
        for k, v in json.loads(a.more or "{}").items():
            x[k] = {**x[k], **v} if isinstance(v, dict) and k in x else v
        x.update({k: moved(x[k], r.get("moved_days") or 0) for k in ("at", "night", "then") if k in x})
        first_look = name == f"{r['task']}-before"  # how the app looked before anybody touched it
        if first_look:
            x.pop("open", None)
        try:
            p = subprocess.run(["node", str(HERE / "photo.js"), str(app), str(root / "pictures" / name), json.dumps(x, ensure_ascii=False)], capture_output=True, text=True, timeout=600)
            why = p.stderr.strip()[-300:] if p.returncode else ""
        except subprocess.TimeoutExpired:
            why = "ten minutes were not enough"
        if why:
            bad += 1
            print(f"{name}: {why}", flush=True)
            continue
        log = json.loads(p.stdout)
        short = [k for k in (["page1-1", "page2-1"] if x.get("open") or x.get("play") or x.get("throw") else []) + ["dark-1", "desk-1"] if k not in log["shots"]]
        alone = "" if first_look or "more-1" in log["shots"] else "; no other view found (right, if the app has none)"
        print(f"{name}: {len(log['shots'])} pictures{'; MISSING ' + ', '.join(short) if short else ''}{alone}{'; ' + '; '.join(log['errors'][:3]) if log['errors'] else ''}", flush=True)
    print(f"Look at them yourself before the reading: {root / 'pictures'}. A view that is in the app and not there is photographed by hand, last of all: photographing a build again empties its folder.")
    return 1 if bad else 0


# ---------------------------------------------------------------- two at a time
def openings(run: str, words: list[str]) -> dict[str, Path]:
    """{"<task>:<name>": picture} in the order given; a folder means the first screen in it."""
    out = {}
    for w in words:
        m = re.fullmatch(r"([^:=]+):([a-z][a-z0-9-]*)=(.+)", w)
        if not m:
            raise SystemExit(f"<task>:<name>=<picture or folder>, the name in small letters, not {w!r}")
        task, name, where = tasks_in(m[1])[0], m[2], Path(m[3]).expanduser()
        if f"{task}:{name}" in out:
            raise SystemExit(f"{task}:{name} stands there twice; each picture of a request needs a name of its own")
        d = where if where.exists() else folder_of(run) / "pictures" / m[3]
        f = next((x for x in ([d / "phone-1.png", d / "phone.png"] if d.is_dir() else [d]) if x.is_file()), None)
        if not f:
            raise SystemExit(f"{task}:{name}: no picture at {where}" + (" (phone-1.png or phone.png)" if d.is_dir() else ""))
        out[f"{task}:{name}"] = f.resolve()
    if len(out) < 2:
        raise SystemExit("two pictures at least: there is nothing to choose from")
    return out


def meetings(names: list[str], each: int, rnd: random.Random) -> list[tuple[str, str]]:
    """Every picture is met `each` times (one of them once more where that cannot come out even), nobody meets the same one again before he has met all."""
    if len(names) == 2:
        return [(names[i % 2], names[1 - i % 2]) for i in range(each)]
    best, least, often = None, math.ceil(len(names) * each / 2), math.ceil(each / (len(names) - 1))
    for _ in range(400):
        met, pairs, mine = dict.fromkeys(names, 0), [], {}
        while min(met.values()) < each:
            a = min(names, key=lambda n: (met[n], rnd.random()))
            b = min((n for n in names if n != a), key=lambda n: (mine.get(frozenset((a, n)), 0), met[n], rnd.random()))
            mine[frozenset((a, b))] = mine.get(frozenset((a, b)), 0) + 1
            met[a], met[b] = met[a] + 1, met[b] + 1
            pairs.append((a, b))
        cost = (max(met.values()), len(pairs), max(mine.values()))
        if best is None or cost < best[0]:
            best = cost, pairs
        if len(pairs) == least and max(mine.values()) <= often:
            break
    return [(a, b) if rnd.random() < 0.5 else (b, a) for a, b in best[1]]


def side_by_side(a: Path, b: Path, out: Path, high: int = 1500) -> None:
    Image = pillow()
    x, y = (i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in (Image.open(f).convert("RGB") for f in (a, b)))
    page = Image.new("RGB", (x.width + y.width + 60, high + 40), (22, 24, 28))
    page.paste(x, (20, 20))
    page.paste(y, (x.width + 40, 20))
    page.save(out, quality=92)


def pair_keys(run: str) -> dict:
    """Away from the sheets, as the other keys: {"pairs-1": {"names": [...], "sheets": {"000.jpg": {"A": "<task>:<name>", "B": …}}}}"""
    f = WORK / "keys/pairs" / f"{run}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def cmd_pairs(a) -> int:
    folder_of(a.run)
    if a.each < 1:
        raise SystemExit("--each: how often every picture is met, once at least")
    src, every = openings(a.run, a.pictures), pair_keys(a.run)
    asked = {n: n.split(":")[0] for n in src}
    name, two = f"pairs-{len(every) + 1}", len(src) == 2 and len(set(asked.values())) == 1
    folder, sheets, jobs = WORK / "readers" / a.run / name, {}, []
    folder.mkdir(parents=True, exist_ok=True)
    for i, (x, y) in enumerate(meetings(list(src), a.each, random.Random(a.run + name))):
        f = f"{i:03d}.jpg"
        side_by_side(src[x], src[y], folder / f)
        sheets[f] = {"A": x, "B": y}
        jobs.append([f, asked[x], asked[y]])
    keys = WORK / "keys/pairs" / f"{a.run}.json"
    keys.parent.mkdir(parents=True, exist_ok=True)
    keys.write_text(json.dumps({**every, name: {"names": list(src), "sheets": sheets}}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"scriptPath": str(HERE / "choose.js"), "args": {"folder": str(folder), "two": two, "asked": {t: TASKS[t]["request"] for t in dict.fromkeys(asked.values())}, "jobs": jobs}}, ensure_ascii=False))
    print(f"\nGive exactly this to the Workflow tool: {len(jobs)} readers, about 16,000 tokens each. Then: python3 {HERE / 'looks.py'} chosen {a.run} <the file with its output>", file=sys.stderr)
    return 0


def strengths(names: list[str], games: list[tuple[str, str, float]]) -> dict[str, float]:
    """Bradley and Terry: how strong each must be for these choices (1 the first, 0 the second, 0.5 equal); held a little towards 0, so that one who always wins stays finite."""
    s, most = dict.fromkeys(names, 0.0), max([sum(n in g[:2] for g in games) for n in names], default=1)
    for _ in range(4000):
        d = {n: -0.12 * s[n] for n in names}
        for a, b, won in games:
            p = 1 / (1 + math.exp(s[b] - s[a]))
            d[a], d[b] = d[a] + won - p, d[b] - won + p
        s = {n: s[n] + min(0.08, 1 / max(most, 1)) * d[n] for n in names}
    mean = st.mean(s.values())
    return {n: v - mean for n, v in s.items()}


def verdict(won: int, lost: int, readers: int) -> str:
    """For the first against the second: five or six of six decide, and never fewer than five."""
    enough = lambda n: n >= 5 and 6 * n >= 5 * readers  # noqa: E731
    return "better" if enough(won) else "worse" if enough(lost) else "open"


def answers_in(path: str) -> list[dict]:
    try:
        got = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
        got = got.get("result") if isinstance(got, dict) else got
        return [{"file": x["file"], "whole": x["r"].get("whole") or x["r"]["wants"], **{c: x["r"][c] for c in (*CHOICES[1:], "why")}} for x in got]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise SystemExit(f"{path} does not hold the choices of choose.js ({type(e).__name__}: {e})") from None


def cmd_chosen(a) -> int:
    folder_of(a.run)
    every, got = pair_keys(a.run), answers_in(a.output)
    sets = {x["file"].split("/")[0] for x in got}
    if len(sets) != 1 or not sets <= set(every) or any(x["file"].split("/")[-1] not in every[next(iter(sets))]["sheets"] for x in got):
        raise SystemExit(f"{a.output} is not the answer to one call of: looks.py pairs {a.run} …")
    met_set = sets.pop()
    key = every[met_set]
    names, tasks = key["names"], list(dict.fromkeys(n.split(":")[0] for n in key["names"]))
    for x in got:
        x["key"] = key["sheets"][x["file"].split("/")[-1]]
        x["taken"] = {c: x["key"].get(x[c]["which"]) for c in CHOICES}  # None: equal
    short = lambda n, t: n.split(":")[1] if n.split(":")[0] == t else n.replace(":", " ")  # noqa: E731
    of = {n: [x for x in got if n in x["key"].values()] for n in names}
    wide = max(len(n) for n in names) + 2
    for t in tasks:
        mine = [n for n in names if n.split(":")[0] == t]
        print(f"{t:{wide}}" + "".join(f"{c:12}" for c in CHOICES))
        for n in mine:
            cells = [f"{sum(x['taken'][c] == n for x in of[n])} of {len(of[n])}" for c in CHOICES]
            print(f"{short(n, t):{wide}}" + "".join(f"{c:12}" for c in cells))
        for x in got:
            if set(x["key"].values()) & set(mine):  # the readers speak of A and B
                first, second = [f"{short(x['key'][k], t)} ({k})" for k in ("BA" if x["whole"]["which"] == "B" else "AB")]
                how = f"{first} over {second}, {('a little', 'a little', 'clearly', 'much')[x['whole']['by']]}" if x["taken"]["whole"] else f"{first} and {second} equal"
                print(f"  {how}: {' '.join(x['why'].split())}")
        print()
    if len(names) > 2:
        s = strengths(names, [(x["key"]["A"], x["key"]["B"], {"A": 1.0, "B": 0.0}.get(x["whole"]["which"], 0.5)) for x in got])
        print("strength, best first")
        for n in sorted(names, key=lambda n: -s[n]):
            print(f"{s[n]:+.2f}  {n.replace(':', ' ')}")
        print()
    rows = []
    for a_, b_ in sorted({tuple(sorted(x["key"].values(), key=names.index)) for x in got}, key=lambda p: [names.index(n) for n in p]):
        met = [x for x in got if set(x["key"].values()) == {a_, b_}]
        rows.append({"exam": a.run, "date": dt.date.today().isoformat(), "first": a_, "second": b_, "readers": len(met), **{c: [sum(x["taken"][c] == n for x in met) for n in (a_, b_)] for c in CHOICES}, "why": [x["why"] for x in met]})
    kept = folder_of(a.run) / "chosen" / f"{met_set}.json"
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    if len(key["sheets"]) > len({x["file"] for x in got}):
        print(f"{len(key['sheets']) - len({x['file'] for x in got})} of {len(key['sheets'])} readers are missing")
    if len(tasks) == 1:
        a_, b_ = names[:2]
        met = [x["taken"]["whole"] for x in got if set(x["key"].values()) == {a_, b_}]
        won, lost = met.count(a_), met.count(b_)
        print(f"{tasks[0]}: {short(a_, tasks[0])} against {short(b_, tasks[0])}: {verdict(won, lost, len(met))} (taken {won} times, the other {lost}, by {len(met)} readers"
              + ("; for a verdict let these two meet alone, with six readers)" if len(met) < 5 else ")"))
    return 0


# ---------------------------------------------------------------- letters
def named_folders(words: list[str]) -> dict[str, str]:
    for w in words:
        if not re.fullmatch(r"[a-z][a-z0-9-]*=.+", w):
            raise SystemExit(f"<name>=<folder>, the name in small letters, not {w!r}")
    return dict(w.split("=", 1) for w in words)


def letters_for(run: str, task: str, names: list[str]) -> list[dict]:
    """A key and an order for each reader, from READERS; which build is the first in that list is drawn by lot."""
    names = list(names)
    random.Random(run + task).shuffle(names)
    return [{"key": {x: names[letters.index(x)] for x in sorted(letters)}, "order": [letters[i] for i in order]} for letters, order in READERS[len(names)]]


def keys_of(run: str) -> dict:
    """Kept away from the folder the readers are sent to: {task: {"readers": [{key, order}], "builds": {name: build of this run or ""}}}"""
    f = WORK / "keys" / f"{run}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def readings(run: str) -> list[tuple[Path, dict]]:
    out = []
    for f in sorted(folder_of(run).glob("read-*.json")):
        found = json.loads(f.read_text(encoding="utf-8"))
        out += [(f, x) for x in (found.get("result", found) if isinstance(found, dict) else found)]
    return out


def pillow():
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Pillow puts the pictures side by side and is not here: pip install pillow") from None
    return Image


def sheet(folder: Path, shots: list[str], out: Path, high: int = 844) -> bool:
    Image = pillow()
    ims = [Image.open(folder / f"{s}.png").convert("RGB") for s in shots if (folder / f"{s}.png").is_file()]
    if not ims:
        return False
    ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]
    page, x = Image.new("RGB", (sum(i.width for i in ims) + 12 * (len(ims) - 1), high), (120, 120, 120)), 0
    for i in ims:
        page.paste(i, (x, 0))
        x += i.width + 12
    page.save(out, quality=88)
    return True


def names_of(run: str, task: str) -> dict[str, dict]:
    rows = [r for r in rows_in(folder_of(run) / "builds.jsonl") if r["task"] == task]
    many = max((r["trial"] for r in rows), default=1) > 1
    return {r["maker"] + (f"-{r['trial']}" if many else ""): r for r in rows}


def cmd_letters(a) -> int:
    task, root = tasks_in(a.task)[0], folder_of(a.run)
    if any(x["t"] == task for _, x in readings(a.run)):
        raise SystemExit(f"{task} was read already in {a.run}: new letters would give its marks to other builds. A new comparison gets a run name of its own.")
    src = named_folders(a.folders) or {k: r["build"] for k, r in names_of(a.run, task).items()}
    src = {k: (root / "pictures" / v if not Path(v).is_dir() else Path(v).resolve()) for k, v in src.items()}
    for k, d in src.items():
        if not (d / "phone-1.png").is_file():
            raise SystemExit(f"{k}: no phone-1.png in {d}; take the photographs first")
    if len(src) not in READERS:
        raise SystemExit(f"two to four builds stand side by side, not {len(src)}: name them as <name>=<folder>")
    here = {root / "pictures" / r["build"]: r["build"] for r in rows_in(root / "builds.jsonl")}
    plan, seen = letters_for(a.run, task, list(src)), WORK / "readers" / a.run  # not beside the pictures: their folders carry the names
    for old in seen.glob(f"r*/{task}-*.jpg"):
        old.unlink()
    for r in range(1, len(plan) + 1):
        (seen / f"r{r}").mkdir(parents=True, exist_ok=True)
    first = {}
    for n in src:
        for i, shots in SHEETS.items():
            for r, p in enumerate(plan, 1):
                out = seen / f"r{r}" / f"{task}-{next(k for k, v in p['key'].items() if v == n)}-{i}.jpg"
                if r > 1 and (n, i) in first:
                    shutil.copyfile(first[n, i], out)
                elif r == 1 and sheet(src[n], shots, out):
                    first[n, i] = out
    before = root / "pictures" / f"{task}-before"
    if TASKS[task].get("before") and before.is_dir():
        for r in range(1, len(plan) + 1):
            sheet(before, ["phone-1", "phone-2", "desk-1"], seen / f"r{r}" / f"{task}-before.jpg")
    keys, every = WORK / "keys" / f"{a.run}.json", keys_of(a.run)
    keys.parent.mkdir(parents=True, exist_ok=True)
    every[task] = {"readers": plan, "builds": {n: here.get(d, "") for n, d in src.items()}}
    keys.write_text(json.dumps(every, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{task}: {', '.join(src)} under letters, {len(first)} sheets for each of {len(plan)} readers in {seen}")
    return 0


# ---------------------------------------------------------------- the reading
def call_for(run: str, tasks: list[str]) -> dict:
    root, every, out = WORK / "readers" / run, keys_of(run), {}
    for t in tasks:
        if t not in every:
            raise SystemExit(f"{t} has no letters yet: looks.py letters {run} {t}")
        q, plan = TASKS[t], every[t]["readers"]
        # One list for all readers would tell a build by its gap, so each reader's own gaps are named.
        gaps = [f"r{r}/{x}-{i}" for r in range(1, len(plan) + 1) for x in sorted(plan[0]["key"]) for i in SHEETS if not (root / f"r{r}" / f"{t}-{x}-{i}.jpg").is_file()]
        out[t] = {"request": q["request"], "true": q["true"], "sheets": {**ASKED["sheets"], **q.get("sheets", {})}, "before": (root / "r1" / f"{t}-before.jpg").is_file(),
                  "orders": [p["order"] for p in plan], "missing": gaps}
    return {"scriptPath": str(HERE / "read.js"), "args": {"folder": str(root), "tasks": out}}


def cmd_read(a) -> int:
    root = folder_of(a.run)
    tasks = tasks_in(a.tasks) if a.tasks else list(keys_of(a.run))
    if not tasks:
        raise SystemExit(f"{a.run} has no letters yet: looks.py letters {a.run} <task>")
    call, n = call_for(a.run, tasks), 1 + max([int(x) for f in root.glob("read-*.json") for x in re.findall(r"^read-(\d+)$", f.stem)], default=0)
    readers = sum(len(t["orders"]) for t in call["args"]["tasks"].values())
    print(json.dumps(call, ensure_ascii=False))
    print(f"\nGive exactly this to the Workflow tool: {readers} readers, about ${READER_USD * readers:.2f}. Save what it returns as {root}/read-{n}.json.", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- marks
def letter(said: str) -> str:
    return re.findall(r"\b[A-D]\b", said)[-1]  # "A", "build A", "cards-A"


def result_rows(run: str) -> tuple[list[dict], dict]:
    """One row per build from all readings of the run, and what the readers wrote. The same letters read a second time are more readers."""
    keys, got, says, day = keys_of(run), {}, {}, {}
    for f, x in readings(run):
        key = keys[x["t"]]["readers"][x["reader"] - 1]["key"]
        place = {key[letter(y)]: i for i, y in enumerate(x["r"]["ranking"], 1)}
        day[x["t"]] = dt.date.fromtimestamp(f.stat().st_mtime).isoformat()
        for b in x["r"]["builds"]:
            who = key[letter(b["label"])]
            got.setdefault((x["t"], who), {})[f.name, x["reader"]] = ([b[m] for m in MARKS], place.get(who))
            says.setdefault((x["t"], who), []).append(b)
    built, out = {r["build"]: r for r in rows_in(folder_of(run) / "builds.jsonl")}, []
    for (t, who), by in got.items():
        r, marks = built.get(keys[t]["builds"].get(who), {}), [by[k][0] for k in sorted(by)]
        clean, trial = r and not r.get("cut"), r and who == f"{r['maker']}-{r['trial']}"
        none = None if r else "unknown"  # pictures of an app that this run did not build: "without the brain" would be a claim
        out.append({"exam": run, "date": day[t], "task": t, "maker": r["maker"] if trial else who, **({"trial": r["trial"]} if trial else {}),
                    "brain": r.get("brain", none), "commit": (r.get("sha") or "")[:7] or none, "model": r.get("model", none), "effort": r.get("effort", none),
                    **{m: round(st.mean(v[i] for v in marks), 3) for i, m in enumerate(MARKS)}, "readers": [v[0] for v in marks], "places": [by[k][1] for k in sorted(by)],
                    "price_usd": round(r["price_usd"], 2) if clean and r.get("price_usd") else None, "minutes": r["minutes"] if clean else None})
    return out, says


def table(rows: list[dict]) -> list[str]:
    name = lambda r: r["maker"] + (f"-{r['trial']}" if r.get("trial") else "")  # noqa: E731
    who = {}
    for r in rows:
        who.setdefault(name(r), []).append(r)
    makers = sorted(who, key=lambda w: -st.mean(r["overall"] for r in who[w]))
    out = [" " * 22 + "".join(f"{w:24}" for w in makers) + "order of each reader"]
    for t in dict.fromkeys(r["task"] for r in rows):
        mine = {name(r): r for r in rows if r["task"] == t}
        cells = [f"{mine[w]['overall']:.2f}  {'/'.join(f'{x:.1f}' for x in mine[w]['readers'])}" if w in mine else "-" for w in makers]
        orders = [">".join(sorted((w for w in mine if mine[w]["places"][i:i + 1] not in ([], [None])), key=lambda w: mine[w]["places"][i])) for i in range(max(len(r["places"]) for r in mine.values()))]
        out.append(f"{t:22}" + "".join(f"{c:24}" for c in cells) + "  ".join(orders))
    out += [f"{m:22}" + "".join(f"{st.mean(r[m] for r in who[w]):<24.2f}" for w in makers) for m in MARKS]
    for m, unit in (("price_usd", "$"), ("minutes", "")):
        got = [[r[m] for r in who[w] if r.get(m)] for w in makers]
        out.append(f"{m:22}" + "".join(f"{f'{unit}{st.mean(g):.2f} ({len(g)} of {len(who[w])})' if g else '-':24}" for w, g in zip(makers, got)))
    return out


def cmd_marks(a) -> int:
    if a.all:
        rows = rows_in(KEPT)
        for e in dict.fromkeys(r["exam"] for r in rows):
            mine = [r for r in rows if r["exam"] == e]
            print(f"{e}, {mine[0]['date']}. " + "; ".join(f"{w}: {' and '.join(sorted({r['brain'] for r in mine if r['maker'] == w and r['brain']})) or 'without the brain'}" for w in dict.fromkeys(r["maker"] for r in mine)))
            print("\n".join(table(mine)) + "\n")
        return 0
    if not a.run:
        raise SystemExit("marks <run>, or marks --all for every result so far")
    rows, says = result_rows(a.run)
    if not rows:
        raise SystemExit(f"no read-*.json in {folder_of(a.run)}: save what the Workflow tool returned there")
    print("\n".join(table(rows)))
    for (t, who), bs in says.items() if a.faults else []:
        print(f"\n{t}, {who}")
        for b in bs:
            print("\n".join([f"  {b['one_line']}", *(f"    - {x}" for x in b["faults"]), *(f"    - unfinished: {x}" for x in b["reads_unfinished"])]))
    keys = keys_of(a.run)
    few = sorted({r["task"] for r in rows if len(r["readers"]) < len(keys[r["task"]]["readers"])})
    if few:
        print(f"\na reader is missing: {', '.join(few)}")
    return 0


def cmd_keep(a) -> int:
    same = lambda r: (r["exam"], r["task"], r["maker"], r.get("trial"))  # noqa: E731
    there, rows = {same(r) for r in rows_in(KEPT)}, result_rows(a.run)[0]
    new = [r for r in rows if same(r) not in there]
    for r in new:
        add_row(KEPT, r)
    print(f"{len(new)} rows added to {KEPT}" + (f", {len(rows) - len(new)} were there already" if len(new) < len(rows) else ""))
    into, pair = KEPT.with_name("choices.jsonl"), lambda r: (r["exam"], r["set"], r["first"], r["second"])  # noqa: E731
    had = {pair(r) for r in rows_in(into)}
    met = [{**r, "set": f.stem} for f in sorted((folder_of(a.run) / "chosen").glob("*.json")) for r in json.loads(f.read_text(encoding="utf-8"))]
    for r in [r for r in met if pair(r) not in had]:
        add_row(into, r)
    if met:
        print(f"{sum(pair(r) not in had for r in met)} choices added to {into}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("run")
    b.add_argument("makers")
    b.add_argument("tasks", nargs="?")
    b.add_argument("--trials", type=int, default=1)
    b.add_argument("--at-once", type=int, default=3)
    b.add_argument("--model", default=MODEL)
    b.add_argument("--effort", default=EFFORT)
    b.add_argument("--go", action="store_true")
    f = sub.add_parser("photo")
    f.add_argument("run")
    f.add_argument("which", nargs="?")
    f.add_argument("apps", nargs="*")
    f.add_argument("--with", dest="more")
    f.add_argument("--anyway", action="store_true")
    c = sub.add_parser("pairs")
    c.add_argument("run")
    c.add_argument("pictures", nargs="+")
    c.add_argument("--each", type=int, default=6)
    c = sub.add_parser("chosen")
    c.add_argument("run")
    c.add_argument("output")
    n = sub.add_parser("letters")
    n.add_argument("run")
    n.add_argument("task")
    n.add_argument("folders", nargs="*")
    r = sub.add_parser("read")
    r.add_argument("run")
    r.add_argument("tasks", nargs="?")
    m = sub.add_parser("marks")
    m.add_argument("run", nargs="?")
    m.add_argument("--all", action="store_true")
    m.add_argument("-f", "--faults", action="store_true")
    k = sub.add_parser("keep")
    k.add_argument("run")
    a = p.parse_args(argv)
    try:
        return {"build": cmd_build, "photo": cmd_photo, "pairs": cmd_pairs, "chosen": cmd_chosen, "letters": cmd_letters, "read": cmd_read, "marks": cmd_marks, "keep": cmd_keep}[a.cmd](a)
    except W.WholeError as e:
        raise SystemExit(str(e)) from None


if __name__ == "__main__":
    raise SystemExit(main())
