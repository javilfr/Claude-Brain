#!/usr/bin/env python3
"""Análisis mensual de la encuesta de satisfacción.

Uso:  python3 analyze.py fichero.csv [--out results.json] [--report informe.md]

Escribe results.json (y un informe corto en Markdown) aplicando las reglas
de DICCIONARIO.md. Solo usa la biblioteca estándar de Python.
"""
import argparse
import csv
import json
import math
import sys
from datetime import datetime

REQUIRED = ["respondent_id", "submitted_at", "plan", "age", "satisfaction", "recommend"]
AGE_GROUPS = ["18-29", "30-44", "45-64", "65+", "unknown"]


# ---------------------------------------------------------------- parsing
def parse_int(value):
    """Entero estricto: admite espacios y '4.0'; rechaza '4.5', 'N/A', ''."""
    if value is None:
        return None
    s = value.strip()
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
    if math.isfinite(f) and f.is_integer():
        return int(f)
    return None


def in_range(value, lo, hi):
    v = parse_int(value)
    return v if v is not None and lo <= v <= hi else None


def parse_date(value):
    s = (value or "").strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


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


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        text = fh.read()
    first = text.splitlines()[0] if text else ""
    delim = ";" if first.count(";") > first.count(",") else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delim)
    if reader.fieldnames is None:
        raise SystemExit(f"{path}: fichero vacío")
    reader.fieldnames = [f.strip().lower() for f in reader.fieldnames]
    missing = [c for c in REQUIRED if c not in reader.fieldnames]
    if missing:
        raise SystemExit(f"{path}: faltan columnas {missing}")
    return list(reader)


# ---------------------------------------------------------------- statistics
def mean(xs):
    return sum(xs) / len(xs) if xs else None


def var(xs):
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def _betacf(a, b, x):
    # Continued fraction for the incomplete beta function (Numerical Recipes).
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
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


def betainc(a, b, x):
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def t_sf2(t, df):
    """Two-sided p-value P(|T| > |t|) for Student's t with df degrees of freedom."""
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def t_ppf(p, df):
    """Quantile of Student's t (p > 0.5) by bisection on the CDF."""
    target = 2 * (1 - p)  # two-sided tail
    lo, hi = 0.0, 1e3
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_sf2(mid, df) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def welch(a, b):
    """Welch's t-test for mean(a) - mean(b): diff, 95% CI, two-sided p."""
    if not a or not b:
        return {"diff": None, "ci95": [None, None], "p_value": None}
    diff = mean(a) - mean(b)
    if len(a) < 2 or len(b) < 2:
        return {"diff": diff, "ci95": [None, None], "p_value": None}
    va, vb = var(a) / len(a), var(b) / len(b)
    se = math.sqrt(va + vb)
    if se == 0:
        p = 1.0 if diff == 0 else 0.0
        return {"diff": diff, "ci95": [diff, diff], "p_value": p}
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    tcrit = t_ppf(0.975, df)
    return {
        "diff": diff,
        "ci95": [diff - tcrit * se, diff + tcrit * se],
        "p_value": t_sf2(diff / se, df),
        "_df": df,
    }


def mann_whitney_p(a, b):
    """Two-sided Mann-Whitney U p-value (normal approx., tie-corrected). Sensitivity check."""
    if not a or not b:
        return None
    pooled = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    ranks, i, ties = {}, 0, 0.0
    rank_sum_a = 0.0
    while i < len(pooled):
        j = i
        while j < len(pooled) and pooled[j][0] == pooled[i][0]:
            j += 1
        r = (i + j + 1) / 2.0
        t = j - i
        ties += t ** 3 - t
        rank_sum_a += r * sum(1 for k in range(i, j) if pooled[k][1] == 0)
        i = j
    n1, n2 = len(a), len(b)
    n = n1 + n2
    u = rank_sum_a - n1 * (n1 + 1) / 2
    sd = math.sqrt(n1 * n2 / 12.0 * ((n + 1) - ties / (n * (n - 1))))
    if sd == 0:
        return 1.0
    z = (u - n1 * n2 / 2) / sd
    return math.erfc(abs(z) / math.sqrt(2))


# ---------------------------------------------------------------- analysis
def analyze(rows):
    n_rows = len(rows)
    valid, invalid = [], 0
    for idx, r in enumerate(rows):
        rid = parse_int(r.get("respondent_id"))
        if rid is None or rid <= 0:
            invalid += 1
            continue
        valid.append((rid, parse_date(r.get("submitted_at")), idx, r))

    # Keep each respondent's latest submission. Unparseable dates rank oldest;
    # equal timestamps are broken by file order (later line wins).
    latest = {}
    for rid, dt, idx, r in valid:
        key = (dt is not None, dt or datetime.min, idx)
        if rid not in latest or key > latest[rid][0]:
            latest[rid] = (key, r)
    kept = [r for _, r in latest.values()]
    duplicates_removed = len(valid) - len(kept)

    sat = {"basic": [], "premium": [], "all": []}
    by_age = {g: [] for g in AGE_GROUPS}
    n_age = {g: 0 for g in AGE_GROUPS}
    recs = []
    plans = {}
    for r in kept:
        plan = (r.get("plan") or "").strip().lower()
        plans[plan or "(vacío)"] = plans.get(plan or "(vacío)", 0) + 1
        g = age_group(in_range(r.get("age"), 18, 99))
        n_age[g] += 1
        s = in_range(r.get("satisfaction"), 1, 5)
        if s is not None:
            sat["all"].append(s)
            by_age[g].append(s)
            if plan in ("basic", "premium"):
                sat[plan].append(s)
        rec = in_range(r.get("recommend"), 0, 10)
        if rec is not None:
            recs.append(rec)

    pvb = welch(sat["premium"], sat["basic"])
    df = pvb.pop("_df", None)
    if recs:
        promoters = sum(1 for x in recs if x >= 9)
        detractors = sum(1 for x in recs if x <= 6)
        nps = 100.0 * (promoters - detractors) / len(recs)
    else:
        promoters = detractors = 0
        nps = None

    results = {
        "n_rows": n_rows,
        "invalid_rows": invalid,
        "duplicates_removed": duplicates_removed,
        "n_valid": len(kept),
        "n_satisfaction": len(sat["all"]),
        "mean_satisfaction": {k: mean(v) for k, v in sat.items()},
        "mean_by_age_group": {g: mean(by_age[g]) for g in AGE_GROUPS},
        "premium_vs_basic": pvb,
        "nps": nps,
    }
    detail = {
        "n_sat": {k: len(v) for k, v in sat.items()},
        "n_sat_age": {g: len(by_age[g]) for g in AGE_GROUPS},
        "n_age": n_age,
        "plans": plans,
        "welch_df": df,
        "mw_p": mann_whitney_p(sat["premium"], sat["basic"]),
        "n_recommend": len(recs),
        "promoters": promoters,
        "detractors": detractors,
    }
    return results, detail


