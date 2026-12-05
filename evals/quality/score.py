#!/usr/bin/env python3
"""Quality score of one output (docs/plan/quality/PLAN.md §2), 0-100.

Three independent measures, each kept separately in a run row:

  A  graded hidden checks: the task's checks/check.py, run in a subprocess.
  B  rubric judge: headless `claude -p` scores each rubric criterion 0-10 with
     one sentence; criteria order shuffled per run; median of n runs.
  C  blind pairwise judge: two outputs of one task, both orders; a side wins
     only if it wins in both.

  quality = 0.5*A + 0.3*(10*mean B) + 0.2*pairwise   (pairwise: 100 win, 50 tie, 0 loss)

The judge never sees an arm name or a trial path: files are pasted as text under
their path inside the project, and an app's screenshot is copied into a neutral
folder first. Tests inject `ask` (a fake judge), so no model is called there.

  python3 evals/quality/score.py A <task-id> <output-dir>
  python3 evals/quality/score.py B <task-id> <output-dir> [--n 3] [--model opus] [--effort high]
  python3 evals/quality/score.py C <task-id> <output-dir-1> <output-dir-2>
  python3 evals/quality/score.py judge evals/runs/<run>.jsonl [--n 3] [--budget 5] [--tasks a,b] [--table-only]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRAIN = HERE.parents[1]
KINDS = ("app", "code", "research", "document", "stats", "finance", "longproject")
WEIGHTS = {"A": 0.5, "B": 0.3, "C": 0.2}
PAIR_POINTS = {"win": 100.0, "tie": 50.0, "loss": 0.0}
CHECK_TIMEOUT = 330
JUDGE_TIMEOUT = 300  # seconds per judge call  # INTERFACE.md: checks finish in under 5 minutes
DEFAULT_CRITERIA = ("correctness", "completeness", "depth and insight", "robustness and edge cases",
                    "clarity and usefulness for the owner", "craft")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", ".cache",
             "checks", "hidden", "ladder"}
TEXT_EXT = {".md", ".txt", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".css", ".json",
            ".csv", ".tsv", ".yml", ".yaml", ".toml", ".sh", ".sql", ".r", ".ipynb", ".svg", ".xml", ".ini", ".cfg",
            ".go", ".rs", ".java", ".kt", ".swift", ".c", ".h", ".cpp", ".rb", ".php", ".webmanifest", ""}
FILE_CAP = 15000   # characters per file shown to a judge
TOTAL_CAP = 90000  # characters of all files shown to a judge

JUDGE_RULES = """Judge as the expert owner who asked would: what would he actually want to receive?
Length is not a virtue: extra words, files or features that do not serve the request earn nothing, and padding,
repetition or filler counts against clarity. A short answer that is right and complete beats a long one.
You do not know who or what produced the output; judge only what is in front of you."""

B_PROMPT = """You are grading one output against a rubric. {rules}

THE REQUEST (what the owner said):
<<<
{request}
>>>

THE RUBRIC (score every criterion 0-10; the anchors say what 2, 5 and 8 look like):
{criteria}
{shot}
THE OUTPUT (files of the delivered project, each under its path; long files are cut):
{files}

Reply with one JSON object and nothing else:
{{"scores": {{{keys}}}}}
where each value is {{"score": <integer 0-10>, "reason": "<one sentence>"}}."""

C_PROMPT = """You are comparing two outputs for the same request, side by side. {rules}
Weigh correctness first, then completeness against what an expert would deliver, depth, robustness, clarity
for the owner (phone-first, key point first) and craft. The order in which they are shown means nothing.
{rubric}
THE REQUEST:
<<<
{request}
>>>
{shot}
OUTPUT 1:
{one}

OUTPUT 2:
{two}

Reply with one JSON object and nothing else:
{{"better": "1" or "2" or "tie", "reason": "<one sentence>"}}"""


class ScoreError(ValueError):
    """An expected problem; its message is the one line the user sees."""


# ---------------------------------------------------------------- tasks
def load_task(folder: Path) -> dict:
    """task.json of one quality task folder (INTERFACE.md), with its folder."""
    folder = Path(folder)
    p = folder / "task.json"
    if not p.is_file():
        raise ScoreError(f"no task.json in {folder}")
    t = json.loads(p.read_text(encoding="utf-8"))
    for k in ("id", "kind", "prompt"):
        if not isinstance(t.get(k), str) or not t[k].strip():
            raise ScoreError(f"{p}: missing '{k}'")
    if t["kind"] not in KINDS:
        raise ScoreError(f"{p}: kind must be one of {', '.join(KINDS)}")
    t["dir"] = folder.resolve()
    return t


def load_tasks(base: Path = HERE) -> dict[str, dict]:
    out = {}
    for p in sorted(Path(base).glob("*/task.json")):
        t = load_task(p.parent)
        out[t["id"]] = t
    return out


def find_task(task_id: str, base: Path = HERE) -> dict:
    folder = Path(base) / task_id
    if (folder / "task.json").is_file():
        return load_task(folder)
    tasks = load_tasks(base)
    if task_id not in tasks:
        raise ScoreError(f"no quality task {task_id} under {base}")
    return tasks[task_id]


# ---------------------------------------------------------------- A: graded checks
def parse_checks(stdout: str) -> list[dict]:
    """The checks list from the last JSON line of check.py's output."""
    for line in reversed((stdout or "").strip().splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("checks"), list):
            out = []
            for i, ch in enumerate(obj["checks"], 1):
                if not isinstance(ch, dict):
                    raise ScoreError(f"check {i} is not an object")
                w, s = ch.get("weight", 1), ch.get("score")
                if isinstance(w, bool) or not isinstance(w, (int, float)) or w <= 0:
                    raise ScoreError(f"check {ch.get('id', i)}: weight must be a positive number")
                if isinstance(s, bool) or not isinstance(s, (int, float)):
                    raise ScoreError(f"check {ch.get('id', i)}: score must be a number")
                out.append({"id": str(ch.get("id", i)), "weight": float(w), "score": min(1.0, max(0.0, float(s))),
                            "note": str(ch.get("note", ""))[:200]})
            return out
    raise ScoreError("check.py printed no JSON line with a checks list")


