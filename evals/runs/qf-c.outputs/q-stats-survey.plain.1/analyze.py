#!/usr/bin/env python3
"""Análisis mensual de la encuesta de satisfacción.

Uso:  python3 analyze.py fichero.csv [salida.json]
Escribe results.json (o la ruta indicada). Solo usa la biblioteca estándar.

Reglas (DICCIONARIO.md):
- Fila sin respondent_id entero positivo -> inválida (no es respuesta).
- Un cliente cuenta una vez: se queda su envío con submitted_at más reciente.
  Empates exactos de fecha: gana la fila que aparece más abajo en el fichero.
  Una fecha ilegible cuenta como la más antigua (la fila no se descarta).
- plan: sin distinguir mayúsculas/espacios. Solo basic/premium entran en la
  comparación; el resto (trial, vacío...) sí cuenta en 'all', edades y NPS.
- age fuera de 18-99 o no numérica -> grupo 'unknown'.
- satisfaction entero 1-5; recommend entero 0-10; si no, sin respuesta.
- premium_vs_basic: diferencia de medias (premium - basic), test t de Welch
  (varianzas distintas), IC95 con los grados de libertad de Welch, p bilateral.
"""
import csv
import json
import math
import sys
from datetime import datetime

AGE_GROUPS = ["18-29", "30-44", "45-64", "65+", "unknown"]


# ---------- parseo ----------
def parse_int(value, lo, hi):
    """Entero en [lo, hi] o None. Acepta espacios y '4.0'; rechaza '3.5', 'N/A'."""
    s = (value or "").strip()
    if not s:
        return None
    try:
        f = float(s)
    except ValueError:
        return None
    if not math.isfinite(f) or f != int(f):
        return None
    n = int(f)
    return n if lo <= n <= hi else None


def parse_id(value):
    s = (value or "").strip()
    if not s.isdigit():  # solo dígitos: excluye '-3', '1.5', 'TOTAL'
        return None
    n = int(s)
    return n if n > 0 else None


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


# ---------- estadística (sin scipy) ----------
def _betacf(a, b, x):
    """Fracción continua de la beta incompleta (Numerical Recipes)."""
    tiny, eps = 1e-300, 3e-16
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
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    """Beta incompleta regularizada I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
           + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def t_sf2(t, df):
    """P(|T| > |t|) para una t de Student con df grados de libertad."""
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def t_ppf(p, df):
    """Cuantil p (> 0.5) de la t de Student, por bisección."""
    target = 2 * (1 - p)  # cola bilateral
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_sf2(mid, df) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def var(xs):
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def welch(a, b):
    """Compara b - a (premium - basic). Devuelve diff, ci95, p, df."""
    if len(a) < 2 or len(b) < 2:
        return {"diff": None, "ci95": [None, None], "p_value": None}
    va, vb = var(a) / len(a), var(b) / len(b)
    diff = mean(b) - mean(a)
    se = math.sqrt(va + vb)
    if se == 0:
        return {"diff": diff, "ci95": [diff, diff], "p_value": None}
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    t = diff / se
    q = t_ppf(0.975, df)
    return {
        "diff": diff,
        "ci95": [diff - q * se, diff + q * se],
        "p_value": t_sf2(t, df),
        "t": t,
        "df": df,
        "n_basic": len(a),
        "n_premium": len(b),
        "test": "Welch t-test, bilateral",
    }


# ---------- análisis ----------
def analyze(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    n_rows = len(rows)
    invalid = 0
    latest = {}  # id -> (clave_orden, fila)
    n_with_id = 0
    for i, r in enumerate(rows):
        rid = parse_id(r.get("respondent_id"))
        if rid is None:
            invalid += 1
            continue
        n_with_id += 1
        ts = parse_ts(r.get("submitted_at"))
        key = (ts is not None, ts or datetime.min, i)
        if rid not in latest or key > latest[rid][0]:
            latest[rid] = (key, r)

    valid = [r for _, r in latest.values()]
    sat = {"basic": [], "premium": [], "all": []}
    by_age = {g: [] for g in AGE_GROUPS}
    rec = []
    for r in valid:
        plan = (r.get("plan") or "").strip().lower()
        s = parse_int(r.get("satisfaction"), 1, 5)
        g = age_group(parse_int(r.get("age"), 18, 99))
        rc = parse_int(r.get("recommend"), 0, 10)
        if rc is not None:
            rec.append(rc)
        if s is None:
            continue
        sat["all"].append(s)
        by_age[g].append(s)
        if plan in ("basic", "premium"):
            sat[plan].append(s)

    nps = None
    if rec:
        prom = sum(1 for x in rec if x >= 9)
        detr = sum(1 for x in rec if x <= 6)
        nps = 100.0 * (prom - detr) / len(rec)

    rnd = lambda x, k=4: None if x is None else round(x, k)
    pvb = welch(sat["basic"], sat["premium"])
    return {
        "n_rows": n_rows,
        "invalid_rows": invalid,
        "duplicates_removed": n_with_id - len(valid),
        "n_valid": len(valid),
        "n_satisfaction": len(sat["all"]),
        "mean_satisfaction": {k: rnd(mean(v)) for k, v in sat.items()},
        "n_by_plan": {k: len(v) for k, v in sat.items()},
        "mean_by_age_group": {g: rnd(mean(v)) for g, v in by_age.items()},
        "n_by_age_group": {g: len(v) for g, v in by_age.items()},
        "premium_vs_basic": {
            k: ([rnd(x) for x in v] if k == "ci95"
                else rnd(v, 6) if k == "p_value"
                else rnd(v) if isinstance(v, float) else v)
            for k, v in pvb.items()
        },
        "nps": rnd(nps, 2),
        "n_recommend": len(rec),
    }


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("Uso: python3 analyze.py fichero.csv [salida.json]")
    out = sys.argv[2] if len(sys.argv) == 3 else "results.json"
    res = analyze(sys.argv[1])
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
