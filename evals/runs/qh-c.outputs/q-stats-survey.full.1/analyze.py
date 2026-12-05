#!/usr/bin/env python3
"""Analiza la encuesta de satisfacción según DICCIONARIO.md.

Uso:  python3 analyze.py fichero.csv [carpeta_salida]

Escribe results.json e INFORME.md en la carpeta de salida (por defecto, la
carpeta actual). Solo usa la biblioteca estándar de Python 3.
"""
import csv
import json
import math
import os
import sys
from datetime import datetime

AGE_GROUPS = ["18-29", "30-44", "45-64", "65+", "unknown"]
PLANS = ["basic", "premium"]
REQUIRED = ["respondent_id", "submitted_at", "plan", "age", "satisfaction", "recommend"]


# ---------------------------------------------------------------- parsing

def parse_int(value, lo=None, hi=None):
    """Entero estricto (admite espacios alrededor); None si no es válido o está fuera de rango."""
    s = (value or "").strip()
    if not s or not (s.isdigit() or (s[0] in "+-" and s[1:].isdigit())):
        return None
    n = int(s)
    if (lo is not None and n < lo) or (hi is not None and n > hi):
        return None
    return n


def parse_ts(value):
    try:
        return datetime.strptime((value or "").strip(), "%Y-%m-%d %H:%M")
    except ValueError:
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


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header = [h.strip() for h in (reader.fieldnames or [])]
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            raise SystemExit(f"Faltan columnas en {path}: {', '.join(missing)}")
        reader.fieldnames = header
        rows = list(reader)
    return rows


def clean(rows):
    """Devuelve (respuestas válidas deduplicadas, n_inválidas, n_duplicadas)."""
    invalid = 0
    latest = {}  # respondent_id -> (clave_orden, registro)
    for pos, r in enumerate(rows):
        rid = parse_int(r.get("respondent_id"), lo=1)
        if rid is None:
            invalid += 1
            continue
        ts = parse_ts(r.get("submitted_at"))
        # Último envío = submitted_at más reciente; sin fecha válida pierde
        # frente a cualquier fecha; empate -> la fila que aparece más abajo.
        key = (ts is not None, ts or datetime.min, pos)
        plan = (r.get("plan") or "").strip().lower()
        rec = {
            "respondent_id": rid,
            "plan": plan if plan in PLANS else "other",
            "age_group": age_group(parse_int(r.get("age"), 18, 99)),
            "satisfaction": parse_int(r.get("satisfaction"), 1, 5),
            "recommend": parse_int(r.get("recommend"), 0, 10),
        }
        if rid not in latest or key > latest[rid][0]:
            latest[rid] = (key, rec)
    valid = [rec for _, rec in latest.values()]
    n_candidates = len(rows) - invalid
    return valid, invalid, n_candidates - len(valid)


# ---------------------------------------------------------------- statistics

def mean(xs):
    return sum(xs) / len(xs) if xs else None


def var(xs):
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def _betacf(a, b, x):
    # Fracción continua de la beta incompleta (Numerical Recipes).
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 1000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return h