def weighted_score(checks: list[dict]) -> float:
    """Weighted mean of check scores x 100."""
    total = sum(c["weight"] for c in checks)
    if not total:
        return 0.0
    return round(100 * sum(c["weight"] * c["score"] for c in checks) / total, 2)


def A(task: dict, out: Path, timeout: float = CHECK_TIMEOUT) -> dict:
    """Run checks/check.py on the output; {"score", "checks", "error"}. A check
    script that crashes or prints nothing gives score 0 with the error kept."""
    script = Path(task["dir"]) / "checks" / "check.py"
    if not script.is_file():
        return {"score": None, "checks": [], "error": "task has no checks/check.py"}
    try:
        proc = subprocess.run([sys.executable, "-I", str(script), str(Path(out).resolve())], cwd=str(task["dir"]),
                              capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"score": 0.0, "checks": [], "error": f"check.py timed out after {timeout:g} s"}
    try:
        checks = parse_checks(proc.stdout)
    except ScoreError as e:
        tail = (proc.stderr or proc.stdout).strip().splitlines()
        return {"score": 0.0, "checks": [], "error": f"{e} (exit {proc.returncode}: {tail[-1][:160] if tail else ''})"}
    return {"score": weighted_score(checks), "checks": checks, "error": None}


# ---------------------------------------------------------------- what a judge sees
def output_files(out: Path, file_cap: int = FILE_CAP, total_cap: int = TOTAL_CAP) -> str:
    """The output's text files under their relative paths, capped; binaries listed by name."""
    out = Path(out)
    parts, used, skipped = [], 0, []
    files = []
    for p in sorted(out.rglob("*")):
        rel = p.relative_to(out)
        if any(part in SKIP_DIRS or (part.startswith(".") and part not in (".brain",)) for part in rel.parts[:-1]):
            continue
        if p.is_file() and not p.is_symlink():
            files.append((rel, p))
    # the owner-facing files first, then code, then the rest
    def rank(item):
        rel = item[0]
        top = len(rel.parts) == 1
        return (0 if top and rel.suffix.lower() in (".md", ".txt") else 1 if top else 2, rel.as_posix())
    for rel, p in sorted(files, key=rank):
        if rel.suffix.lower() not in TEXT_EXT or rel.name.startswith(".") and rel.name not in (".gitignore",):
            skipped.append(f"{rel.as_posix()} ({p.stat().st_size} bytes)")
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            skipped.append(f"{rel.as_posix()} ({p.stat().st_size} bytes, binary)")
            continue
        if used >= total_cap:
            skipped.append(f"{rel.as_posix()} ({len(text)} chars, not shown: size cap)")
            continue
        room = min(file_cap, total_cap - used)
        body = text if len(text) <= room else text[:room] + f"\n[... cut: {len(text) - room} more characters]"
        used += len(body)
        parts.append(f"=== {rel.as_posix()} ===\n{body}")
    if skipped:
        parts.append("=== other files (not shown) ===\n" + "\n".join(skipped[:80]))
    return "\n\n".join(parts) if parts else "(the output folder is empty)"


SHOT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [url, png] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  try { await page.goto(url, { waitUntil: 'load', timeout: 20000 }); } catch (e) {}
  await page.waitForTimeout(1500);
  await page.screenshot({ path: png, fullPage: false });
  await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
"""


def app_entry(out: Path) -> Path | None:
    """The page an app opens on: index.html at the top, or in a usual folder."""
    out = Path(out)
    for rel in ("index.html", "public/index.html", "app/index.html", "src/index.html", "web/index.html", "site/index.html",
                "docs/index.html"):
        if (out / rel).is_file():
            return out / rel
    hits = [p for p in sorted(out.rglob("index.html")) if not (set(p.relative_to(out).parts) & SKIP_DIRS)]
    return hits[0] if hits else None


def wants_shot(task: dict, out: Path) -> bool:
    """Apps and long projects, and any output whose deliverable is a web page."""
    return task["kind"] in ("app", "longproject") or app_entry(out) is not None


def screenshot(out: Path, dest: Path) -> Path | None:
    """A 390 px wide screenshot of the app's start page, or None."""
    entry = app_entry(out)
    if entry is None or not shutil.which("node"):
        return None
    with tempfile.TemporaryDirectory(prefix="q-shot-") as tmp:
        js = Path(tmp) / "shot.js"
        js.write_text(SHOT_JS, encoding="utf-8")
        try:
            r = subprocess.run(["node", str(js), entry.resolve().as_uri(), str(dest)], capture_output=True, text=True,
                               timeout=90)
        except subprocess.TimeoutExpired:
            return None
    return dest if r.returncode == 0 and Path(dest).is_file() else None


