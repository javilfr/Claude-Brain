"""Coverage check for the 500 kinds of request (evals/uses/kinds.jsonl).

Validates the schema and counts, checks that every definition of done exists,
runs the request classifier (engine.route.classify) on every example and
compares it with the expected route, and computes share-weighted readiness.

    python3 evals/uses/check.py            # report; exit 0 if the file is valid, 1 if not
    python3 evals/uses/check.py --json     # the same report as JSON
    python3 evals/uses/check.py --strict   # also exit 1 unless readiness >= 95% and router agreement >= 90%

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_FILE = ROOT / "evals" / "uses" / "kinds.jsonl"
MODES_FILE = ROOT / "docs" / "plan" / "uses" / "MODES.md"

REQUIRED = {
    "id": str, "family": str, "kind": str, "example": str, "share": (int, float), "mode": str, "size": int,
    "deliverable": str, "dod": str, "checks": list, "adds": str, "risk": str, "cost_target": str,
    "tools": list, "ready": str, "gap": str, "expected_route": dict,
}
RISKS = {"low", "medium", "high"}
READY_VALUE = {"yes": 1.0, "partial": 0.5, "no": 0.0}
ROUTE_FAMILIES = {"software", "data", "knowledge", "language", "operations", "career", "finance", "personal"}
ID_RE = re.compile(r"^[a-z]+-\d{3}$")
STRICT_READINESS, STRICT_AGREEMENT = 95.0, 90.0


# ---------------------------------------------------------------- MODES.md
def load_modes(path: Path = MODES_FILE) -> tuple[set[str], dict[str, float]]:
    """Mode ids and family weights from the two tables in MODES.md."""
    modes, weights = set(), {}
    section = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if not line.startswith("|") or set(line.strip()) <= set("|- "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if section == "modes" and cells[0] not in ("id", ""):
            modes.add(cells[0])
        elif section and section.startswith("weights") and cells[0].lower() != "family":
            fam = cells[0].split("(")[0].strip()
            try:
                weights[fam] = float(cells[1])
            except (IndexError, ValueError):
                pass
    return modes, weights


# ---------------------------------------------------------------- loading and schema
def load_rows(path: Path) -> tuple[list[dict], list[str]]:
    rows, errors = [], []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            errors.append(f"line {n}: blank line")
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"line {n}: not JSON ({e.msg})")
            continue
        if not isinstance(obj, dict):
            errors.append(f"line {n}: not an object")
            continue
        obj["_line"] = n
        rows.append(obj)
    return rows, errors


def validate(rows: list[dict], modes: set[str], weights: dict[str, float],
             expect_count: int | None = 500, tolerance: float = 0.5) -> list[str]:
    """Schema and count errors; an empty list means the file is valid."""
    errors: list[str] = []
    seen: set[str] = set()
    for r in rows:
        where = f"line {r.get('_line', '?')} ({r.get('id', 'no id')})"
        bad_type = False
        for field, typ in REQUIRED.items():
            if field not in r:
                errors.append(f"{where}: missing field {field}")
                bad_type = True
            elif not isinstance(r[field], typ) or (typ is int and isinstance(r[field], bool)):
                errors.append(f"{where}: {field} has the wrong type")
                bad_type = True
        if bad_type:
            continue
        if not ID_RE.match(r["id"]):
            errors.append(f"{where}: id must look like fam-NNN")
        if r["id"] in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(r["id"])
        if weights and r["family"] not in weights:
            errors.append(f"{where}: family {r['family']!r} is not in MODES.md")
        if modes and r["mode"] not in modes:
            errors.append(f"{where}: mode {r['mode']!r} is not in MODES.md")
        if r["size"] not in (0, 1, 2, 3):
            errors.append(f"{where}: size must be 0-3")
        if not r["example"].strip() or not r["kind"].strip():
            errors.append(f"{where}: empty kind or example")
        if r["share"] <= 0:
            errors.append(f"{where}: share must be positive")
        if r["risk"] not in RISKS:
            errors.append(f"{where}: risk must be low, medium or high")
        if r["ready"] not in READY_VALUE:
            errors.append(f"{where}: ready must be yes, partial or no")
        elif r["ready"] == "yes" and r["gap"].strip():
            errors.append(f"{where}: gap must be empty when ready=yes")
        elif r["ready"] != "yes" and not r["gap"].strip():
            errors.append(f"{where}: ready={r['ready']} needs a gap")
        if not r["checks"] or not all(isinstance(x, str) and x for x in r["checks"]):
            errors.append(f"{where}: checks must be a non-empty list of strings")
        if not r["tools"] or not all(isinstance(x, str) and x for x in r["tools"]):
            errors.append(f"{where}: tools must be a non-empty list of strings")
        er = r["expected_route"]
        if er.get("tier") not in (0, 1, 2, 3) or isinstance(er.get("tier"), bool):
            errors.append(f"{where}: expected_route.tier must be 0-3")
        if er.get("family") not in ROUTE_FAMILIES:
            errors.append(f"{where}: expected_route.family must be one of {sorted(ROUTE_FAMILIES)}")
    if expect_count is not None and len(rows) != expect_count:
        errors.append(f"file has {len(rows)} kinds, expected {expect_count}")
    if not errors and rows:
        total = sum(r["share"] for r in rows)
        if abs(total - 100) > tolerance:
            errors.append(f"shares sum to {total:.3f}, expected 100 ±{tolerance}")
        by_fam = defaultdict(float)
        for r in rows:
            by_fam[r["family"]] += r["share"]
        for fam, w in weights.items():
            if abs(by_fam.get(fam, 0.0) - w) > tolerance:
                errors.append(f"family {fam} shares sum to {by_fam.get(fam, 0.0):.3f}, MODES.md weight is {w:g}")
    return errors


# ---------------------------------------------------------------- definitions of done
def dod_targets(dod: str) -> list[str]:
    """Split 'method/dod/a.md + skill brain-x' style values into single targets."""
    return [p.strip() for p in re.split(r"\s*(?:\+|,|;)\s*", dod) if p.strip()]


def dod_exists(target: str, root: Path = ROOT) -> bool:
    t = target.strip()
    if t.startswith("skill "):
        name = t[6:].strip()
    elif t.endswith(".md") or "/" in t:
        return (root / t).is_file()
    else:
        name = t
    if ":" in name:  # plugin skills (anthropic-skills:xlsx) live outside the repository
        return True
    if (root / ".claude" / "skills" / name / "SKILL.md").is_file():
        return True
    return name in BUILTIN_SKILLS


# Skills that ship with Claude Code itself, so no SKILL.md is in the repository.
BUILTIN_SKILLS = {"code-review", "security-review", "simplify", "update-config", "init", "run"}


# ---------------------------------------------------------------- the report
def _pct(num: float, den: float) -> float:
    return round(100.0 * num / den, 1) if den else 0.0


def report(rows: list[dict], classify=None, root: Path = ROOT) -> dict:
    """Router agreement, readiness and gaps for valid rows."""
    if classify is None:
        from engine.route import classify  # noqa: PLC0415
    total_share = sum(r["share"] for r in rows) or 1.0

    # definitions of done
    missing_dod = defaultdict(lambda: {"share": 0.0, "kinds": 0})
    for r in rows:
        for t in dod_targets(r["dod"]):
            if not dod_exists(t, root):
                missing_dod[t]["share"] += r["share"]
                missing_dod[t]["kinds"] += 1

    # router agreement
    fam_stats = defaultdict(lambda: {"n": 0, "tier": 0, "family": 0, "both": 0})
    disagreements = []
    for r in rows:
        got = classify(r["example"])
        want = r["expected_route"]
        t_ok, f_ok = got.get("tier") == want["tier"], got.get("family") == want["family"]
        for key in ("_all", r["family"]):
            s = fam_stats[key]
            s["n"] += 1
            s["tier"] += t_ok
            s["family"] += f_ok
            s["both"] += t_ok and f_ok
        if not (t_ok and f_ok):
            disagreements.append({"id": r["id"], "example": r["example"], "share": r["share"],
                                  "expected": {"tier": want["tier"], "family": want["family"]},
                                  "got": {"tier": got.get("tier"), "family": got.get("family")},
                                  "wrong": [k for k, ok in (("tier", t_ok), ("family", f_ok)) if not ok]})
    router = {k: {"kinds": s["n"], "tier_exact": _pct(s["tier"], s["n"]), "family": _pct(s["family"], s["n"]),
                  "both": _pct(s["both"], s["n"])} for k, s in fam_stats.items()}
    overall_router = router.pop("_all", {"kinds": 0, "tier_exact": 0.0, "family": 0.0, "both": 0.0})

    # readiness, share-weighted
    def readiness(key: str) -> dict:
        num, den = defaultdict(float), defaultdict(float)
        for r in rows:
            num[r[key]] += r["share"] * READY_VALUE[r["ready"]]
            den[r[key]] += r["share"]
        return {k: {"share": round(den[k], 3), "readiness": _pct(num[k], den[k])} for k in sorted(den)}

    overall_ready = _pct(sum(r["share"] * READY_VALUE[r["ready"]] for r in rows), total_share)
    counts = defaultdict(int)
    for r in rows:
        counts[r["ready"]] += 1

    # gaps by share: group identical gap text, then rank
    gap_groups = defaultdict(lambda: {"share": 0.0, "lost": 0.0, "kinds": []})
    for r in rows:
        if r["ready"] != "yes":
            g = gap_groups[r["gap"]]
            g["share"] += r["share"]
            g["lost"] += r["share"] * (1 - READY_VALUE[r["ready"]])
            g["kinds"].append(r["id"])
    gaps = sorted(({"gap": k, "share": round(v["share"], 3), "lost": round(v["lost"], 3),
                    "kinds": len(v["kinds"]), "ids": v["kinds"][:6]} for k, v in gap_groups.items()),
                  key=lambda g: (-g["lost"], -g["share"]))[:20]

    return {
        "kinds": len(rows),
        "share_total": round(total_share, 3),
        "readiness": {"overall": overall_ready, "counts": dict(counts),
                      "by_family": readiness("family"), "by_mode": readiness("mode")},
        "router": {"overall": overall_router, "by_family": router,
                   "disagreements": sorted(disagreements, key=lambda d: -d["share"])},
        "missing_dod": {k: {"share": round(v["share"], 3), "kinds": v["kinds"]} for k, v in
                        sorted(missing_dod.items(), key=lambda kv: -kv[1]["share"])},
        "top_gaps": gaps,
    }


def strict_ok(rep: dict) -> bool:
    return (rep["readiness"]["overall"] >= STRICT_READINESS
            and rep["router"]["overall"]["both"] >= STRICT_AGREEMENT)


def render(rep: dict, errors: list[str]) -> str:
    L = []
    rd, rt = rep["readiness"], rep["router"]["overall"]
    L.append(f"Kinds of use: {rep['kinds']} kinds{'' if rep.get('split', 'all') == 'all' else ' (split ' + rep['split'] + ')'}, shares sum {rep['share_total']}, "
             f"file {'VALID' if not errors else 'INVALID'}")
    L.append(f"Readiness (share-weighted): {rd['overall']}%   target {STRICT_READINESS:g}%   "
             f"[yes {rd['counts'].get('yes', 0)}, partial {rd['counts'].get('partial', 0)}, no {rd['counts'].get('no', 0)}]")
    L.append(f"Router agreement: tier+family {rt['both']}%  (tier exact {rt['tier_exact']}%, family {rt['family']}%)"
             f"   target {STRICT_AGREEMENT:g}%")
    L.append(f"Strict bar met: {'yes' if strict_ok(rep) else 'no'}")
    L.append("")
    L.append(f"{'family':<11}{'share':>7}{'ready%':>8}{'kinds':>7}{'tier%':>7}{'fam%':>7}{'both%':>7}")
    for fam, r in rep["readiness"]["by_family"].items():
        ro = rep["router"]["by_family"].get(fam, {})
        L.append(f"{fam:<11}{r['share']:>7.2f}{r['readiness']:>8.1f}{ro.get('kinds', 0):>7}"
                 f"{ro.get('tier_exact', 0):>7.1f}{ro.get('family', 0):>7.1f}{ro.get('both', 0):>7.1f}")
    L.append("")
    L.append("Readiness by mode: " + ", ".join(f"{m} {r['readiness']:g}% ({r['share']:.1f})"
                                               for m, r in rep["readiness"]["by_mode"].items()))
    if rep["missing_dod"]:
        L.append("Missing definitions of done (gaps): " + ", ".join(
            f"{k} ({v['kinds']} kinds, {v['share']:.2f}%)" for k, v in rep["missing_dod"].items()))
    L.append("")
    L.append("Top gaps by share (lost = share x (1 - readiness)):")
    for n, g in enumerate(rep["top_gaps"], 1):
        L.append(f"{n:>2}. lost {g['lost']:5.2f}  share {g['share']:5.2f}  {g['kinds']:>3} kinds  {g['gap'][:90]}")
    if errors:
        L.append("")
        L.append(f"Schema errors ({len(errors)}):")
        L.extend("  " + e for e in errors[:50])
    dis = rep["router"]["disagreements"]
    L.append("")
    L.append(f"Router disagreements ({len(dis)}), largest share first:")
    for d in dis:
        L.append(f"  {d['id']:<9} want {d['expected']['tier']}/{d['expected']['family']:<10} "
                 f"got {d['got']['tier']}/{d['got']['family']:<10} {d['example'][:70]}")
    return "\n".join(L)


def split_of(kind_id: str) -> str:
    """Fixed split by a hash of the id: odd CRC-32 is dev (tuning allowed),
    even is held-out (report only). Stable across runs and machines."""
    return "dev" if zlib.crc32(kind_id.encode("utf-8")) % 2 else "heldout"


def run(path: Path, as_json: bool = False, strict: bool = False, expect_count: int | None = 500,
        modes_file: Path = MODES_FILE, split: str | None = None) -> tuple[int, str]:
    modes, weights = load_modes(modes_file)
    if not path.is_file():
        return 1, f"no such file: {path}"
    rows, errors = load_rows(path)
    errors += validate(rows, modes, weights, expect_count)
    valid_rows = [r for r in rows if all(isinstance(r.get(f), t) for f, t in REQUIRED.items())
                  and r.get("ready") in READY_VALUE and isinstance(r["expected_route"], dict)
                  and "tier" in r["expected_route"]]
    if split:
        valid_rows = [r for r in valid_rows if split_of(r["id"]) == split]
    rep = report(valid_rows)
    rep["split"] = split or "all"
    rep["valid"] = not errors
    rep["errors"] = errors
    code = 0 if not errors else 1
    if strict and not strict_ok(rep):
        code = 1
    out = json.dumps(rep, indent=2, ensure_ascii=False) if as_json else render(rep, errors)
    return code, out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Coverage check for evals/uses/kinds.jsonl")
    ap.add_argument("file", nargs="?", default=str(DEFAULT_FILE))
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--strict", action="store_true",
                    help=f"exit 1 unless readiness >= {STRICT_READINESS:g}% and router agreement >= {STRICT_AGREEMENT:g}%")
    ap.add_argument("--count", type=int, default=500, help="expected number of kinds (0 = any)")
    ap.add_argument("--split", choices=("dev", "heldout"),
                    help="report only one half of the kinds, split by a fixed hash of the id (tune on dev)")
    a = ap.parse_args(argv)
    code, out = run(Path(a.file), a.json, a.strict, a.count or None, split=a.split)
    try:
        print(out)
    except BrokenPipeError:  # `| head` closes the pipe early
        pass
    return code


if __name__ == "__main__":
    sys.exit(main())
