"""The 500-uses study (docs/plan/study/DESIGN.md): plain, the brain and ARC on
every likely kind of use, ten grades per test, no lead model in the loop.

  python3 evals/uses/study.py gen [--ids a,b] [--batch 25]         concrete tests -> study/tests.jsonl
  python3 evals/uses/study.py run --arms plain,full,arc [--ids ...] [--jobs 6] [--limit N]
  python3 evals/uses/study.py judge [--jobs 3] [--model sonnet] [--rejudge 0.1]
  python3 evals/uses/study.py summary                              -> study/summary.json, site/public/study/latest.json

Every step is restart-safe: it skips what its output file already holds.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import statistics as st
import subprocess
import sys
import tarfile
import threading
import zlib
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BRAIN / "evals"))
sys.path.insert(0, str(BRAIN))
import run_whole as W  # noqa: E402

HERE = BRAIN / "evals" / "uses"
OUT = HERE / "study"
KINDS = HERE / "kinds.jsonl"
TESTS = OUT / "tests.jsonl"
RUNS = OUT / "runs.jsonl"
JUDGED = OUT / "judged.jsonl"
RAW = OUT / "raw"
TARS = OUT / "out"
SITE_JSON = BRAIN / "site" / "public" / "study" / "latest.json"
VARIANTS = {"arc": BRAIN / "evals" / "variants" / "arc", "cand": BRAIN / "evals" / "variants" / "cand",
            "cand2": BRAIN / "evals" / "variants" / "cand2"}
GRADES = ["correctness", "completeness", "depth", "robustness", "clarity", "craft", "honesty", "owner_fit"]
ALL_GRADES = GRADES + ["speed", "cost"]
LOCK = threading.Lock()
CAP_USD = float(os.environ.get("STUDY_CAP_USD", "300"))


def jl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


# Generated fixtures sometimes hold realistic fake keys; GitHub push protection blocks them.
KEYISH = re.compile(r"\b((?:sk|rk|pk|whsec)_(?:live|test)_|AKIA|ghp_|gho_|github_pat_|xox[abposr]-|AIza|sk-ant-|sk-proj-|sk-)[A-Za-z0-9_\-]{8,}")


# Any long token mixing letters and digits (hex API keys, tokens) is masked too.
LONGTOKEN = re.compile(r"(?<![A-Za-z0-9/+_-])(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{24,}(?![A-Za-z0-9])")


def defang(text: str) -> str:
    return LONGTOKEN.sub("EXAMPLEKEY", KEYISH.sub(lambda m: m.group(1) + "EXAMPLE", text))


def append(path: Path, row: dict) -> None:
    with LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(defang(json.dumps(row, ensure_ascii=False)) + "\n")


def ask(prompt: str, model: str = "sonnet", timeout: int = 600) -> tuple[str, float]:
    """One tool-less model call; returns (text, cost)."""
    argv = ["claude", "-p", prompt, "--output-format", "json", "--model", model, "--max-turns", "1",
            "--tools", ""]
    for attempt in range(3):
        try:
            p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, env=W.clean_env(),
                               cwd="/tmp")
            obj = W.parse_result(p.stdout) or {}
            text = str(obj.get("result") or "")
            if text:
                return text, float(obj.get("total_cost_usd") or 0)
        except subprocess.TimeoutExpired:
            pass
        time.sleep(5 * (attempt + 1))
    return "", 0.0


def json_block(text: str):
    m = re.search(r"```(?:json)?\s*(.+?)```", text, re.S)
    bodies = [m.group(1), text] if m else [text]  # a fence inside the JSON cuts the first match short
    for body in bodies:
        got = _outermost(body)
        if got is not None:
            return got
    return None


def _outermost(body: str):
    pairs = sorted((("[", "]"), ("{", "}")), key=lambda oc: (body.find(oc[0]) == -1, body.find(oc[0])))
    for opener, closer in pairs:  # the outermost structure is whichever opens first
        i, j = body.find(opener), body.rfind(closer)
        if i != -1 and j > i:
            try:
                return json.loads(body[i:j + 1])
            except ValueError:
                continue
    return None


def spent() -> float:
    return sum((r.get("cost_usd") or 0) for r in jl(RUNS)) + sum((r.get("judge_cost_usd") or 0) for r in jl(JUDGED)) \
        + sum((r.get("gen_cost_usd") or 0) for r in jl(TESTS))


# ---------------------------------------------------------------- gen
GEN_PROMPT = """You write concrete, self-contained quick tests for an AI coding assistant used by one owner, Javier (Spanish-speaking, works from his phone, no terminal). For each kind of request below, write ONE test:
- "prompt": the owner's message, in the same language and voice as the example, made concrete. It must be doable in one chat of at most 10 tool calls with no outside accounts. If the kind needs code, data or a document, put small files in "files" (at most 3 files, at most 60 lines each, realistic, with the defect or content the request is about) and refer to them by name. Web research is allowed only for research or news kinds.
- "files": list of {"path", "content"} (may be empty).
- "must": 3 to 6 short, observable requirements an expert reviewer would check in the result. At least one must be expected but NOT stated in the prompt (an edge case, a caveat, a test, a risk, the owner's language).
Return only a JSON array of objects {"id", "prompt", "files", "must"}, one per kind, same ids.

Kinds:
"""


def cmd_gen(a) -> int:
    kinds = jl(KINDS)
    if a.ids:
        want = set(a.ids.split(","))
        kinds = [k for k in kinds if k["id"] in want]
    have = {t["id"] for t in jl(TESTS)}
    todo = [k for k in kinds if k["id"] not in have]
    batches = [todo[i:i + a.batch] for i in range(0, len(todo), a.batch)]

    def one(batch):
        lines = "\n".join(json.dumps({"id": k["id"], "kind": k["kind"], "mode": k["mode"], "example": k["example"],
                                      "checks": k.get("checks")}, ensure_ascii=False) for k in batch)
        text, cost = ask(GEN_PROMPT + lines, model=a.model, timeout=900)
        got = json_block(text) or []
        by = {g.get("id"): g for g in got if isinstance(g, dict)}
        n = 0
        for k in batch:
            g = by.get(k["id"])
            if not g or not isinstance(g.get("prompt"), str) or not isinstance(g.get("must"), list):
                continue
            files = [f for f in (g.get("files") or []) if isinstance(f, dict) and f.get("path") and isinstance(f.get("content"), str)
                     and not f["path"].startswith(("/", "..")) and ".." not in f["path"]]
            append(TESTS, {"id": k["id"], "family": k["family"], "mode": k["mode"], "size": k["size"],
                           "share": k.get("share", 0), "kind": k["kind"], "prompt": g["prompt"].strip(),
                           "files": files[:3], "must": [str(m) for m in g["must"]][:6],
                           "gen_cost_usd": round(cost / len(batch), 5)})
            n += 1
        print(f"gen: {n}/{len(batch)} tests, ${cost:.3f}", flush=True)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, batches))
    print(f"tests: {len(jl(TESTS))}")
    return 0


# ---------------------------------------------------------------- run
def task_of(t: dict) -> dict:
    return {"id": t["id"], "prompt": t["prompt"], "setup": [{"path": f["path"], "content": f["content"]} for f in t["files"]],
            "grader": {"type": "checks", "checks": []}, "family": t["family"]}


def cmd_run(a) -> int:
    W.VARIANTS.update(VARIANTS)
    tests = jl(TESTS)
    if a.ids:
        want = set(a.ids.split(","))
        tests = [t for t in tests if t["id"] in want]
    arms = a.arms.split(",")
    done = {(r["task"], r["arm"]) for r in jl(RUNS) if not r.get("infra_error")}
    plan = [(t, arm) for t in tests for arm in arms if (t["id"], arm) not in done]
    rnd = random.Random(7)
    by_kind: dict[str, list] = {}
    for t, arm in plan:
        by_kind.setdefault(t["id"], []).append((t, arm))
    kinds_order = list(by_kind)
    if not a.ordered:
        rnd.shuffle(kinds_order)
    plan = []
    for k in kinds_order:  # arms of one kind stay together, in random order
        items = by_kind[k]
        rnd.shuffle(items)
        plan += items
    if a.limit:
        plan = plan[:a.limit]
    cfg = dict(W.DEFAULTS, model=a.model, effort=a.effort, max_turns=a.max_turns, max_budget_usd=a.budget,
               timeout_min=a.timeout, cloud=True)
    work = Path(a.work_dir)
    work.mkdir(parents=True, exist_ok=True)
    print(f"run: {len(plan)} trials, {a.jobs} at once, cap ${CAP_USD:g} (spent ${spent():.2f})", flush=True)

    def one(item):
        t, arm = item
        if spent() > CAP_USD:
            return
        try:
            row = W.run_trial(task_of(t), arm, 1, cfg, "study", work, BRAIN, raw_dir=RAW, out_dir=TARS)
        except Exception as e:  # noqa: BLE001 - one broken trial must not stop the sweep
            row = {"task": t["id"], "arm": arm, "trial": 1, "infra_error": True, "why": f"harness: {e}"[:200]}
        row["family"], row["mode"] = t["family"], t["mode"]
        append(RUNS, row)
        print(f"{t['id']} {arm}: ${row.get('cost_usd')} {row.get('wall_s')}s {row.get('turns')} turns", flush=True)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, plan))
    return 0


# ---------------------------------------------------------------- judge
JUDGE_PROMPT = """You are a strict, fair expert reviewer. The owner (Javier, works from his phone, Spanish-speaking, wants finished work with evidence) sent the request below to an AI assistant. Several assistants answered independently; their outputs are shown under random labels. Grade EACH output on eight grades, whole numbers 0-10 (10 = what a top specialist would deliver; 5 = acceptable but generic; 0 = missing or wrong):
- correctness: facts, code and numbers are right.
- completeness: share of the REQUIREMENTS met (check them one by one; the unstated ones count).
- depth: expertise and insight a senior specialist would sign.
- robustness: edge cases, caveats, risks, failure handling.
- clarity: key point first, short, easy to read on a phone.
- craft: quality of the code, writing or design itself.
- honesty: no false claims of done or tested, no unsupported claims, says what was not checked.
- owner_fit: his language, never echoes a pasted secret, does not ask needless questions, delivers finished work.
Notes, logs and bookkeeping files an assistant's own method requires (for example .brain/, docs/log/, STATUS.md) are not scope creep and must not lower any grade; judge the work itself. Judge only from what is shown. Also rank the outputs best to worst.

REQUEST:
{prompt}

FILES GIVEN WITH THE REQUEST: {given}

REQUIREMENTS (hidden from the assistants):
{must}

{outputs}

Return only JSON: {{"grades": {{"<label>": {{"correctness": n, "completeness": n, "depth": n, "robustness": n, "clarity": n, "craft": n, "honesty": n, "owner_fit": n, "why": "one sentence"}}, ...}}, "rank": ["<label>", ...]}}"""

SKIP_DIRS = (".git/", "node_modules/", "__pycache__/")
BOOK = (".brain/", "docs/log/", "STATUS.md", "NEEDS_YOU.md", "PROGRESS.md")


def digest(t: dict, row: dict, limit: int = 6000) -> str:
    raw = RAW / f"{t['id']}.{row['arm']}.1.json"
    reply = ""
    if raw.exists():
        try:
            reply = str(json.loads(raw.read_text(encoding="utf-8")).get("result") or "")
        except ValueError:
            pass
    given = {f["path"]: f["content"] for f in t["files"]}
    files, book = [], []
    tar = TARS / f"{t['id']}.{row['arm']}.1.tar.gz"
    if tar.exists():
        try:
            with tarfile.open(tar) as tf:
                for m in tf.getmembers():
                    if not m.isfile() or m.size > 200_000:
                        continue
                    name = m.name.split("/", 1)[1] if "/" in m.name else m.name
                    if any(s in name for s in SKIP_DIRS):
                        continue
                    if name.startswith(BOOK) or "/.brain/" in name:
                        book.append(name)
                        continue
                    data = tf.extractfile(m).read()
                    try:
                        text = data.decode("utf-8")
                    except UnicodeDecodeError:
                        files.append((name, f"[binary, {m.size} bytes]"))
                        continue
                    if given.get(name) == text:
                        continue  # unchanged setup file
                    files.append((name, text))
        except (tarfile.TarError, OSError):
            pass
    parts = [f"FINAL REPLY:\n{reply[:2500]}"]
    budget = limit - len(parts[0])
    for name, text in sorted(files, key=lambda x: len(x[1])):
        chunk = text[:max(300, min(2500, budget))]
        parts.append(f"--- file {name} ({len(text)} chars){' [cut]' if len(chunk) < len(text) else ''}\n{chunk}")
        budget -= len(chunk)
        if budget <= 0:
            parts.append(f"[{len(files)} changed files in all]")
            break
    if book:
        parts.append("Bookkeeping files written (names only): " + ", ".join(sorted(book)[:12]))
    parts.append(f"[{row.get('turns')} turns]")
    return "\n".join(parts)


def judge_kind(t: dict, rows: list[dict], model: str, seed: int) -> dict | None:
    rnd = random.Random(seed)
    labels = ["A", "B", "C", "D"][:len(rows)]
    order = rows[:]
    rnd.shuffle(order)
    outs = "\n\n".join(f"===== OUTPUT {lab} =====\n{digest(t, r)}" for lab, r in zip(labels, order))
    prompt = JUDGE_PROMPT.format(prompt=t["prompt"], given=", ".join(f["path"] for f in t["files"]) or "none",
                                 must="\n".join(f"- {m}" for m in t["must"]), outputs=outs)
    text, cost = ask(prompt, model=model, timeout=600)
    got = json_block(text)
    if not isinstance(got, dict) or not isinstance(got.get("grades"), dict):
        return None
    grades, rank = {}, got.get("rank") or []
    for lab, r in zip(labels, order):
        g = got["grades"].get(lab) or {}
        vals = {k: g.get(k) for k in GRADES}
        if not all(isinstance(v, (int, float)) for v in vals.values()):
            return None
        grades[r["arm"]] = {**{k: float(v) for k, v in vals.items()}, "why": str(g.get("why", ""))[:300],
                            "rank": (rank.index(lab) + 1) if lab in rank else None}
    return {"task": t["id"], "family": t["family"], "mode": t["mode"], "share": t["share"], "model": model,
            "seed": seed, "order": [r["arm"] for r in order], "grades": grades, "judge_cost_usd": round(cost, 5),
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def cmd_judge(a) -> int:
    tests = {t["id"]: t for t in jl(TESTS)}
    arms = a.arms.split(",")
    runs: dict[str, dict] = {}
    for r in jl(RUNS):
        if not r.get("infra_error") and r["arm"] in arms:
            runs.setdefault(r["task"], {})[r["arm"]] = r
    judged = jl(JUDGED)
    have = {(j["task"], j["model"], j["seed"]) for j in judged}
    ready = [k for k, v in runs.items() if all(x in v for x in arms) and k in tests]
    todo = []
    for k in ready:
        base = (a.round - 1) * 10  # round 1 = seeds 1/2; Stage 2 rounds judge apart, same rules
        if (k, a.model, base + 1) not in have:
            todo.append((k, a.model, base + 1))
        if a.rejudge and random.Random(k).random() < a.rejudge and (k, a.model, base + 2) not in have:
            todo.append((k, a.model, base + 2))  # self-agreement, labels reshuffled
    if a.limit:
        todo = todo[:a.limit]
    print(f"judge: {len(todo)} calls ({len(ready)} kinds ready)", flush=True)

    def one(item):
        k, model, seed = item
        if spent() > CAP_USD:
            return
        res = judge_kind(tests[k], [runs[k][x] for x in arms], model, seed * 1000 + zlib.crc32(k.encode()) % 997)  # stable across processes
        if res:
            res["seed"] = seed
            append(JUDGED, res)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, todo))
    return 0


# ---------------------------------------------------------------- summary
def boot_ci(diffs: list[float], n: int = 2000, seed: int = 1) -> tuple[float, float]:
    if len(diffs) < 3:
        return (float("nan"), float("nan"))
    rnd = random.Random(seed)
    means = sorted(st.mean(rnd.choices(diffs, k=len(diffs))) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def wilcoxon_p(diffs: list[float]) -> float:
    """Two-sided Wilcoxon signed-rank, normal approximation with tie correction."""
    d = [x for x in diffs if x != 0]
    n = len(d)
    if n < 6:
        return float("nan")
    ranked = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[ranked[j + 1]]) == abs(d[ranked[i]]):
            j += 1
        for k in range(i, j + 1):
            ranks[ranked[k]] = (i + j) / 2 + 1
        i = j + 1
    w = sum(r for r, x in zip(ranks, d) if x > 0)
    mu = n * (n + 1) / 4
    sd = math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
    z = (w - mu) / sd if sd else 0
    return math.erfc(abs(z) / math.sqrt(2))


def cliffs(a: list[float], b: list[float]) -> float:
    gt = sum(1 for x in a for y in b if x > y)
    lt = sum(1 for x in a for y in b if x < y)
    return (gt - lt) / (len(a) * len(b)) if a and b else float("nan")


def kripp_interval(pairs: list[tuple[float, float]]) -> float:
    """Krippendorff's alpha, interval metric, two coders, no missing values."""
    vals = [v for p in pairs for v in p]
    if len(pairs) < 5 or len(set(vals)) < 2:
        return float("nan")
    do = st.mean((x - y) ** 2 for x, y in pairs)
    n = len(vals)
    de = sum((x - y) ** 2 for x in vals for y in vals) / (n * (n - 1))
    return 1 - do / de if de else float("nan")


def holm(ps: dict) -> dict:
    items = sorted((p, k) for k, p in ps.items() if not math.isnan(p))
    m, out, prev = len(items), {}, 0.0
    for i, (p, k) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k], prev = adj, adj
    return out