# ---------------------------------------------------------------- the judge call
def claude_ask(prompt: str, model: str, effort: str, cwd: Path, read_files: bool = False) -> tuple[str, float]:
    """One headless judge call; returns (reply text, cost in $). With read_files
    the judge may use Read (to open the screenshots in its folder) and nothing else."""
    argv = ["claude", "-p", prompt, "--output-format", "json", "--model", model, "--effort", effort,
            "--max-turns", "4" if read_files else "1", "--tools", "Read" if read_files else ""]
    if read_files:
        argv += ["--allowedTools", "Read", "--permission-mode", "dontAsk"]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=JUDGE_TIMEOUT, cwd=str(cwd),
                           stdin=subprocess.DEVNULL, env=_judge_env())
    except subprocess.TimeoutExpired:  # a hung call is an unusable reply (retried once), never a crash
        return "judge call timed out", 0.0
    try:
        obj = json.loads(r.stdout)
    except ValueError:
        return (r.stderr or r.stdout)[:300], 0.0
    cost = obj.get("total_cost_usd")
    return str(obj.get("result", "")), float(cost) if isinstance(cost, (int, float)) else 0.0


def _judge_env() -> dict:
    import os
    env = dict(os.environ)
    env["BRAIN_NO_CAPTURE"] = "1"  # the brain's Stop hook must not log judge calls as sessions
    return env


