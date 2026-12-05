#!/usr/bin/env python3
"""Revisión de cartera: comisiones, rebalanceo con aportación e IRPF (España).

Uso: python3 review.py cartera.csv lotes.csv 3000  -> escribe results.json

Criterios fiscales (ver SUPUESTOS.md):
- Ventas con FIFO obligatorio (art. 37.2 LIRPF): se venden primero los lotes más antiguos.
- Fondos de inversión (tipo "fondo"): la venta que se reinvierte en otros fondos se hace
  por TRASPASO (art. 94 LIRPF) y no tributa. Solo tributa el exceso de ventas de fondos
  sobre compras de fondos.
- ETFs: no admiten traspaso; toda venta tributa.
- Ganancias y pérdidas realizadas se compensan; si el neto es negativo, impuesto 0.
- Tramos de la base del ahorro 2026: 19/21/23/27/30 %.
"""
import csv
import json
import sys
from collections import defaultdict

BRACKETS = [(6000, 0.19), (50000, 0.21), (200000, 0.23), (300000, 0.27), (float("inf"), 0.30)]


def savings_tax(base):
    tax, prev = 0.0, 0.0
    for limit, rate in BRACKETS:
        if base <= prev:
            break
        tax += (min(base, limit) - prev) * rate
        prev = limit
    return tax


def fifo_gain(lots, units, price):
    """Ganancia realizada vendiendo `units` participaciones a `price` con FIFO."""
    gain, left = 0.0, units
    for lot in sorted(lots, key=lambda l: l["fecha"]):
        if left <= 1e-12:
            break
        take = min(left, lot["participaciones"])
        gain += take * (price - lot["precio_compra"])
        left -= take
    if left > 1e-9:
        raise ValueError("Se venden más participaciones de las que hay en los lotes")
    return gain


def main(cartera_path, lotes_path, contribution):
    with open(cartera_path, newline="", encoding="utf-8") as f:
        pos = list(csv.DictReader(f))
    lots = defaultdict(list)
    with open(lotes_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lots[r["ticker"]].append({
                "fecha": r["fecha"],
                "participaciones": float(r["participaciones"]),
                "precio_compra": float(r["precio_compra"]),
            })

    for p in pos:
        for k in ("participaciones", "precio", "ter_pct", "objetivo_pct"):
            p[k] = float(p[k])
        p["valor"] = p["participaciones"] * p["precio"]
        lot_units = sum(l["participaciones"] for l in lots[p["ticker"]])
        if abs(lot_units - p["participaciones"]) > 1e-6:
            raise ValueError(f"{p['ticker']}: lotes ({lot_units}) != cartera ({p['participaciones']})")
    if abs(sum(p["objetivo_pct"] for p in pos) - 100) > 1e-6:
        raise ValueError("Los pesos objetivo no suman 100 %")

    total = sum(p["valor"] for p in pos)
    fees = sum(p["valor"] * p["ter_pct"] / 100 for p in pos)
    new_total = total + contribution

    trades, gains = {}, {}
    fund_buys = fund_sells = 0.0
    fund_sell_gain = 0.0
    etf_gain = 0.0
    for p in pos:
        target = new_total * p["objetivo_pct"] / 100
        t = target - p["valor"]
        trades[p["ticker"]] = round(t, 2)
        is_fund = p["tipo"].strip().lower() == "fondo"
        if t < 0:
            g = fifo_gain(lots[p["ticker"]], -t / p["precio"], p["precio"])
            gains[p["ticker"]] = g
            if is_fund:
                fund_sells += -t
                fund_sell_gain += g
            else:
                etf_gain += g
        elif is_fund:
            fund_buys += t

    # Ajuste de redondeo: que las operaciones sumen exactamente la aportación
    resid = round(contribution - sum(trades.values()), 2)
    if resid:
        k = max(trades, key=lambda x: abs(trades[x]))
        trades[k] = round(trades[k] + resid, 2)

    # Parte de las ventas de fondos que no cabe en traspasos -> reembolso tributable
    taxable_fund_share = 0.0 if fund_sells == 0 else max(0.0, fund_sells - fund_buys) / fund_sells
    taxable_gain = etf_gain + fund_sell_gain * taxable_fund_share
    tax = savings_tax(max(0.0, taxable_gain))

    fees_after = sum(new_total * p["objetivo_pct"] / 100 * p["ter_pct"] / 100 for p in pos)

    results = {
        "total_value": round(total, 2),
        "weights": {p["ticker"]: round(p["valor"] / total, 6) for p in pos},
        "annual_fees_eur": round(fees, 2),
        "weighted_ter_pct": round(fees / total * 100, 4),
        "trades": trades,
        "taxable_gain_eur": round(taxable_gain, 2),
        "tax_eur": round(tax, 2),
        "fees_after_eur": round(fees_after, 2),
    }
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    # Info adicional por pantalla (no va al JSON)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    print("\nGanancia realizada por venta (FIFO):",
          {k: round(v, 2) for k, v in gains.items()})
    print(f"Ventas de fondos: {fund_sells:.2f} € | compras de fondos: {fund_buys:.2f} € "
          f"-> traspasable: {min(fund_sells, fund_buys):.2f} €")
    all_gain = etf_gain + fund_sell_gain
    print(f"Si todo se vendiera por reembolso: ganancia {all_gain:.2f} €, "
          f"impuesto {savings_tax(max(0, all_gain)):.2f} €")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Uso: python3 review.py cartera.csv lotes.csv APORTACION")
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]))