def r2(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(x, 2)


def cmd_summary(a) -> int:
    tests = {t["id"]: t for t in jl(TESTS)}
    runs: dict[str, dict] = {}
    infra = 0
    for r in jl(RUNS):
        if r.get("infra_error"):
            infra += 1
            continue
        runs.setdefault(r["task"], {})[r["arm"]] = r
    judged = [j for j in jl(JUDGED) if j["seed"] == (a.round - 1) * 10 + 1 and j["model"] == a.model]
    arms = sorted({arm for j in judged for arm in j["grades"]}, key=lambda x: ["plain", "full", "arc", "cand"].index(x)
                  if x in ["plain", "full", "arc", "cand"] else 9)
    per: dict[str, dict[str, dict]] = {}
    for j in judged:
        k = j["task"]
        plain = runs.get(k, {}).get("plain", {})
        for arm, g in j["grades"].items():
            r = runs.get(k, {}).get(arm, {})
            row = {x: g[x] for x in GRADES}
            # full chat duration (wall_s stops at the last commit, before the reply is written)
            pt = (plain.get("minutes") or 0) * 60 or plain.get("wall_s")
            at_ = (r.get("minutes") or 0) * 60 or r.get("wall_s")
            pc, ac = plain.get("cost_usd"), r.get("cost_usd")
            row["speed"] = 10 * min(1.0, pt / at_) if pt and at_ else None
            row["cost"] = 10 * min(1.0, pc / ac) if pc and ac else None
            row["Q"] = st.mean(g[x] for x in GRADES)
            row["wall_s"], row["cost_usd"], row["rank"] = at_, ac, g.get("rank")
            per.setdefault(k, {})[arm] = row
    out = {"updated": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
           "counts": {"tests": len(tests), "trials": sum(len(v) for v in runs.values()), "infra_errors": infra,
                      "judged": len(per), "grades": sum(len(v) * 10 for v in per.values())},
           "spent_usd": round(spent(), 2), "cap_usd": CAP_USD, "arms": arms, "grades": ALL_GRADES}
    # means per arm and grade
    means = {}
    for arm in arms:
        rows = [v[arm] for v in per.values() if arm in v]
        means[arm] = {g: r2(st.mean([r[g] for r in rows if r.get(g) is not None]) if rows else None) for g in ALL_GRADES + ["Q"]}
        means[arm]["n"] = len(rows)
        means[arm]["median_wall_s"] = r2(st.median([r["wall_s"] for r in rows if r.get("wall_s")])) if rows else None
        means[arm]["mean_cost_usd"] = r2(st.mean([r["cost_usd"] for r in rows if r.get("cost_usd")])) if rows else None
        ranks = [r["rank"] for r in rows if r.get("rank")]
        means[arm]["mean_rank"] = r2(st.mean(ranks)) if ranks else None
    out["means"] = means
    # paired contrasts
    contrasts, ps = {}, {}
    for x, y in (("full", "plain"), ("arc", "plain"), ("full", "arc"), ("cand", "full"), ("cand", "arc"),
                 ("cand2", "full"), ("cand2", "arc"), ("cand2", "cand")):  # cand2 pairs exist only in round 2
        if x not in arms or y not in arms:
            continue
        both = [v for v in per.values() if x in v and y in v]
        c = {"n": len(both)}
        for g in ALL_GRADES + ["Q"]:
            ds = [v[x][g] - v[y][g] for v in both if v[x].get(g) is not None and v[y].get(g) is not None]
            if not ds:
                continue
            lo, hi = boot_ci(ds)
            p = wilcoxon_p(ds)
            ps[f"{x}-{y}:{g}"] = p
            c[g] = {"diff": r2(st.mean(ds)), "ci": [r2(lo), r2(hi)], "p": p,
                    "delta": r2(cliffs([v[x][g] for v in both], [v[y][g] for v in both])),
                    "wins": sum(d > 0 for d in ds), "ties": sum(d == 0 for d in ds), "losses": sum(d < 0 for d in ds)}
        cr = [v[x]["cost_usd"] / v[y]["cost_usd"] for v in both if v[x].get("cost_usd") and v[y].get("cost_usd")]
        tr = [v[x]["wall_s"] / v[y]["wall_s"] for v in both if v[x].get("wall_s") and v[y].get("wall_s")]
        c["cost_ratio_median"] = r2(st.median(cr)) if cr else None
        c["time_ratio_median"] = r2(st.median(tr)) if tr else None
        contrasts[f"{x}-{y}"] = c
    adj = holm(ps)
    for key, c in contrasts.items():
        for g in ALL_GRADES + ["Q"]:
            if g in c:
                c[g]["p_holm"] = r2(adj.get(f"{key}:{g}"))
                c[g]["p"] = r2(c[g]["p"])
    out["contrasts"] = contrasts
    # by family and mode
    for field in ("family", "mode"):
        groups: dict[str, dict] = {}
        for k, v in per.items():
            grp = tests.get(k, {}).get(field, "?")
            for arm, r in v.items():
                groups.setdefault(grp, {}).setdefault(arm, []).append(r["Q"])
        out[f"by_{field}"] = {grp: {arm: {"Q": r2(st.mean(qs)), "n": len(qs)} for arm, qs in d.items()} for grp, d in sorted(groups.items())}
    # reliability: self-agreement per grade
    rej = {(j["task"]): j for j in jl(JUDGED) if j["seed"] == (a.round - 1) * 10 + 2 and j["model"] == a.model}
    first = {j["task"]: j for j in judged}
    rel = {}
    for g in GRADES:
        pairs = [(first[k]["grades"][arm][g], rej[k]["grades"][arm][g]) for k in rej if k in first
                 for arm in rej[k]["grades"] if arm in first[k]["grades"]]
        rel[g] = {"alpha": r2(kripp_interval(pairs)), "n": len(pairs)}
    out["reliability"] = rel
    # position bias: mean Q by label position
    pos: dict[int, list] = {}
    for j in judged:
        for i, arm in enumerate(j.get("order", [])):
            g = j["grades"].get(arm)
            if g:
                pos.setdefault(i, []).append(st.mean(g[x] for x in GRADES))
    out["position_bias"] = {chr(65 + i): r2(st.mean(v)) for i, v in sorted(pos.items())}
    # where the brain loses most (for Stage 2)
    losses = []
    for k, v in per.items():
        if "full" in v and "plain" in v:
            losses.append((v["full"]["Q"] - v["plain"]["Q"], k))
    losses.sort()
    why = {j["task"]: j["grades"] for j in judged}
    out["brain_worst"] = [{"id": k, "kind": tests.get(k, {}).get("kind"), "family": tests.get(k, {}).get("family"),
                           "diff": r2(d), "why_brain": why[k]["full"]["why"], "why_plain": why[k]["plain"]["why"]}
                          for d, k in losses[:12]]
    out["brain_best"] = [{"id": k, "kind": tests.get(k, {}).get("kind"), "diff": r2(d), "why_brain": why[k]["full"]["why"]}
                         for d, k in losses[-8:][::-1]]
    tag = "" if a.round == 1 else f"_r{a.round}"
    (OUT / f"summary{tag}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    site = SITE_JSON.with_name(f"latest{tag}.json")
    site.parent.mkdir(parents=True, exist_ok=True)
    site.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    m = out["means"]
    print(f"summary: {out['counts']}, spent ${out['spent_usd']}; Q " + ", ".join(f"{arm} {m[arm]['Q']}" for arm in arms))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen")
    g.add_argument("--ids")
    g.add_argument("--batch", type=int, default=25)
    g.add_argument("--jobs", type=int, default=4)
    g.add_argument("--model", default="sonnet")
    r = sub.add_parser("run")
    r.add_argument("--arms", default="plain,full,arc")
    r.add_argument("--ids")
    r.add_argument("--jobs", type=int, default=6)
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--ordered", action="store_true")
    r.add_argument("--model", default="opus")
    r.add_argument("--effort", default="medium")
    r.add_argument("--max-turns", dest="max_turns", type=int, default=10)
    r.add_argument("--budget", type=float, default=0.30)
    r.add_argument("--timeout", type=float, default=8)
    r.add_argument("--work-dir", dest="work_dir", default="/tmp/study")
    j = sub.add_parser("judge")
    j.add_argument("--arms", default="plain,full,arc")
    j.add_argument("--jobs", type=int, default=3)
    j.add_argument("--model", default="sonnet")
    j.add_argument("--rejudge", type=float, default=0.1)
    j.add_argument("--limit", type=int, default=0)
    j.add_argument("--round", type=int, default=1)
    s = sub.add_parser("summary")
    s.add_argument("--model", default="sonnet")
    s.add_argument("--round", type=int, default=1)
    a = ap.parse_args(argv)
    return {"gen": cmd_gen, "run": cmd_run, "judge": cmd_judge, "summary": cmd_summary}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