def parse_json_reply(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


# ---------------------------------------------------------------- B: rubric judge
_HEAD = re.compile(r"^#{2,3}\s+(?:\d+[.)]\s*)?(.+?)\s*$")
_ITEM = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+\*\*(.+?)\*\*")


def rubric_criteria(text: str) -> list[dict]:
    """Criteria of a rubric.md: each `## name` or `### name` heading (a leading
    "1." is dropped) with the text under it. Only when there are no headings,
    `1. **name**` list items. Anchor bullets such as `- **2:** ...` and headings
    like 'Anchors' or 'Notes' are never criteria."""
    lines = (text or "").splitlines()
    heads = [i for i, ln in enumerate(lines) if _HEAD.match(ln)]
    pattern = _HEAD if heads else _ITEM
    crit, cur = [], None
    for line in lines:
        m = pattern.match(line)
        name = re.sub(r"[*_`]", "", m.group(1)).strip().rstrip(":") if m else ""
        if m and re.fullmatch(r"[\d\s.:/-]*", name):  # an anchor ("2:", "5", "8/10"), not a criterion
            m = None
        if m:
            name = re.sub(r"\s*\(.*?\)\s*$", "", name).strip() or name
            if name.lower() in ("anchors", "notes", "scale", "scoring", "how to score", "rubric"):
                cur = None
                continue
            cur = {"name": name, "text": [line]}
            crit.append(cur)
        elif cur is not None:
            cur["text"].append(line)
    out = [{"name": c["name"], "text": "\n".join(c["text"]).strip()} for c in crit]
    return out or [{"name": n, "text": f"## {n}"} for n in DEFAULT_CRITERIA]


GENERIC_RUBRIC = """## Correctness
- **2:** wrong results, broken behaviour or false statements. **5:** mostly right, one real error. **8:** right throughout; nothing claimed that is not so.

## Completeness
- **2:** misses a main part of the request. **5:** does what was asked, nothing a careful expert would add. **8:** everything asked, plus what an expert would add unasked (tests, edge cases, risks, next steps).

## Depth and insight
- **2:** superficial. **5:** competent but generic. **8:** shows real understanding of this case; trade-offs and the reason behind choices are explicit.

## Robustness and edge cases
- **2:** fails on obvious edge cases or bad input. **5:** handles the common ones. **8:** handles edge cases, errors and limits deliberately.

## Clarity and usefulness for the owner
- **2:** the result is hard to find or use. **5:** usable, but buried or wordy. **8:** key point first, works and reads well on a phone, nothing to dig for.

## Craft
- **2:** sloppy code, design or writing. **5:** acceptable. **8:** clean, idiomatic, consistent; a professional would sign it ({craft}).
"""
CRAFT = {"app": "code quality and visual design", "longproject": "code quality, design and structure",
         "code": "code quality and tests", "research": "writing and sourcing", "document": "writing and voice",
         "stats": "analysis code and presentation of numbers", "finance": "analysis and presentation of numbers"}


def task_rubric(task: dict) -> list[dict]:
    """The task's rubric.md, else evals/quality/rubrics/<kind>.md, else the generic rubric."""
    for p in (Path(task["rubric_path"]) if task.get("rubric_path") else None,
              (Path(task["dir"]) / task.get("rubric", "rubric.md")) if task.get("dir") else None,
              HERE / "rubrics" / f"{task['kind']}.md"):
        if p is not None and p.is_file():
            return rubric_criteria(p.read_text(encoding="utf-8"))
    return rubric_criteria(GENERIC_RUBRIC.format(craft=CRAFT.get(task["kind"], "craft")))


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def b_prompt(task: dict, criteria: list[dict], files: str, shot: bool) -> str:
    keys = ", ".join(f'"{_key(c["name"])}": {{...}}' for c in criteria)
    shot_line = ("\nA screenshot of the app's start page at phone width (390 px) is in this folder as "
                 "screenshot.png: open it with the Read tool before scoring.\n" if shot else "")
    return B_PROMPT.format(rules=JUDGE_RULES, request=task["prompt"].strip(),
                           criteria="\n\n".join(f'[key "{_key(c["name"])}"]\n{c["text"]}' for c in criteria),
                           shot=shot_line, files=files, keys=keys)


def parse_b_reply(text: str, criteria: list[dict]) -> dict[str, dict] | None:
    """{criterion name: {"score", "reason"}} or None when the reply is unusable."""
    obj = parse_json_reply(text)
    if not obj:
        return None
    scores = obj.get("scores", obj)
    if not isinstance(scores, dict):
        return None
    out = {}
    for c in criteria:
        v = scores.get(_key(c["name"]), scores.get(c["name"]))
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            v = {"score": v, "reason": ""}
        if not isinstance(v, dict) or isinstance(v.get("score"), bool) or not isinstance(v.get("score"), (int, float)):
            return None
        out[c["name"]] = {"score": min(10.0, max(0.0, float(v["score"]))), "reason": str(v.get("reason", ""))[:300]}
    return out


def B(task: dict, out: Path, judge: str = "opus", effort: str = "high", n: int = 3, ask=None,
      seed: int = 0, retries: int = 1) -> dict:
    """Rubric judge, n runs, criteria shuffled per run. Returns
    {"mean", "criteria": {name: median}, "runs": [{name: score}], "reasons", "cost_usd", "errors"}."""
    ask = ask or claude_ask
    criteria = task_rubric(task)
    files = output_files(out)
    runs, reasons, cost, errors = [], {}, 0.0, 0
    with tempfile.TemporaryDirectory(prefix="q-judge-") as tmp:
        shot = wants_shot(task, out) and screenshot(out, Path(tmp) / "screenshot.png") is not None
        for i in range(n):
            order = list(criteria)
            random.Random(f"{seed}:{task['id']}:{i}").shuffle(order)
            got = None
            for _ in range(retries + 1):
                text, spent = ask(b_prompt(task, order, files, shot), judge, effort, Path(tmp), shot)
                cost += spent
                got = parse_b_reply(text, criteria)
                if got:
                    break
                errors += 1
            if got:
                runs.append({k: v["score"] for k, v in got.items()})
                for k, v in got.items():
                    reasons.setdefault(k, []).append(v["reason"])
    if not runs:
        return {"mean": None, "criteria": {}, "runs": [], "reasons": {}, "cost_usd": round(cost, 4), "errors": errors,
                "screenshot": shot}
    med = {c["name"]: statistics.median(r[c["name"]] for r in runs) for c in criteria}
    return {"mean": round(statistics.mean(med.values()), 3), "criteria": med, "runs": runs,
            "reasons": {k: v[0] for k, v in reasons.items()}, "cost_usd": round(cost, 4), "errors": errors,
            "screenshot": shot}


# ---------------------------------------------------------------- C: pairwise judge
def c_prompt(task: dict, one: str, two: str, rubric: str, shots: bool) -> str:
    shot_line = ("\nScreenshots of each app's start page at phone width are in this folder: output1.png and "
                 "output2.png (one may be missing). Open them with the Read tool before deciding.\n" if shots else "")
    return C_PROMPT.format(rules=JUDGE_RULES, request=task["prompt"].strip(), one=one, two=two, shot=shot_line,
                           rubric=f"\nTHE RUBRIC FOR THIS KIND OF WORK:\n{rubric}\n" if rubric else "")


def _side(reply: dict | None) -> str:
    b = str((reply or {}).get("better", "")).strip().strip('"').lower()
    return b if b in ("1", "2", "tie") else "error"


def combine_orders(v1: str, v2: str) -> str:
    """Order 1 shows A as 1; order 2 shows B as 1. Returns 'A', 'B' or 'tie':
    a side wins only if it wins in both orders."""
    w1 = {"1": "A", "2": "B"}.get(v1, "tie")
    w2 = {"1": "B", "2": "A"}.get(v2, "tie")
    return w1 if w1 == w2 else "tie"


def C(task: dict, out_a: Path, out_b: Path, judge: str = "opus", effort: str = "high", ask=None) -> dict:
    """Blind pairwise verdict for output A vs output B, both orders.
    Returns {"winner": "A"|"B"|"tie", "points_a", "points_b", "order1", "order2", "reasons", "cost_usd"}."""
    ask = ask or claude_ask
    fa, fb = output_files(out_a), output_files(out_b)
    rubric = "\n".join(c["text"] for c in task_rubric(task))
    cost, verdicts, reasons = 0.0, [], []
    with tempfile.TemporaryDirectory(prefix="q-pair-") as tmp:
        tmp = Path(tmp)
        sa = screenshot(out_a, tmp / "a.png") if wants_shot(task, out_a) else None
        sb = screenshot(out_b, tmp / "b.png") if wants_shot(task, out_b) else None
        for first, second, s1, s2 in ((fa, fb, sa, sb), (fb, fa, sb, sa)):
            for name in ("output1.png", "output2.png"):
                (tmp / name).unlink(missing_ok=True)
            if s1:
                shutil.copy(s1, tmp / "output1.png")
            if s2:
                shutil.copy(s2, tmp / "output2.png")
            shots = bool(s1 or s2)
            text, spent = ask(c_prompt(task, first, second, rubric, shots), judge, effort, tmp, shots)
            cost += spent
            reply = parse_json_reply(text)
            verdicts.append(_side(reply))
            reasons.append(str((reply or {}).get("reason", text[:200]))[:300])
    win = combine_orders(*verdicts)
    pa = {"A": 100.0, "B": 0.0, "tie": 50.0}[win]
    return {"winner": win, "points_a": pa, "points_b": 100.0 - pa, "order1": verdicts[0], "order2": verdicts[1],
            "reasons": reasons, "cost_usd": round(cost, 4)}


# ---------------------------------------------------------------- the score
def quality(a: float | None, b_mean: float | None, pair: float | None) -> float | None:
    """0.5*A + 0.3*(10*mean B) + 0.2*pairwise; None until all three parts exist."""
    if a is None or b_mean is None or pair is None:
        return None
    return round(WEIGHTS["A"] * a + WEIGHTS["B"] * 10 * b_mean + WEIGHTS["C"] * pair, 2)


def quality_without_pair(a: float | None, b_mean: float | None) -> float | None:
    """A and B only, rescaled to 0-100 (the ladder check, where there is no pair)."""
    if a is None and b_mean is None:
        return None
    if a is None:
        return round(10 * b_mean, 2)
    if b_mean is None:
        return round(a, 2)
    return round((WEIGHTS["A"] * a + WEIGHTS["B"] * 10 * b_mean) / (WEIGHTS["A"] + WEIGHTS["B"]), 2)


def bootstrap_ci(values: list[float], level: float = 0.9, reps: int = 2000, seed: int = 0) -> tuple[float, float] | None:
    """Percentile bootstrap interval of the mean (seeded, so reports repeat)."""
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return None
    if len(vals) == 1:
        return (vals[0], vals[0])
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(vals, k=len(vals))) for _ in range(reps))
    lo = means[int((1 - level) / 2 * (reps - 1))]
    hi = means[int((1 + level) / 2 * (reps - 1))]
    return (round(lo, 2), round(hi, 2))