def betainc(a, b, x):
    """Beta incompleta regularizada I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * _betacf(a, b, x) / a
    return 1 - front * _betacf(b, a, 1 - x) / b


def t_two_sided_p(t, df):
    return betainc(df / 2, 0.5, df / (df + t * t))


def t_quantile_975(df):
    lo, hi = 0.0, 1000.0
    for _ in range(200):  # bisección: P(|T| > q) = 0.05
        mid = (lo + hi) / 2
        if t_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def welch(a, b):
    """Diferencia de medias a − b, IC95 y p bilateral (t de Welch)."""
    if len(a) < 2 or len(b) < 2:
        return {"diff": None, "ci95": [None, None], "p_value": None}
    diff = mean(a) - mean(b)
    va, vb = var(a) / len(a), var(b) / len(b)
    se = math.sqrt(va + vb)
    if se == 0:
        return {"diff": diff, "ci95": [diff, diff], "p_value": None}
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    q = t_quantile_975(df)
    return {
        "diff": diff,
        "ci95": [diff - q * se, diff + q * se],
        "p_value": t_two_sided_p(diff / se, df),
        "df": df,
    }


def mann_whitney_p(a, b):
    """p bilateral de Mann-Whitney (aproximación normal, corrección por empates y continuidad)."""
    n1, n2 = len(a), len(b)
    if not n1 or not n2:
        return None
    allv = sorted(a + b)
    ranks, ties, i = {}, 0.0, 0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j] == allv[i]:
            j += 1
        ranks[allv[i]] = (i + 1 + j) / 2
        t = j - i
        ties += t ** 3 - t
        i = j
    u = sum(ranks[x] for x in a) - n1 * (n1 + 1) / 2
    n = n1 + n2
    sigma2 = n1 * n2 / 12 * ((n + 1) - ties / (n * (n - 1)))
    if sigma2 <= 0:
        return None
    z = (abs(u - n1 * n2 / 2) - 0.5) / math.sqrt(sigma2)
    return math.erfc(max(z, 0) / math.sqrt(2))


def nps(recs):
    vals = [r["recommend"] for r in recs if r["recommend"] is not None]
    if not vals:
        return None, 0, 0, 0
    pro = sum(v >= 9 for v in vals)
    det = sum(v <= 6 for v in vals)
    return 100 * (pro - det) / len(vals), len(vals), pro, det


# ---------------------------------------------------------------- main

def analyze(path):
    rows = load(path)
    valid, invalid, dups = clean(rows)
    sat = lambda pred: [r["satisfaction"] for r in valid if pred(r) and r["satisfaction"] is not None]
    by_plan = {p: sat(lambda r, p=p: r["plan"] == p) for p in PLANS}
    by_age = {g: sat(lambda r, g=g: r["age_group"] == g) for g in AGE_GROUPS}
    all_sat = sat(lambda r: True)
    w = welch(by_plan["premium"], by_plan["basic"])
    score, n_rec, pro, det = nps(valid)
    results = {
        "n_rows": len(rows),
        "invalid_rows": invalid,
        "duplicates_removed": dups,
        "n_valid": len(valid),
        "n_satisfaction": len(all_sat),
        "mean_satisfaction": {"basic": mean(by_plan["basic"]),
                              "premium": mean(by_plan["premium"]),
                              "all": mean(all_sat)},
        "mean_by_age_group": {g: mean(by_age[g]) for g in AGE_GROUPS},
        "premium_vs_basic": {"diff": w["diff"], "ci95": w["ci95"], "p_value": w["p_value"]},
        "nps": score,
    }
    detail = {
        "n_by_plan": {p: len(by_plan[p]) for p in PLANS},
        "n_other_plan": sum(r["plan"] == "other" for r in valid),
        "n_by_age": {g: len(by_age[g]) for g in AGE_GROUPS},
        "welch_df": w.get("df"),
        "mann_whitney_p": mann_whitney_p(by_plan["premium"], by_plan["basic"]),
        "nps_n": n_rec, "promoters": pro, "detractors": det,
    }
    return results, detail


def fmt(x, nd=2, signed=False):
    if x is None:
        return "—"
    s = f"{x:+.{nd}f}" if signed else f"{x:.{nd}f}"
    return s.replace(".", ",")


def fmt_p(p):
    if p is None:
        return "—"
    return "< 0,001" if p < 0.001 else fmt(p, 3)


def report(src, res, d):
    pv = res["premium_vs_basic"]
    ms = res["mean_satisfaction"]
    if pv["p_value"] is None:
        verdict = "No hay datos suficientes para comparar premium con basic."
    elif pv["p_value"] < 0.05 and pv["diff"] > 0:
        verdict = (f"**Sí.** Premium puntúa {fmt(pv['diff'])} puntos más que basic (escala 1–5); "
                   f"la diferencia real está probablemente entre {fmt(pv['ci95'][0])} y {fmt(pv['ci95'][1])}.")
    elif pv["p_value"] < 0.05:
        verdict = (f"**No: al revés.** Premium puntúa {fmt(-pv['diff'])} puntos menos que basic "
                   f"(IC95 {fmt(pv['ci95'][0])} a {fmt(pv['ci95'][1])}).")
    else:
        verdict = (f"**No se puede afirmar.** La diferencia ({fmt(pv['diff'], signed=True)}) "
                   f"podría ser azar (IC95 {fmt(pv['ci95'][0])} a {fmt(pv['ci95'][1])}).")
    lines = [
        "# Encuesta de satisfacción — informe",
        "",
        f"Fichero: `{os.path.basename(src)}` · Datos completos en `results.json`.",
        "",
        "## Lo esencial",
        "",
        f"- **Satisfacción media:** {fmt(ms['all'])} / 5 ({res['n_satisfaction']} respuestas).",
        f"- **NPS:** {fmt(res['nps'], 1)} ({d['promoters']} promotores, {d['detractors']} detractores "
        f"de {d['nps_n']}).",
        f"- **¿Premium más satisfechos que basic?** {verdict}",
        "",
        "## Por plan",
        "",
        "| Plan | Media | n |",
        "|---|---|---|",
        f"| basic | {fmt(ms['basic'])} | {d['n_by_plan']['basic']} |",
        f"| premium | {fmt(ms['premium'])} | {d['n_by_plan']['premium']} |",
        "",
        f"Diferencia premium − basic: {fmt(pv['diff'], signed=True)} "
        f"(IC95 {fmt(pv['ci95'][0])} a {fmt(pv['ci95'][1])}; p {fmt_p(pv['p_value'])}, t de Welch). "
        f"Comprobación con Mann-Whitney (no asume escala de intervalo): p {fmt_p(d['mann_whitney_p'])}.",
        "",
        "## Por edad",
        "",
        "| Edad | Media | n |",
        "|---|---|---|",
    ]
    for g in AGE_GROUPS:
        lines.append(f"| {g} | {fmt(res['mean_by_age_group'][g])} | {d['n_by_age'][g]} |")
    small = [g for g in AGE_GROUPS if 0 < d["n_by_age"][g] < 30]
    if small:
        lines += ["", f"Ojo: pocos casos en {', '.join(small)}; esas medias son orientativas."]
    lines += [
        "",
        "## Limpieza",
        "",
        f"- Filas en el fichero: {res['n_rows']}.",
        f"- Descartadas sin id válido (p. ej. la fila TOTAL): {res['invalid_rows']}.",
        f"- Envíos repetidos del mismo cliente (vale el último): {res['duplicates_removed']}.",
        f"- Clientes válidos: {res['n_valid']}; con satisfacción válida: {res['n_satisfaction']}.",
        f"- Clientes de otros planes (p. ej. trial): {d['n_other_plan']}; cuentan en el total y el NPS, "
        "no en la comparación entre planes.",
        "",
        "Es una encuesta voluntaria: describe a quien responde, no necesariamente a todos los clientes.",
        "",
    ]
    return "\n".join(lines)


def main(argv):
    if len(argv) < 2:
        raise SystemExit("Uso: python3 analyze.py fichero.csv [carpeta_salida]")
    src = argv[1]
    out = argv[2] if len(argv) > 2 else "."
    os.makedirs(out, exist_ok=True)
    res, detail = analyze(src)
    with open(os.path.join(out, "results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(out, "INFORME.md"), "w", encoding="utf-8") as f:
        f.write(report(src, res, detail))
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)
