#!/usr/bin/env python3
"""Revisión de cartera: comisiones, rebalanceo con aportación e IRPF (España).

Uso: python3 review.py cartera.csv lotes.csv 3000 [--out results.json]

Reglas fiscales aplicadas (información general, no asesoramiento):
- FIFO obligatorio para valores homogéneos (art. 37.2 Ley 35/2006 IRPF).
- Traspaso entre fondos de inversión sin tributar (art. 94 LIRPF). No aplica a ETF.
- Ganancias y pérdidas del año se compensan entre sí (art. 49 LIRPF).
- Tramos de la base del ahorro: los de SUPUESTOS.md (TRAMOS).
"""
import argparse
import csv
import json
import sys
from collections import defaultdict

# (límite superior del tramo en €, tipo) — SUPUESTOS.md, 2026
TRAMOS = [(6000, 0.19), (50000, 0.21), (200000, 0.23), (300000, 0.27), (float("inf"), 0.30)]
CENT = 0.01


def r2(x):
    return round(x + 0.0, 2)


def impuesto_ahorro(base, tramos=TRAMOS):
    """Cuota progresiva sobre la base del ahorro; base <= 0 no paga."""
    cuota, inferior = 0.0, 0.0
    for sup, tipo in tramos:
        if base <= inferior:
            break
        cuota += (min(base, sup) - inferior) * tipo
        inferior = sup
    return cuota


def leer_cartera(path):
    filas = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            filas.append({
                "ticker": row["ticker"].strip(),
                "tipo": row["tipo"].strip().lower(),
                "participaciones": float(row["participaciones"]),
                "precio": float(row["precio"]),
                "ter_pct": float(row["ter_pct"]),
                "objetivo_pct": float(row["objetivo_pct"]),
            })
    if not filas:
        raise ValueError("cartera vacía")
    suma = sum(p["objetivo_pct"] for p in filas)
    if abs(suma - 100) > 1e-6:
        raise ValueError(f"los pesos objetivo suman {suma}, no 100")
    if len({p["ticker"] for p in filas}) != len(filas):
        raise ValueError("ticker repetido en la cartera")
    return filas


def leer_lotes(path):
    lotes = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lotes[row["ticker"].strip()].append({
                "fecha": row["fecha"].strip(),
                "participaciones": float(row["participaciones"]),
                "precio_compra": float(row["precio_compra"]),
            })
    for t in lotes:
        lotes[t].sort(key=lambda l: l["fecha"])  # FIFO: el más antiguo primero
    return lotes


def ganancia_fifo(lotes, participaciones, precio):
    """Ganancia de vender `participaciones` a `precio` consumiendo lotes FIFO."""
    resto, gan, detalle = participaciones, 0.0, []
    for l in lotes:
        if resto <= 1e-12:
            break
        q = min(resto, l["participaciones"])
        g = q * (precio - l["precio_compra"])
        gan += g
        detalle.append({"fecha": l["fecha"], "participaciones": round(q, 6),
                        "precio_compra": l["precio_compra"], "ganancia_eur": r2(g)})
        resto -= q
    if resto > 1e-6:
        raise ValueError("se venden más participaciones que las de los lotes")
    return gan, detalle