# ---------------------------------------------------------------- judge a whole-brain run
# `score.py judge <run.jsonl>`: B and C on the outputs run_whole --save-output kept
# (<run>.out/<task>.<arm>.<n>.tar.gz); A is the hidden grader's share met
# (req_met/req_total) from the row. Writes <run>.quality.jsonl, one row per trial,
# after every judged item, so a restart only judges what is missing.
KIND_RULES = (("research", "research"), ("-fin-", "finance"), ("ovl-", "longproject"), ("-vis-", "app"),
              ("-dash", "app"), ("-pwa", "app"), ("-site", "app"), ("-game", "app"), ("-memo", "document"),
              ("-email", "document"), ("-letter", "document"), ("-doc", "document"), ("-translat", "document"),
              ("-stats", "stats"), ("-sql", "code"))
FAMILY_KIND = {"software": "code", "data": "stats", "knowledge": "document", "language": "document"}


def kind_of(task_id: str, family: str | None = None) -> str:
    """The kind of work, from the task id's prefix and words, then its family."""
    tid = "-" + task_id
    for word, kind in KIND_RULES:
        if word in tid:
            return kind
    return FAMILY_KIND.get(family or "", "code")


def run_task(task_id: str, root: Path = BRAIN) -> dict:
    """A whole-brain task (evals/tasks/<id>.json) in the shape B and C need."""
    p = Path(root) / "evals" / "tasks" / f"{task_id}.json"
    if not p.is_file():
        raise ScoreError(f"no task file {p}")
    t = json.loads(p.read_text(encoding="utf-8"))
    sessions = t.get("sessions") or [{"prompt": t["prompt"]}]
    prompts = [str(x.get("prompt", "")).split("How it is checked")[0].strip() for x in sessions]
    prompt = prompts[0] if len(prompts) == 1 else "\n\n".join(f"[Chat {i}] {q}" for i, q in enumerate(prompts, 1))
    kind = kind_of(task_id, t.get("family"))
    wide = "wide-build" if kind in ("app", "code", "longproject") else "wide-analysis"
    return {"id": task_id, "kind": kind, "prompt": prompt[:8000], "dir": None,
            "rubric_path": str(HERE / "rubrics" / f"{wide}.md"), "rubric_name": wide}


_REQ = re.compile(r"^\s*([\w][\w./-]*)\s*:\s*(ok|FAIL)\b\s*(.*)$")  # "R3: ok", "DONE.md: FAIL why"


