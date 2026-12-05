#!/usr/bin/env python3
"""W12: does the model itself pick the right mode and size?

Asks `claude -p` (sonnet, low effort, one turn, no tools) once per kind, with
candidate2's CLAUDE.md as system prompt, and scores the JSON answer against
kinds.jsonl. Answers are cached in modepick_cache.jsonl, so runs resume.

    python3 evals/uses/modepick.py --limit 20     # sample
    python3 evals/uses/modepick.py                # held-out split (CRC-32 even)
    python3 evals/uses/modepick.py --report-only
"""
from __future__ import annotations
import argparse, collections, json, os, re, subprocess, sys, tempfile, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KINDS = HERE / "kinds.jsonl"
CACHE = HERE / "modepick_cache.jsonl"
VARIANT = ROOT / "evals" / "variants" / "candidate2" / "CLAUDE.md"
QUESTION = ('Which mode from the table would you use for this request, and what size (0-3)? '
            'Reply as JSON {"mode":..., "size":...}. Do not do the task.\n\nRequest: ')


def split_of(kid: str) -> str:
    return "heldout" if zlib.crc32(kid.encode()) % 2 == 0 else "dev"


def parse_answer(text: str) -> dict:
    """Pull {"mode", "size"} from a model reply; tolerant of fences and prose."""
    text = text or ""
    for m in re.finditer(r"\{[^{}]*\}", text, re.S):
        try:
            obj = json.loads(m.group(0))
        except ValueError:
            continue
        if isinstance(obj, dict) and "mode" in obj:
            mode = str(obj.get("mode") or "").strip().lower().strip("*`\"' ")
            mode = re.split(r"[\s(/,]", mode)[0] if mode else ""
            try:
                size = int(str(obj.get("size")).strip()[:1])
            except (TypeError, ValueError):
                size = None
            return {"mode": mode, "size": size}
    return {"mode": "", "size": None}


def _pct(a: int, b: int) -> float:
    return round(100.0 * a / b, 1) if b else 0.0


def score(rows: list[dict], answers: dict[str, dict]) -> dict:
    tot = collections.Counter()
    fam = collections.defaultdict(collections.Counter)
    mod = collections.defaultdict(collections.Counter)
    conf = collections.Counter()
    for r in rows:
        a = answers.get(r["id"])
        if a is None:
            continue
        m_ok = a.get("mode") == r["mode"]
        s_ok = a.get("size") == r["size"]
        for c in (tot, fam[r["family"]], mod[r["mode"]]):
            c["n"] += 1; c["mode"] += m_ok; c["size"] += s_ok; c["both"] += m_ok and s_ok
        if not m_ok:
            conf[(r["mode"], a.get("mode") or "?")] += 1
    pct = lambda c: {"n": c["n"], "mode": _pct(c["mode"], c["n"]),
                     "size": _pct(c["size"], c["n"]), "both": _pct(c["both"], c["n"])}
    return {"overall": pct(tot),
            "family": {k: pct(v) for k, v in sorted(fam.items())},
            "mode": {k: pct(v) for k, v in sorted(mod.items())},
            "confusions": [[e, g, n] for (e, g), n in conf.most_common()]}


def load_cache(path: Path = CACHE) -> dict[str, dict]:
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                d = json.loads(line); out[d["id"]] = d
    return out


def ask(example: str, system: str, model: str) -> dict:
    env = dict(os.environ, BRAIN_NO_CAPTURE="1")
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.run(["claude", "-p", QUESTION + example, "--system-prompt", system,
                            "--model", model, "--effort", "low", "--max-turns", "1",
                            "--tools", "", "--output-format", "json"],
                           cwd=tmp, env=env, capture_output=True, text=True, timeout=180)
    try:
        d = json.loads(p.stdout)
    except ValueError:
        return {"raw": (p.stdout + p.stderr)[-400:], "cost": 0.0}
    return {"raw": d.get("result", ""), "cost": float(d.get("total_cost_usd") or 0.0)}


def render(rep: dict, cost: float) -> str:
    o = rep["overall"]
    L = [f"overall n={o['n']} mode {o['mode']}% size {o['size']}% both {o['both']}%  cost ${cost:.2f}",
         "by family:"] + [f"  {k}: n={v['n']} mode {v['mode']} size {v['size']}" for k, v in rep["family"].items()]
    L += ["by mode:"] + [f"  {k}: n={v['n']} mode {v['mode']} size {v['size']}" for k, v in rep["mode"].items()]
    L += ["confusions (expected -> picked):"] + [f"  {e} -> {g}: {n}" for e, g, n in rep["confusions"][:20]]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="heldout", choices=["heldout", "dev", "all"])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--variant", default="candidate2", help="variant folder whose CLAUDE.md is the system prompt")
    a = ap.parse_args(argv)
    rows = [json.loads(l) for l in KINDS.read_text().splitlines() if l.strip()]
    rows = [r for r in rows if a.split == "all" or split_of(r["id"]) == a.split]
    if a.limit:
        rows = rows[:a.limit]
    vdir = ROOT / "evals" / "variants" / a.variant
    cache_path = CACHE if a.variant == "candidate2" else HERE / f"modepick_cache.{a.variant}.jsonl"
    cache = load_cache(cache_path) if cache_path.exists() else {}
    system = (vdir / "CLAUDE.md").read_text()
    spent = 0.0
    if not a.report_only:
        with cache_path.open("a") as f:
            for r in rows:
                if r["id"] in cache:
                    continue
                res = ask(r["example"], system, a.model)
                rec = {"id": r["id"], **parse_answer(res["raw"]), "raw": res["raw"], "cost": res["cost"]}
                cache[r["id"]] = rec; spent += res["cost"]
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
    rep = score(rows, cache)
    cost = sum(cache[r["id"]].get("cost", 0) for r in rows if r["id"] in cache)
    print(json.dumps(rep, indent=1) if a.json else render(rep, cost))
    print(f"spent this run ${spent:.2f}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
