#!/usr/bin/env python3
"""Revisión de cartera: comisiones, rebalanceo con aportación e IRPF (España).

Uso:  python3 review.py cartera.csv lotes.csv 3000 [salida.json]

Escribe results.json (o la ruta indicada) con:
  total_value       valor actual de la cartera ANTES de la aportación (€)
  weights           peso actual por ticker, en tanto por uno
  annual_fees_eur   coste anual por TER con la cartera actual (€)
  weighted_ter_pct  TER medio ponderado actual (%)
  trades            € por ticker para quedar exactamente en el objetivo
                    tras la aportación (+ compra, − venta)
  taxable_gain_eur  ganancia patrimonial que tributa este año (€), usando
                    traspasos entre fondos (art. 94 LIRPF) y FIFO (art. 37.2)
  tax_eur           cuota por la base del ahorro con los tramos de SUPUESTOS.md
  fees_after_eur    coste anual por TER tras el rebalanceo (€)

Reglas fiscales aplicadas (España, IRPF 2026):
  * FIFO obligatorio: se venden primero las participaciones más antiguas.
  * Los fondos de inversión (tipo "fondo") pueden traspasarse a otros fondos
    sin tributar: la ganancia se difiere. Los ETF no tienen ese régimen: su
    venta tributa siempre.
  * Si una venta de fondo no cabe entera en compras de fondos, el exceso es
    un reembolso que tributa (prorrata de la ganancia FIFO de esa venta).
  * Ganancia neta negativa: cuota 0 (la pérdida se compensa en 4 años).
"""
import csv
import json
import sys

# Tramos de la base del ahorro (SUPUESTOS.md): (límite superior, tipo)
TRAMOS = [(6000, 0.19), (50000, 0.21), (200000, 0.23), (300000, 0.27),
          (float("inf"), 0.30)]
TOL = 1e-6


def cuota_ahorro(base, tramos=TRAMOS):
    """Cuota progresiva por tramos; base <= 0 da 0."""
    if base <= 0:
        return 0.0
    cuota, inferior = 0.0, 0.0
    for superior, tipo in tramos:
        if base <= inferior:
            break
        cuota += (min(base, superior) - inferior) * tipo
        inferior = superior
    return cuota