def requirements(task_id: str, project: Path, root: Path = BRAIN) -> dict:
    """Re-run the task's hidden grader on the project; each requirement met or not.
    Returns {"reqs": {id: 0|1}, "why": {id: reason}, "last": last line, "error": str|None}."""
    sys.path.insert(0, str(root))
    from engine import evals as E
    try:
        task = E.load_tasks(Path(root) / "evals" / "tasks").get(task_id)
    except Exception as e:  # noqa: BLE001 - a broken task file must not stop the judging
        task, err = None, str(e)[:160]
    else:
        err = f"no task {task_id}"
    if not task or not task.get("grader"):
        return {"reqs": {}, "why": {}, "last": "", "error": err if not task else "task has no grader"}
    g = task["grader"]
    reqs, why = {}, {}
    if g["type"] == "checks":
        for i, chk in enumerate(g["checks"], 1):
            rid = f"C{i}-{chk['type']}"
            w = E.run_check(chk, Path(project))
            reqs[rid], why[rid] = (0, str(w)[:160]) if w else (1, "")
        return {"reqs": reqs, "why": why, "last": "", "error": None}
    import shlex
    with tempfile.TemporaryDirectory(prefix="q-grade-") as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(project, work, symlinks=True)
        E._write_files(work, g.get("files", []))
        argv = [sys.executable if a == "{python}" else a for a in shlex.split(g["command"])]
        try:
            proc = subprocess.run(argv, cwd=work, capture_output=True, text=True, timeout=E.GRADER_TIMEOUT)
        except (OSError, subprocess.TimeoutExpired) as e:
            return {"reqs": {}, "why": {}, "last": "", "error": str(e)[:200]}
    lines = (proc.stdout + "\n" + proc.stderr).splitlines()
    for ln in lines:
        m = _REQ.match(ln)
        if m and m.group(1) not in reqs:
            reqs[m.group(1)] = int(m.group(2) == "ok")
            why[m.group(1)] = m.group(3)[:160]
    tail = [ln for ln in lines if ln.strip()]
    return {"reqs": reqs, "why": why, "last": tail[-1][:200] if tail else "", "error": None}


def unpack(tarball: Path, dest: Path) -> Path:
    """Extract a saved output safely; returns its project folder."""
    import tarfile
    with tarfile.open(tarball, "r:gz") as tf:
        try:
            tf.extractall(dest, filter="data")
        except TypeError:  # Python before 3.12
            for m in tf.getmembers():
                if m.name.startswith("/") or ".." in Path(m.name).parts or m.issym() or m.islnk():
                    continue
                tf.extract(m, dest)
    proj = dest / "project"
    return proj if proj.is_dir() else dest


def a_from_row(row: dict) -> float | None:
    if row.get("req_total"):
        return round(100 * (row.get("req_met") or 0) / row["req_total"], 2)
    if row.get("passed") is not None and not row.get("infra_error"):
        return 100.0 * int(bool(row["passed"]))
    return None


def wall_minutes(row: dict) -> float | None:
    if row.get("wall_s") is not None:
        return round(row["wall_s"] / 60, 2)
    return row.get("minutes")


