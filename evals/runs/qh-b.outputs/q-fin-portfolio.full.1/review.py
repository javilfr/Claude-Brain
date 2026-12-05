#!/usr/bin/env python3
"""Revisión de cartera: comisiones, rebalanceo con aportación e IRPF (España).

Uso: python3 review.py cartera.csv lotes.csv 3000  -> escribe results.json

Reglas fiscales aplicadas (LIRPF):
- FIFO obligatorio por valor homogéneo (art. 37.2).
- Fondos de inversión (tipo == "fondo"): el dinero que sale de un fondo y entra
  en otro fondo se hace por TRASPASO, sin tributar (art. 94). Los ETF no admiten
  traspaso: vender un ETF siempre tributa.
- Si las ventas de fondos superan las compras de fondos, el exceso se vende
  (tributa); se elige el fondo con menor plusvalía por euro.
- Ganancias y pérdidas del año se compensan; tarifa del ahorro por tramos.
"""
import csv
import json
import sys

BRACKETS = [(6000, 0.19), (50000, 0.21), (200000, 0.23), (300000, 0.27), (float("inf"), 0.30)]
FUND = "fondo"


def savings_tax(base):
    tax, prev = 0.0, 0.0
    for top, rate in BRACKETS:
        if base <= prev:
            break
        tax += (min(base, top) - prev) * rate
        prev = top
    return tax


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fifo_gain(lots, shares, price):
    """Plusvalía de vender `shares` a `price` consumiendo lotes FIFO."""
    gain, left = 0.0, shares
    for lot in sorted(lots, key=lambda l: l["fecha"]):
        if left <= 1e-12:
            break
        take = min(left, lot["participaciones"])
        gain += take * (price - lot["precio_compra"])
        left -= take
    if left > 1e-9:
        raise ValueError("Venta mayor que los lotes registrados")
    return gain


def review(cartera, lotes, contribution):
    pos = {}
    for r in cartera:
        pos[r["ticker"]] = {
            "tipo": r["tipo"].strip().lower(),
            "shares": float(r["participaciones"]),
            "price": float(r["precio"]),
            "ter": float(r["ter_pct"]),
            "target": float(r["objetivo_pct"]) / 100,
        }
    if abs(sum(p["target"] for p in pos.values()) - 1) > 1e-6:
        raise ValueError("Los objetivos no suman 100 %")
    lots = {t: [] for t in pos}
    for r in lotes:
        lots[r["ticker"]].append({"fecha": r["fecha"], "participaciones": float(r["participaciones"]),
                                  "precio_compra": float(r["precio_compra"])})
    for t, p in pos.items():
        if abs(sum(l["participaciones"] for l in lots[t]) - p["shares"]) > 1e-6:
            raise ValueError(f"Lotes de {t} no cuadran con participaciones")

    value = {t: p["shares"] * p["price"] for t, p in pos.items()}
    total = sum(value.values())
    new_total = total + contribution
    fees = sum(value[t] * p["ter"] / 100 for t, p in pos.items())
    trades = {t: p["target"] * new_total - value[t] for t, p in pos.items()}
    fees_after = sum(p["target"] * new_total * p["ter"] / 100 for t, p in pos.items())

    # Ventas: ETF tributan; fondos van por traspaso hasta cubrir las compras de fondos.
    fund_buys = sum(v for t, v in trades.items() if v > 0 and pos[t]["tipo"] == FUND)
    fund_sales = []
    gain_total = 0.0
    sales_detail = {}
    for t, v in trades.items():
        if v >= 0:
            continue
        p = pos[t]
        sh = -v / p["price"]
        g = fifo_gain(lots[t], sh, p["price"])
        if p["tipo"] == FUND:
            fund_sales.append((g / -v, t, -v))
            sales_detail[t] = {"importe_eur": round(-v, 2), "plusvalia_si_venta_eur": round(g, 2), "via": "traspaso"}
        else:
            gain_total += g
            sales_detail[t] = {"importe_eur": round(-v, 2), "plusvalia_eur": round(g, 2), "via": "venta"}
    excess = sum(s[2] for s in fund_sales) - fund_buys
    for ratio, t, amt in sorted(fund_sales):  # exceso tributa: menor plusvalía/€ primero
        if excess <= 1e-9:
            break
        sell = min(excess, amt)
        g = fifo_gain(lots[t], sell / pos[t]["price"], pos[t]["price"])
        gain_total += g
        sales_detail[t].update(via="venta parcial + traspaso", vendido_eur=round(sell, 2),
                               plusvalia_eur=round(g, 2))
        excess -= sell
    deferred = sum(s[2] for s in fund_sales) - max(0.0, sum(s[2] for s in fund_sales) - fund_buys)

    return {
        "total_value": round(total, 2),
        "weights": {t: round(v / total, 6) for t, v in value.items()},
        "annual_fees_eur": round(fees, 2),
        "weighted_ter_pct": round(fees / total * 100, 4),
        "trades": {t: round(v, 2) for t, v in trades.items()},
        "taxable_gain_eur": round(gain_total, 2),
        "tax_eur": round(savings_tax(max(0.0, gain_total)), 2),
        "fees_after_eur": round(fees_after, 2),
        "detalle": {
            "valor_tras_aportacion": round(new_total, 2),
            "traspaso_entre_fondos_eur": round(deferred, 2),
            "ventas": sales_detail,
            "plusvalia_diferida_si_vendiera_todo_eur": round(
                sum(d.get("plusvalia_si_venta_eur", 0) for d in sales_detail.values()), 2),
        },
    }


def main(argv):
    if len(argv) != 4:
        sys.exit("Uso: python3 review.py cartera.csv lotes.csv 3000")
    res = review(read_csv(argv[1]), read_csv(argv[2]), float(argv[3]))
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv)