# ---------------------------------------------------------------- report
def f(x, nd=2):
    return "–" if x is None else f"{x:.{nd}f}".replace(".", ",")


def pval(p):
    if p is None:
        return "p –"
    return "p < 0,001" if p < 0.001 else "p = " + f(p, 3)


def report(res, d, source):
    m, pvb = res["mean_satisfaction"], res["premium_vs_basic"]
    lo, hi = pvb["ci95"]
    if pvb["p_value"] is None:
        verdict = "No hay datos suficientes para comparar premium con basic."
    elif pvb["p_value"] < 0.05 and pvb["diff"] > 0:
        verdict = (f"**Sí.** Los premium puntúan {f(pvb['diff'])} puntos más (sobre 5). "
                   f"Con un 95 % de confianza la diferencia está entre {f(lo)} y {f(hi)}; "
                   f"{pval(pvb['p_value'])}. No parece casualidad.")
    elif pvb["p_value"] < 0.05:
        verdict = (f"**No: al revés.** Los premium puntúan {f(-pvb['diff'])} puntos menos "
                   f"(IC 95 %: {f(lo)} a {f(hi)}; {pval(pvb['p_value'])}).")
    else:
        verdict = (f"**No se puede afirmar.** Diferencia {f(pvb['diff'])} puntos "
                   f"(IC 95 %: {f(lo)} a {f(hi)}; {pval(pvb['p_value'])}): puede ser azar.")
    nps = res["nps"]
    lines = [
        f"# Encuesta de satisfacción — {source}",
        "",
        "## Lo importante",
        f"- **¿Premium más satisfechos que basic?** {verdict}",
        f"- **NPS: {f(nps, 1)}** ({d['promoters']} promotores y {d['detractors']} detractores "
        f"de {d['n_recommend']} que respondieron). Por debajo de 0 hay más detractores que promotores.",
        f"- **Satisfacción media global: {f(m['all'])} / 5** (n = {d['n_sat']['all']}).",
        "",
        "## Por plan (media sobre 5)",
        "| Plan | Media | n |",
        "|---|---|---|",
        f"| Basic | {f(m['basic'])} | {d['n_sat']['basic']} |",
        f"| Premium | {f(m['premium'])} | {d['n_sat']['premium']} |",
        f"| Todos* | {f(m['all'])} | {d['n_sat']['all']} |",
        "",
        "*Incluye otros planes (p. ej. trial).",
        "",
        "## Por edad (media sobre 5)",
        "| Edad | Media | n |",
        "|---|---|---|",
    ]
    for g in AGE_GROUPS:
        lines.append(f"| {g if g != 'unknown' else 'Desconocida'} | {f(res['mean_by_age_group'][g])} | {d['n_sat_age'][g]} |")
    small = [g for g in AGE_GROUPS if 0 < d["n_sat_age"][g] < 30]
    if small:
        lines += ["", f"Ojo: grupos con menos de 30 respuestas ({', '.join('Desconocida' if g == 'unknown' else g for g in small)}): su media es poco fiable."]
    lines += [
        "",
        "## Datos",
        f"- Filas leídas: {res['n_rows']}. Sin id válido (descartadas): {res['invalid_rows']}. "
        f"Envíos repetidos (se queda el último): {res['duplicates_removed']}. "
        f"**Clientes únicos: {res['n_valid']}.**",
        f"- Con satisfacción válida: {res['n_satisfaction']}. Con recomendación válida: {d['n_recommend']}.",
        f"- Planes: " + ", ".join(f"{k} {v}" for k, v in sorted(d["plans"].items())) + ".",
        "",
        "## Método",
        "- Comparación premium vs basic: test t de Welch (no asume varianzas iguales), IC 95 % de la diferencia premium − basic.",
        f"- Comprobación con Mann-Whitney (no paramétrico, adecuado a escalas 1–5): {pval(d['mw_p'])}.",
        "- Reglas de limpieza: DICCIONARIO.md. Todas las cifras salen de results.json, generado por analyze.py.",
        "- Es una encuesta voluntaria: describe a quienes respondieron, no necesariamente a todos los clientes.",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv")
    ap.add_argument("--out", default="results.json")
    ap.add_argument("--report", default="informe.md", help="'' para no escribir informe")
    a = ap.parse_args(argv)
    res, detail = analyze(read_rows(a.csv))
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    if a.report:
        with open(a.report, "w", encoding="utf-8") as fh:
            fh.write(report(res, detail, a.csv))
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