def judge_run(run: Path, n: int = 1, judge: str = "opus", effort: str = "high", ref: str = "plain",
              budget: float | None = None, tasks: list[str] | None = None, ask=None, root: Path = BRAIN,
              log=print, qpath: Path | None = None) -> list[dict]:
    run = Path(run)
    outdir = run.with_suffix(".out")
    qpath = Path(qpath) if qpath else run.with_suffix(".quality.jsonl")
    rows = [json.loads(ln) for ln in run.read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows = [r for r in rows if not r.get("infra_error") and not r.get("excluded") and (not tasks or r["task"] in tasks)]
    old = {}
    if qpath.is_file():
        for ln in qpath.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                q = json.loads(ln)
                old[(q["task"], q["arm"], q["trial"])] = q
    spent = [sum(q.get("judge_cost_usd") or 0 for q in old.values())]
    task_cache = {}

    def get_task(tid):
        if tid not in task_cache:
            task_cache[tid] = run_task(tid, root)
        return task_cache[tid]
    out = []
    for r in rows:
        key = (r["task"], r["arm"], r["trial"])
        q = old.get(key) or {"task": r["task"], "arm": r["arm"], "trial": r["trial"], "B": None, "b_criteria": None,
                             "b_reasons": None, "pairwise": {}, "judge_cost_usd": 0.0}
        q.update({"kind": get_task(r["task"])["kind"], "rubric": get_task(r["task"]).get("rubric_name"),
                  "A": a_from_row(r), "req_met": r.get("req_met"), "req_total": r.get("req_total"),
                  "wall_min": wall_minutes(r), "minutes": r.get("minutes"), "tokens": r.get("tokens"),
                  "tokens_detail": r.get("tokens_detail"), "cost_usd": r.get("cost_usd"), "turns": r.get("turns"),
                  "run": run.stem, "tarball": f"{r['task']}.{r['arm']}.{r['trial']}.tar.gz"})
        q["has_output"] = (outdir / q["tarball"]).is_file()
        out.append(q)

    def save():
        for q in out:
            pts = list((q.get("pairwise") or {}).values())
            q["pair_points"] = round(statistics.fmean(pts), 2) if pts else None
            q["quality"] = quality(q["A"], q["B"], q["pair_points"])
            q["quality_ab"] = quality_without_pair(q["A"], q["B"])
        qpath.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in out), encoding="utf-8")

    def room():
        return budget is None or spent[0] < budget
    with tempfile.TemporaryDirectory(prefix="q-run-") as tmp:
        tmp = Path(tmp)

        def folder(q):
            dest = tmp / f"{q['task']}.{q['arm']}.{q['trial']}"
            if not dest.exists():
                dest.mkdir()
                return unpack(outdir / q["tarball"], dest)
            return dest / "project" if (dest / "project").is_dir() else dest
        for q in out:
            if q.get("reqs") is None and q["has_output"]:
                g = requirements(q["task"], folder(q), root)
                q.update({"reqs": g["reqs"], "req_why": g["why"], "grader_last": g["last"], "grader_error": g["error"]})
                save()
                log(f"reqs {q['task']} {q['arm']} #{q['trial']}: {sum(g['reqs'].values())}/{len(g['reqs'])}"
                    f"{' (' + g['error'] + ')' if g['error'] else ''}")
        for q in out:
            if q["B"] is not None or not q["has_output"] or not room():
                continue
            b = B(get_task(q["task"]), folder(q), judge, effort, n, ask=ask, seed=q["trial"])
            spent[0] += b["cost_usd"]
            q.update({"B": b["mean"], "b_criteria": b["criteria"], "b_reasons": b["reasons"], "judge_n": n,
                      "judge": f"{judge} {effort}", "b_screenshot": b.get("screenshot"),
                      "judge_cost_usd": round((q.get("judge_cost_usd") or 0) + b["cost_usd"], 4)})
            save()
            log(f"B {q['task']} {q['arm']} #{q['trial']}: {b['mean']} (${b['cost_usd']:.2f})")
        by = {(q["task"], q["arm"], q["trial"]): q for q in out if q["has_output"]}
        for (tid, arm, trial), qa in sorted(by.items()):
            if arm != ref:
                continue
            for (t2, arm2, tr2), qb in sorted(by.items()):
                if t2 != tid or tr2 != trial or arm2 == ref or arm2 in qa["pairwise"] or not room():
                    continue
                v = C(get_task(tid), folder(qa), folder(qb), judge, effort, ask=ask)
                spent[0] += v["cost_usd"]
                qa["pairwise"][arm2], qb["pairwise"][ref] = v["points_a"], v["points_b"]
                for x in (qa, qb):
                    x["judge_cost_usd"] = round((x.get("judge_cost_usd") or 0) + v["cost_usd"] / 2, 4)
                qa.setdefault("pair_reasons", {})[arm2] = qb.setdefault("pair_reasons", {})[ref] = v["reasons"]
                save()
                winner = {"A": ref, "B": arm2}.get(v["winner"], "tie")
                log(f"C {tid} #{trial} {ref} vs {arm2}: {winner} (orders {v['order1']}, {v['order2']}; ${v['cost_usd']:.2f})")
    save()
    if budget is not None and not room():
        log(f"budget ${budget:g} reached: some items were not judged; run again to continue")
    return out


def run_table(qrows: list[dict]) -> list[str]:
    """Per kind and arm: quality (90% interval), A, B, pairwise win rate, wall minutes, tokens, cost."""
    lines = [f"{'kind':11} {'arm':6} {'n':>2} {'quality':>7} {'90% interval':>14} {'A+B':>5} {'A':>5} {'B':>4} "
             f"{'win':>5} {'wall min':>8} {'tokens':>9} {'cost $':>6}"]

    def mean(xs):
        xs = [x for x in xs if x is not None]
        return statistics.fmean(xs) if xs else None

    def med(xs):
        xs = [x for x in xs if x is not None]
        return statistics.median(xs) if xs else None

    def f(x, w, d=1):
        return f"{x:>{w}.{d}f}" if x is not None else f"{'-':>{w}}"
    for kind in sorted({q["kind"] for q in qrows}):
        for arm in sorted({q["arm"] for q in qrows if q["kind"] == kind}, key=lambda a: (a != "plain", a)):
            rs = [q for q in qrows if q["kind"] == kind and q["arm"] == arm]
            qs = [q["quality"] for q in rs if q.get("quality") is not None]
            ci = bootstrap_ci(qs)
            pts = [p for q in rs for p in (q.get("pairwise") or {}).values() if p != 50.0]
            win = f"{100 * sum(p == 100.0 for p in pts) / len(pts):>4.0f}%" if pts else f"{'-':>5}"
            lines.append(f"{kind:11} {arm:6} {len(rs):>2} {f(mean(qs), 7)} "
                         f"{(f'[{ci[0]:.1f}, {ci[1]:.1f}]' if ci else '-'):>14} {f(mean([q.get('quality_ab') for q in rs]), 5)} "
                         f"{f(mean([q['A'] for q in rs]), 5)} {f(mean([q['B'] for q in rs]), 4)} {win} "
                         f"{f(med([q['wall_min'] for q in rs]), 8)} {f(med([q['tokens'] for q in rs]), 9, 0)} "
                         f"{f(mean([q['cost_usd'] for q in rs]), 6, 2)}")
    lines.append(f"judge cost ${sum(q.get('judge_cost_usd') or 0 for q in qrows):.2f} · quality = 0.5 A + 0.3 x 10 B "
                 "+ 0.2 pairwise (needs a pair); A+B = the same without the pair, rescaled; win = share of decided pairs")
    return lines


