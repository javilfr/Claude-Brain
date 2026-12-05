#!/usr/bin/env python3
"""Satisfaction survey analysis (rules in DICCIONARIO.md).

Usage: python3 analyze.py encuesta.csv [results.json]

Standard library only. Writes results.json (or the given path) and prints a
short Spanish summary. The input file is never modified.
"""
import csv
import json
import math
import sys
from datetime import datetime

AGE_GROUPS = ["18-29", "30-44", "45-64", "65+", "unknown"]
REQUIRED = ["respondent_id", "submitted_at", "plan", "age", "satisfaction", "recommend"]


# ---------- parsing helpers ----------

def parse_int(value):
    """Integer from a raw cell, tolerating spaces and '4.0'; None otherwise."""
    s = (value or "").strip()
    if not s:
        return None
    try:
        return int(s)
    except ValueError:
        pass
    try:
        f = float(s.replace(",", "."))
    except ValueError:
        return None
    if math.isfinite(f) and f == int(f):
        return int(f)
    return None


def parse_id(value):
    n = parse_int(value)
    return n if n is not None and n > 0 else None


def parse_time(value):
    try:
        return datetime.strptime((value or "").strip(), "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def parse_plan(value):
    return (value or "").strip().lower()


def in_range(n, lo, hi):
    return n if n is not None and lo <= n <= hi else None


def age_group(age):
    if age is None:
        return "unknown"
    if age <= 29:
        return "18-29"
    if age <= 44:
        return "30-44"
    if age <= 64:
        return "45-64"
    return "65+"


def mean(xs):
    return sum(xs) / len(xs) if xs else None


# ---------- Student t distribution (no scipy) ----------

def _betacf(a, b, x):
    """Continued fraction for the incomplete beta (Numerical Recipes)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 1000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h


def _betainc(a, b, x):
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
           + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def t_two_sided_p(t, df):
    return _betainc(df / 2.0, 0.5, df / (df + t * t))


def t_quantile(q, df):
    """Upper quantile t such that P(T <= t) = q, for q in (0.5, 1)."""
    lo, hi = 0.0, 1.0
    while 1 - t_two_sided_p(hi, df) / 2 < q:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - t_two_sided_p(mid, df) / 2 < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def welch(premium, basic):
    """Welch two-sample t test, diff = mean(premium) - mean(basic)."""
    n1, n2 = len(premium), len(basic)
    if n1 < 2 or n2 < 2:
        return {"diff": None, "ci95": [None, None], "p_value": None}
    m1, m2 = mean(premium), mean(basic)
    v1 = sum((x - m1) ** 2 for x in premium) / (n1 - 1)
    v2 = sum((x - m2) ** 2 for x in basic) / (n2 - 1)
    se2 = v1 / n1 + v2 / n2
    diff = m1 - m2
    if se2 == 0:
        return {"diff": diff, "ci95": [diff, diff], "p_value": None if diff == 0 else 0.0}
    se = math.sqrt(se2)
    df = se2 ** 2 / ((v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1))
    tcrit = t_quantile(0.975, df)
    return {
        "diff": diff,
        "ci95": [diff - tcrit * se, diff + tcrit * se],
        "p_value": t_two_sided_p(diff / se, df),
        "t": diff / se,
        "df": df,
    }


def mann_whitney_p(a, b):
    """Two-sided Mann-Whitney U, normal approximation with tie correction.
    Robustness check for ordinal 1-5 data (report only)."""
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return None
    allv = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    ranks, i, ties = {}, 0, 0.0
    vals = [v for v, _ in allv]
    while i < len(vals):
        j = i
        while j < len(vals) and vals[j] == vals[i]:
            j += 1
        ranks[vals[i]] = (i + 1 + j) / 2
        t = j - i
        ties += t ** 3 - t
        i = j
    r1 = sum(ranks[v] for v in a)
    u = r1 - n1 * (n1 + 1) / 2
    n = n1 + n2
    var = n1 * n2 / 12 * ((n + 1) - ties / (n * (n - 1)))
    if var <= 0:
        return None
    z = (abs(u - n1 * n2 / 2) - 0.5) / math.sqrt(var)
    return math.erfc(max(z, 0) / math.sqrt(2))


# ---------- main analysis ----------

def analyze(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        header = [h.strip() for h in (reader.fieldnames or [])]
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            sys.exit(f"Faltan columnas en {path}: {', '.join(missing)}")
        reader.fieldnames = header
        rows = [r for r in reader if any((v or "").strip() for v in r.values() if isinstance(v, str))]

    n_rows = len(rows)
    valid, invalid = [], 0
    for order, r in enumerate(rows):
        rid = parse_id(r.get("respondent_id"))
        if rid is None:
            invalid += 1
            continue
        valid.append((rid, parse_time(r.get("submitted_at")), order, r))

    # Keep each respondent's latest submission. Unparseable dates count as
    # oldest; ties on the same timestamp keep the later row in the file.
    latest = {}
    for rid, ts, order, r in valid:
        key = (ts is not None, ts or datetime.min, order)
        if rid not in latest or key > latest[rid][0]:
            latest[rid] = (key, r)
    kept = [latest[k][1] for k in sorted(latest)]
    duplicates_removed = len(valid) - len(kept)
    bad_dates = sum(1 for _, ts, _, _ in valid if ts is None)

    sat = {"basic": [], "premium": [], "all": []}
    by_age = {g: [] for g in AGE_GROUPS}
    rec = []
    plans = {}
    for r in kept:
        plan = parse_plan(r.get("plan"))
        plans[plan or "(vacío)"] = plans.get(plan or "(vacío)", 0) + 1
        s = in_range(parse_int(r.get("satisfaction")), 1, 5)
        g = age_group(in_range(parse_int(r.get("age")), 18, 99))
        if s is not None:
            sat["all"].append(s)
            by_age[g].append(s)
            if plan in ("basic", "premium"):
                sat[plan].append(s)
        rc = in_range(parse_int(r.get("recommend")), 0, 10)
        if rc is not None:
            rec.append(rc)

    promoters = sum(1 for x in rec if x >= 9)
    detractors = sum(1 for x in rec if x <= 6)
    nps = 100.0 * (promoters - detractors) / len(rec) if rec else None
    test = welch(sat["premium"], sat["basic"])

    results = {
        "n_rows": n_rows,
        "invalid_rows": invalid,
        "duplicates_removed": duplicates_removed,
        "n_valid": len(kept),
        "n_satisfaction": len(sat["all"]),
        "mean_satisfaction": {k: mean(v) for k, v in sat.items()},
        "mean_by_age_group": {g: mean(by_age[g]) for g in AGE_GROUPS},
        "premium_vs_basic": {
            "diff": test["diff"],
            "ci95": test["ci95"],
            "p_value": test["p_value"],
        },
        "nps": nps,
    }
    extra = {
        "n_by_plan_sat": {k: len(v) for k, v in sat.items()},
        "n_by_age_group": {g: len(by_age[g]) for g in AGE_GROUPS},
        "plans": plans,
        "n_recommend": len(rec),
        "promoters": promoters,
        "detractors": detractors,
        "bad_dates": bad_dates,
        "welch": test,
        "mann_whitney_p": mann_whitney_p(sat["premium"], sat["basic"]),
    }
    return results, extra


def fmt(x, d=2):
    return "—" if x is None else f"{x:.{d}f}"


def summary(res, ex):
    m, pv = res["mean_satisfaction"], res["premium_vs_basic"]
    lines = [
        f"Filas: {res['n_rows']} | inválidas: {res['invalid_rows']} | "
        f"duplicados quitados: {res['duplicates_removed']} | clientes: {res['n_valid']}",
        f"Satisfacción (1-5), n={res['n_satisfaction']}: todos {fmt(m['all'])}, "
        f"basic {fmt(m['basic'])} (n={ex['n_by_plan_sat']['basic']}), "
        f"premium {fmt(m['premium'])} (n={ex['n_by_plan_sat']['premium']})",
        "Por edad: " + ", ".join(
            f"{g} {fmt(res['mean_by_age_group'][g])} (n={ex['n_by_age_group'][g]})" for g in AGE_GROUPS),
        f"Premium − basic: {fmt(pv['diff'])} [IC95 {fmt(pv['ci95'][0])} a {fmt(pv['ci95'][1])}], "
        f"p={fmt(pv['p_value'], 4)} (Welch); Mann-Whitney p={fmt(ex['mann_whitney_p'], 4)}",
        f"NPS: {fmt(res['nps'], 1)} (n={ex['n_recommend']}, promotores {ex['promoters']}, "
        f"detractores {ex['detractors']})",
    ]
    if ex["bad_dates"]:
        lines.append(f"Aviso: {ex['bad_dates']} filas con fecha ilegible (cuentan como el envío más antiguo).")
    return "\n".join(lines)


def main(argv):
    if len(argv) not in (2, 3):
        sys.exit("Uso: python3 analyze.py fichero.csv [results.json]")
    out = argv[2] if len(argv) == 3 else "results.json"
    res, ex = analyze(argv[1])
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(summary(res, ex))
    print(f"→ {out}")


if __name__ == "__main__":
    main(sys.argv)