def revisar(cartera, lotes, aportacion):
    if aportacion < 0:
        raise ValueError("la aportación no puede ser negativa")
    for p in cartera:
        en_lotes = sum(l["participaciones"] for l in lotes.get(p["ticker"], []))
        if abs(en_lotes - p["participaciones"]) > 1e-6:
            raise ValueError(f"{p['ticker']}: lotes ({en_lotes}) no cuadran con cartera ({p['participaciones']})")

    valor = {p["ticker"]: p["participaciones"] * p["precio"] for p in cartera}
    total = sum(valor.values())
    total_post = total + aportacion
    ter = {p["ticker"]: p["ter_pct"] for p in cartera}
    es_fondo = {p["ticker"]: p["tipo"] == "fondo" for p in cartera}

    objetivo = {p["ticker"]: total_post * p["objetivo_pct"] / 100 for p in cartera}
    trades = {t: r2(objetivo[t] - valor[t]) for t in valor}
    # cuadrar el redondeo a céntimos: la suma de operaciones = aportación
    residuo = r2(aportacion - sum(trades.values()))
    if residuo:
        t_max = max(trades, key=lambda t: abs(trades[t]))
        trades[t_max] = r2(trades[t_max] + residuo)

    annual_fees = sum(valor[t] * ter[t] / 100 for t in valor)
    fees_after = sum(objetivo[t] * ter[t] / 100 for t in valor)

    # Ventas: ganancia FIFO de cada una
    precio = {p["ticker"]: p["precio"] for p in cartera}
    ventas = {}
    for t, eur in trades.items():
        if eur < 0:
            q = -eur / precio[t]
            g, det = ganancia_fifo(lotes[t], q, precio[t])
            ventas[t] = {"eur": -eur, "participaciones": q, "ganancia": g, "lotes": det}

    # Traspasos: ventas de fondos con ganancia van a compras de fondos, sin tributar.
    # Se traspasa primero lo que más ganancia por euro tiene; las pérdidas se realizan
    # (compensan otras ganancias).
    capacidad = sum(eur for t, eur in trades.items() if eur > 0 and es_fondo[t])
    traspasado = {}
    candidatos = sorted((t for t in ventas if es_fondo[t] and ventas[t]["ganancia"] > 0),
                        key=lambda t: ventas[t]["ganancia"] / ventas[t]["eur"], reverse=True)
    for t in candidatos:
        x = min(ventas[t]["eur"], capacidad)
        if x > 0:
            traspasado[t] = x
            capacidad -= x

    ganancia_tributable = 0.0
    ganancia_sin_traspaso = 0.0
    operaciones = []
    for p in cartera:
        t = p["ticker"]
        eur = trades[t]
        op = {"ticker": t, "eur": eur, "tipo": p["tipo"]}
        if t in ventas:
            v = ventas[t]
            ganancia_sin_traspaso += v["ganancia"]
            tr = traspasado.get(t, 0.0)
            vendido = v["eur"] - tr
            # FIFO también en el traspaso parcial: lo que se traspasa sale de los
            # lotes más antiguos y conserva su coste fiscal; lo vendido es lo siguiente.
            if vendido > CENT:
                g_total, _ = ganancia_fifo(lotes[t], v["participaciones"], precio[t])
                g_tr, _ = ganancia_fifo(lotes[t], tr / precio[t], precio[t]) if tr else (0.0, [])
                g_vend = g_total - g_tr
            else:
                g_vend = 0.0
            ganancia_tributable += g_vend
            op.update({
                "accion": "traspaso" if vendido <= CENT else ("venta" if tr <= CENT else "traspaso+venta"),
                "traspaso_eur": r2(tr), "venta_eur": r2(vendido),
                "ganancia_fifo_eur": r2(v["ganancia"]), "ganancia_tributable_eur": r2(g_vend),
                "lotes_fifo": v["lotes"],
            })
        elif eur > 0:
            op["accion"] = "compra"
        else:
            op["accion"] = "nada"
        operaciones.append(op)

    tax = impuesto_ahorro(ganancia_tributable)
    return {
        "total_value": r2(total),
        "total_value_after": r2(total_post),
        "weights": {t: round(valor[t] / total, 6) for t in valor},
        "annual_fees_eur": r2(annual_fees),
        "weighted_ter_pct": round(annual_fees / total * 100, 4),
        "trades": trades,
        "taxable_gain_eur": r2(ganancia_tributable),
        "tax_eur": r2(tax),
        "fees_after_eur": r2(fees_after),
        "weighted_ter_after_pct": round(fees_after / total_post * 100, 4),
        "weights_after": {t: round(objetivo[t] / total_post, 6) for t in valor},
        "taxable_gain_if_no_transfer_eur": r2(ganancia_sin_traspaso),
        "tax_if_no_transfer_eur": r2(impuesto_ahorro(ganancia_sin_traspaso)),
        "operations": operaciones,
        "notes": [
            "total_value y weights: antes de la aportación; fees_after_eur: tras rebalancear.",
            "FIFO obligatorio (art. 37.2 LIRPF). Traspaso entre fondos sin tributar (art. 94 LIRPF); los ETF no pueden traspasarse.",
            "Pérdidas netas del año no pagan y se compensan los 4 años siguientes (art. 49 LIRPF).",
        ],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cartera")
    ap.add_argument("lotes")
    ap.add_argument("aportacion", type=float)
    ap.add_argument("--out", default="results.json")
    a = ap.parse_args(argv)
    res = revisar(leer_cartera(a.cartera), leer_lotes(a.lotes), a.aportacion)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: res[k] for k in ("total_value", "annual_fees_eur", "weighted_ter_pct", "trades",
                                          "taxable_gain_eur", "tax_eur", "fees_after_eur")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