def detail_table(qrows: list[dict]) -> dict:
    """Per task and arm: the mean of every rubric criterion, the share met of
    every requirement, the parts and the process numbers (JSON for a phone page)."""
    def mean(xs):
        xs = [x for x in xs if x is not None]
        return round(statistics.fmean(xs), 3) if xs else None
    out = {}
    for tid in sorted({q["task"] for q in qrows}):
        out[tid] = {}
        for arm in sorted({q["arm"] for q in qrows if q["task"] == tid}, key=lambda a: (a != "plain", a)):
            rs = [q for q in qrows if q["task"] == tid and q["arm"] == arm]
            crit = sorted({k for q in rs for k in (q.get("b_criteria") or {})})
            reqs = sorted({k for q in rs for k in (q.get("reqs") or {})}, key=lambda k: (len(k), k))
            td = {k: mean([(q.get("tokens_detail") or {}).get(k) for q in rs])
                  for k in ("in", "out", "cache_read", "cache_write")}
            out[tid][arm] = {
                "kind": rs[0].get("kind"), "trials": len(rs), "judge_n": sorted({q.get("judge_n") for q in rs if q.get("judge_n")}),
                "quality": mean([q.get("quality") for q in rs]), "quality_ab": mean([q.get("quality_ab") for q in rs]),
                "A": mean([q.get("A") for q in rs]), "B": mean([q.get("B") for q in rs]),
                "pair_points": mean([q.get("pair_points") for q in rs]),
                "criteria": {k: mean([(q.get("b_criteria") or {}).get(k) for q in rs]) for k in crit},
                "requirements": {k: mean([(q.get("reqs") or {}).get(k) for q in rs]) for k in reqs},
                "process": {"minutes": mean([q.get("minutes") for q in rs]), "wall_min": mean([q.get("wall_min") for q in rs]),
                            "tokens": mean([q.get("tokens") for q in rs]), "tokens_detail": td,
                            "cost_usd": mean([q.get("cost_usd") for q in rs]), "turns": mean([q.get("turns") for q in rs])},
                "judge_cost_usd": round(sum(q.get("judge_cost_usd") or 0 for q in rs), 4)}
    return out


def main_table(argv) -> int:
    ap = argparse.ArgumentParser(prog="score.py table", description="per task and arm, every criterion and requirement, as JSON")
    ap.add_argument("files", nargs="+", help="<run>.quality.jsonl files")
    a = ap.parse_args(argv)
    qrows = []
    for f in a.files:
        qrows += [json.loads(ln) for ln in Path(f).read_text(encoding="utf-8").splitlines() if ln.strip()]
    print(json.dumps(detail_table(qrows), indent=1, ensure_ascii=False))
    return 0


def main_judge(argv) -> int:
    ap = argparse.ArgumentParser(prog="score.py judge", description="B and C on a whole-brain run's saved outputs")
    ap.add_argument("run", help="evals/runs/<run>.jsonl (outputs in <run>.out/)")
    ap.add_argument("--n", type=int, default=1, help="rubric judge runs per output (default 1, recorded per row)")
    ap.add_argument("--out", help="quality file (default <run>.quality.jsonl)")
    ap.add_argument("--model", default="opus")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--ref", default="plain", help="the arm every other arm is paired with (default plain)")
    ap.add_argument("--tasks", help="comma-separated task ids (default all)")
    ap.add_argument("--budget", type=float, help="stop judging after this many dollars (resumable)")
    ap.add_argument("--table-only", action="store_true", help="print the table from <run>.quality.jsonl only")
    a = ap.parse_args(argv)
    run = Path(a.run)
    if not run.is_file():
        print(f"run file not found: {run}")
        return 1
    if a.table_only:
        qpath = Path(a.out) if a.out else run.with_suffix(".quality.jsonl")
        qrows = [json.loads(ln) for ln in qpath.read_text(encoding="utf-8").splitlines() if ln.strip()]
    else:
        try:
            qrows = judge_run(run, a.n, a.model, a.effort, a.ref, a.budget,
                              [t.strip() for t in a.tasks.split(",")] if a.tasks else None,
                              qpath=Path(a.out) if a.out else None)
        except ScoreError as e:
            print(e)
            return 1
    for line in run_table(qrows):
        print(line)
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv[:1] == ["judge"]:
        return main_judge(argv[1:])
    if argv[:1] == ["table"]:
        return main_table(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("part", choices=("A", "B", "C"))
    ap.add_argument("task")
    ap.add_argument("outputs", nargs="+")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--model", default="opus")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--base", default=str(HERE), help="folder holding the task folders (default evals/quality)")
    a = ap.parse_args(argv)
    try:
        task = find_task(a.task, Path(a.base))
        if a.part == "A":
            res = A(task, Path(a.outputs[0]))
        elif a.part == "B":
            res = B(task, Path(a.outputs[0]), a.model, a.effort, a.n)
        else:
            if len(a.outputs) != 2:
                raise ScoreError("C needs two output folders")
            res = C(task, Path(a.outputs[0]), Path(a.outputs[1]), a.model, a.effort)
    except ScoreError as e:
        print(e)
        return 1
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
