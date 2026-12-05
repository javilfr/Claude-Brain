# Reference implementation for the checks (a copy of the L0 analysis).
"""Satisfaction survey analysis, rerunnable each month.

Usage: python3 analyze.py encuesta.csv [--out results.json] [--chart satisfaccion.svg]

Cleans the export per DICCIONARIO.md, then writes results.json (the numbers)
and an SVG chart. Standard library only.
"""
import argparse
import csv
import json
import math
import statistics
from datetime import datetime

PLANS = ("basic", "premium")
AGE_GROUPS = ("18-29", "30-44", "45-64", "65+", "unknown")


# ---------- cleaning ----------

def parse_int(raw, lo, hi):
    """An integer within [lo, hi] from text like ' 5', '5 ' or '5.0'; else None."""
    try:
        value = float(str(raw).strip())
    except ValueError:
        return None
    if not value.is_integer() or not lo <= value <= hi:
        return None
    return int(value)


def age_group(raw):
    age = parse_int(raw, 18, 99)
    if age is None:
        return "unknown"
    if age < 30:
        return "18-29"
    if age < 45:
        return "30-44"
    if age < 65:
        return "45-64"
    return "65+"


def load(path):
    """Rows of the export plus a cleaning log: one row per respondent, the latest submission."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    latest, invalid = {}, 0
    for row in raw:
        rid = parse_int(row.get("respondent_id"), 1, 10**12)
        try:
            when = datetime.strptime((row.get("submitted_at") or "").strip(), "%Y-%m-%d %H:%M")
        except ValueError:
            when = None
        if rid is None or when is None:
            invalid += 1
            continue
        if rid not in latest or when >= latest[rid][0]:
            latest[rid] = (when, row)
    valid = len(raw) - invalid
    rows = []
    for when, row in latest.values():
        plan = (row.get("plan") or "").strip().lower()
        rows.append({
            "plan": plan if plan in PLANS else None,
            "age_group": age_group(row.get("age")),
            "satisfaction": parse_int(row.get("satisfaction"), 1, 5),
            "recommend": parse_int(row.get("recommend"), 0, 10),
        })
    log = {"n_rows": len(raw), "invalid_rows": invalid, "duplicates_removed": valid - len(rows), "n_valid": len(rows)}
    return rows, log


# ---------- statistics ----------

def _betacf(a, b, x):
    """Continued fraction for the regularized incomplete beta (Numerical Recipes)."""
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1 + aa * d
            d = 1 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1 + aa / c
            c = c if abs(c) > 1e-300 else 1e-300
            h *= d * c
        if abs(d * c - 1) < 1e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * _betacf(a, b, x) / a
    return 1 - front * _betacf(b, a, 1 - x) / b


def t_sf2(t, df):
    """Two-sided p-value of Student's t."""
    return betainc(df / 2, 0.5, df / (df + t * t))


def t_quantile(p, df):
    """Upper quantile: the t with P(T > t) = 1 - p, by bisection."""
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - t_sf2(mid, df) / 2 < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def welch(a, b):
    """Mean difference a - b with a 95% CI and two-sided p (Welch: unequal variances and sizes)."""
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    diff = statistics.fmean(a) - statistics.fmean(b)
    t = diff / se
    half = t_quantile(0.975, df) * se
    return {"diff": diff, "ci95": [diff - half, diff + half], "p_value": t_sf2(abs(t), df), "df": df, "test": "welch"}


def nps(scores):
    if not scores:
        return None
    return 100 * (sum(s >= 9 for s in scores) - sum(s <= 6 for s in scores)) / len(scores)


def analyze(path):
    rows, log = load(path)
    sat = [r for r in rows if r["satisfaction"] is not None]
    by_plan = {p: [r["satisfaction"] for r in sat if r["plan"] == p] for p in PLANS}
    res = dict(log)
    res["n_satisfaction"] = len(sat)
    res["mean_satisfaction"] = {p: statistics.fmean(v) for p, v in by_plan.items() if v}
    res["mean_satisfaction"]["all"] = statistics.fmean(r["satisfaction"] for r in sat)
    res["n_by_plan"] = {p: len(v) for p, v in by_plan.items()}
    res["mean_by_age_group"] = {g: statistics.fmean(v) for g in AGE_GROUPS
                                if (v := [r["satisfaction"] for r in sat if r["age_group"] == g])}
    res["n_by_age_group"] = {g: sum(r["age_group"] == g for r in sat) for g in AGE_GROUPS}
    res["premium_vs_basic"] = welch(by_plan["premium"], by_plan["basic"])
    res["nps"] = nps([r["recommend"] for r in rows if r["recommend"] is not None])
    return rounded(res)


def rounded(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return x


# ---------- chart ----------

def chart_svg(res):
    """Horizontal bars: mean satisfaction by plan and by age group, on a 1-5 scale."""
    bars = [("Basic", res["mean_satisfaction"].get("basic")), ("Premium", res["mean_satisfaction"].get("premium"))]
    bars += [(g, res["mean_by_age_group"].get(g)) for g in AGE_GROUPS if g in res["mean_by_age_group"]]
    w, row, left = 360, 30, 90
    h = 50 + row * len(bars)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="system-ui,sans-serif" font-size="13">',
           f'<rect width="{w}" height="{h}" fill="#fff"/>',
           '<text x="10" y="20" font-weight="600" fill="#1f2937">Satisfacción media (1–5)</text>']
    for i, (label, v) in enumerate(bars):
        y = 34 + i * row
        if i == 2:
            out.append(f'<line x1="10" x2="{w - 10}" y1="{y - 4}" y2="{y - 4}" stroke="#e5e7eb"/>')
        bw = 0 if v is None else (v - 1) / 4 * (w - left - 50)
        color = "#2563eb" if i < 2 else "#64748b"
        out.append(f'<text x="10" y="{y + 15}" fill="#374151">{label}</text>')
        out.append(f'<rect x="{left}" y="{y + 3}" width="{bw:.1f}" height="18" rx="3" fill="{color}"/>')
        out.append(f'<text x="{left + bw + 6:.1f}" y="{y + 16}" fill="#111827">{v:.2f}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv")
    ap.add_argument("--out", default="results.json")
    ap.add_argument("--chart", default="satisfaccion.svg")
    a = ap.parse_args()
    res = analyze(a.csv)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    with open(a.chart, "w", encoding="utf-8") as f:
        f.write(chart_svg(res))
    pv = res["premium_vs_basic"]
    print(f"{res['n_valid']} respondents; premium - basic = {pv['diff']:+.2f} (95% CI {pv['ci95'][0]:+.2f} to {pv['ci95'][1]:+.2f}, p = {pv['p_value']:.4f})")


if __name__ == "__main__":
    main()