def leer_cartera(ruta):
    pos = {}
    with open(ruta, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = r["ticker"].strip()
            if t in pos:
                raise ValueError(f"ticker duplicado en cartera: {t}")
            tipo = r["tipo"].strip().lower()
            if tipo not in ("etf", "fondo"):
                raise ValueError(f"{t}: tipo desconocido '{r['tipo']}'")
            p = {"tipo": tipo,
                 "participaciones": float(r["participaciones"]),
                 "precio": float(r["precio"]),
                 "ter_pct": float(r["ter_pct"]),
                 "objetivo_pct": float(r["objetivo_pct"])}
            if p["precio"] <= 0 or p["participaciones"] < 0 or p["ter_pct"] < 0 \
                    or p["objetivo_pct"] < 0:
                raise ValueError(f"{t}: valores negativos o precio no positivo")
            pos[t] = p
    if not pos:
        raise ValueError("cartera vacía")
    suma = sum(p["objetivo_pct"] for p in pos.values())
    if abs(suma - 100) > 1e-6:
        raise ValueError(f"los objetivos suman {suma}, no 100")
    return pos


def leer_lotes(ruta, pos):
    lotes = {t: [] for t in pos}
    with open(ruta, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = r["ticker"].strip()
            if t not in pos:
                raise ValueError(f"lote de un ticker que no está en cartera: {t}")
            lotes[t].append({"fecha": r["fecha"].strip(),
                             "participaciones": float(r["participaciones"]),
                             "precio_compra": float(r["precio_compra"])})
    for t, ls in lotes.items():
        ls.sort(key=lambda l: l["fecha"])  # ISO -> orden cronológico (FIFO)
        total = sum(l["participaciones"] for l in ls)
        if abs(total - pos[t]["participaciones"]) > 1e-6:
            raise ValueError(f"{t}: lotes suman {total} participaciones, "
                             f"cartera dice {pos[t]['participaciones']}")
    return lotes


def ganancia_fifo(lotes, participaciones, precio):
    """Ganancia de vender `participaciones` a `precio` consumiendo lotes FIFO."""
    resto, ganancia, detalle = participaciones, 0.0, []
    for l in lotes:
        if resto <= TOL:
            break
        n = min(resto, l["participaciones"])
        g = n * (precio - l["precio_compra"])
        ganancia += g
        detalle.append({"fecha": l["fecha"], "participaciones": round(n, 6),
                        "precio_compra": l["precio_compra"],
                        "ganancia_eur": round(g, 2)})
        resto -= n
    if resto > TOL:
        raise ValueError("se venden más participaciones de las que hay")
    return ganancia, detalle


def revisar(pos, lotes, aportacion):
    valores = {t: p["participaciones"] * p["precio"] for t, p in pos.items()}
    total = sum(valores.values())
    final = total + aportacion
    if total <= 0:
        raise ValueError("la cartera vale 0")
    if final < 0:
        raise ValueError("la retirada supera el valor de la cartera")

    weights = {t: v / total for t, v in valores.items()}
    fees = sum(valores[t] * pos[t]["ter_pct"] / 100 for t in pos)
    objetivo = {t: final * pos[t]["objetivo_pct"] / 100 for t in pos}
    trades = {t: objetivo[t] - valores[t] for t in pos}
    fees_after = sum(objetivo[t] * pos[t]["ter_pct"] / 100 for t in pos)

    # Ganancia FIFO de cada venta
    ventas = {}
    for t, eur in trades.items():
        if eur < -TOL:
            g, det = ganancia_fifo(lotes[t], -eur / pos[t]["precio"],
                                   pos[t]["precio"])
            ventas[t] = {"eur": -eur, "ganancia": g, "lotes": det}

    # Traspasos: las ventas de fondos se pueden traspasar a las compras de
    # fondos. Se reserva el traspaso para las ventas con más ganancia por euro.
    capacidad = sum(e for t, e in trades.items()
                    if e > TOL and pos[t]["tipo"] == "fondo")
    orden = sorted((t for t in ventas if pos[t]["tipo"] == "fondo"),
                   key=lambda t: ventas[t]["ganancia"] / ventas[t]["eur"],
                   reverse=True)
    for t in ventas:
        ventas[t]["traspaso_eur"] = 0.0
    for t in orden:
        if ventas[t]["ganancia"] <= 0:
            continue  # una pérdida conviene realizarla (reembolso), no diferirla
        x = min(capacidad, ventas[t]["eur"])
        ventas[t]["traspaso_eur"] = x
        capacidad -= x

    gravable = 0.0
    gravable_sin_traspaso = 0.0
    for t, v in ventas.items():
        frac = 1 - v["traspaso_eur"] / v["eur"]
        v["ganancia_gravable"] = v["ganancia"] * frac
        gravable += v["ganancia_gravable"]
        gravable_sin_traspaso += v["ganancia"]

    r2 = lambda x: round(x, 2)
    return {
        "total_value": r2(total),
        "weights": {t: round(w, 6) for t, w in weights.items()},
        "annual_fees_eur": r2(fees),
        "weighted_ter_pct": round(fees / total * 100, 4),
        "trades": {t: r2(e) for t, e in trades.items()},
        "taxable_gain_eur": r2(gravable),
        "tax_eur": r2(cuota_ahorro(gravable)),
        "fees_after_eur": r2(fees_after),
        # Extras para entender el resultado
        "contribution_eur": r2(aportacion),
        "total_after_eur": r2(final),
        "weighted_ter_after_pct": round(fees_after / final * 100, 4) if final else 0.0,
        "target_values_eur": {t: r2(v) for t, v in objetivo.items()},
        "taxable_gain_without_transfers_eur": r2(gravable_sin_traspaso),
        "tax_without_transfers_eur": r2(cuota_ahorro(gravable_sin_traspaso)),
        "sales_detail": {t: {"venta_eur": r2(v["eur"]),
                             "traspaso_eur": r2(v["traspaso_eur"]),
                             "reembolso_eur": r2(v["eur"] - v["traspaso_eur"]),
                             "ganancia_fifo_eur": r2(v["ganancia"]),
                             "ganancia_gravable_eur": r2(v["ganancia_gravable"]),
                             "lotes_fifo": v["lotes"]}
                         for t, v in ventas.items()},
    }


def main(argv):
    if len(argv) not in (4, 5):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    pos = leer_cartera(argv[1])
    lotes = leer_lotes(argv[2], pos)
    res = revisar(pos, lotes, float(argv[3]))
    salida = argv[4] if len(argv) == 5 else "results.json"
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: res[k] for k in ("total_value", "annual_fees_eur",
                      "weighted_ter_pct", "trades", "taxable_gain_eur",
                      "tax_eur", "fees_after_eur")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
