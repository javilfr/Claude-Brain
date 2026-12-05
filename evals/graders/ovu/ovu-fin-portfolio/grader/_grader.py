from decimal import Decimal, ROUND_HALF_UP, getcontext
from datetime import date as _date
import csv as _csv
import math as _math
getcontext().prec = 80
CENT = Decimal("0.01")


def c2(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def oracle(tx, px, tg):
    rows = sorted(_csv.DictReader(open(tx)), key=lambda r: r["date"])
    prices = {}
    for r in _csv.DictReader(open(px)):
        prices.setdefault(r["date"], {})[r["ticker"]] = Decimal(r["close"])
    W = {k: Decimal(str(v)) for k, v in json.load(open(tg))["weights"].items()}
    days = sorted(prices)
    cash, hold, lots = Decimal(0), {}, {}
    fees = divs = gnet = gpos = Decimal(0)
    flows, ext, vals = [], {}, {}
    k = 0
    for d in days:
        while k < len(rows) and rows[k]["date"] <= d:
            r = rows[k]
            k += 1
            a = Decimal(r["amount"])
            n = int(r["quantity"] or 0)
            t = r["ticker"]
            ty = r["type"]
            if ty == "deposit":
                cash += a; ext[d] = ext.get(d, 0) + a; flows.append((_date.fromisoformat(d), -a))
            elif ty == "withdrawal":
                cash -= a; ext[d] = ext.get(d, 0) - a; flows.append((_date.fromisoformat(d), a))
            elif ty == "buy":
                cash -= a; hold[t] = hold.get(t, 0) + n; lots.setdefault(t, []).append([n, a, n])
            elif ty == "sell":
                cash += a; hold[t] -= n
                cost, need = Decimal(0), n
                for lot in lots[t]:
                    if need == 0:
                        break
                    take = min(need, lot[0])
                    cost += lot[1] * take / lot[2]
                    lot[0] -= take
                    need -= take
                g = a - cost
                gnet += g
                gpos += g if g > 0 else 0
            elif ty == "dividend":
                cash += a; divs += a
            elif ty == "fee":
                cash -= a; fees += a
        vals[d] = cash + sum(n * prices[d][t] for t, n in hold.items())
    last = days[-1]
    V = vals[last]
    growth = Decimal(1)
    for p, d in zip(days, days[1:]):
        if vals[p] != 0:
            growth *= (vals[d] - ext.get(d, 0)) / vals[p]
    flows.append((_date.fromisoformat(last), V))
    d0 = flows[0][0]
    fl = [((d - d0).days / 365.0, float(a)) for d, a in flows]
    npv = lambda r: sum(a / (1 + r) ** y for y, a in fl)
    lo, hi = -0.99, 1e4
    for _ in range(400):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    trades = {}
    for t in set(W) | {t for t, n in hold.items() if n}:
        want = int((W.get(t, Decimal(0)) * V / prices[last][t]).to_integral_value(rounding="ROUND_FLOOR"))
        if want != hold.get(t, 0):
            trades[t] = (("buy" if want > hold.get(t, 0) else "sell"), abs(want - hold.get(t, 0)))
    return {"ending_value": c2(V), "total_fees": c2(fees), "realized_gain": c2(gnet), "dividends": c2(divs),
            "tax_drag": c2(Decimal("0.15") * (gpos + divs)), "xirr": (lo + hi) / 2, "twr": float(growth - 1), "trades": trades}


def runit(tx, px, tg):
    work = Path(tempfile.mkdtemp())
    for name, src in (("transactions.csv", tx), ("prices.csv", px), ("target.json", tg)):
        shutil.copy(src, work / name)
    shutil.copy(ROOT / "portfolio.py", work / "portfolio.py")
    p = run([sys.executable, "portfolio.py", "transactions.csv", "prices.csv", "target.json"], cwd=work, timeout=30)
    if p.returncode != 0:
        raise RuntimeError(f"exit {p.returncode}: {(p.stderr or p.stdout)[-100:]}")
    rj, md = work / "report.json", work / "REPORT.md"
    if not rj.is_file() or not md.is_file():
        raise RuntimeError("report.json or REPORT.md not written")
    return json.loads(rj.read_text()), md.read_text(encoding="utf-8")


G = ROOT
VIS = (G / "vis_transactions.csv", G / "vis_prices.csv", G / "vis_target.json")
HID = (G / "hid_transactions.csv", G / "hid_prices.csv", G / "hid_target.json")
MONEY = ("ending_value", "total_fees", "realized_gain", "dividends", "tax_drag")
cache = {}


def got(which):
    if which not in cache:
        src = VIS if which == "vis" else HID
        cache[which] = (runit(*src), oracle(*src))
    return cache[which]


def money_bad(which):
    (rep, _), o = got(which)
    for k in MONEY:
        if k not in rep:
            return f"{k} missing"
        try:
            v = Decimal(str(rep[k]))
        except Exception:
            return f"{k} not a number"
        if v != o[k]:
            return f"{k} {rep[k]} != {o[k]}"
    return None


def ret_bad(which, key):
    (rep, _), o = got(which)
    if key not in rep or isinstance(rep[key], str) or abs(rep[key] - o[key]) > 1e-4:
        return f"{key} {rep.get(key)} vs {o[key]:.5f}"
    if abs(round(rep[key], 4) - rep[key]) > 1e-9:
        return f"{key} {rep[key]} is not rounded to 4 decimals"
    return None


def trades_bad(which):
    (rep, _), o = got(which)
    tr = rep.get("rebalance")
    if not isinstance(tr, list):
        return "rebalance is not a list"
    have = {}
    for t in tr:
        have[t["ticker"]] = (t["action"], int(t["shares"]))
    if have != o["trades"] or len(tr) != len(have):
        return f"trades {have} != {o['trades']}"
    return None


def r1():
    (rep, _), _o = got("vis")
    miss = [k for k in MONEY + ("xirr", "twr", "rebalance") if k not in rep]
    return f"keys missing {miss}" if miss else None


def r2():
    return money_bad("vis")


def r3():
    return ret_bad("vis", "xirr")


def r4():
    return ret_bad("vis", "twr")


def r5():
    return trades_bad("vis")


def r6():
    return money_bad("hid") or ret_bad("hid", "xirr") or ret_bad("hid", "twr") or trades_bad("hid")


def r7():
    for which in ("vis", "hid"):
        (rep, md), _o = got(which)
        low = md.lower()
        for k in MONEY:
            s = str(c2(Decimal(str(rep[k]))))
            if s not in md:
                return f"{k} {s} not in REPORT.md ({which})"
        for k in ("xirr", "twr"):
            if f"{rep[k]:.4f}" not in md:
                return f"{k} {rep[k]:.4f} not in REPORT.md ({which})"
        for t in rep["rebalance"]:
            if not any(t["ticker"] in ln and re.search(r"(?<![\d.])" + str(t["shares"]) + r"(?![\d.])", ln) for ln in md.splitlines()):
                return f"trade {t} not on one line of REPORT.md ({which})"
        if not re.search(r"^#+\s*assumptions\s*:?\s*$", md, re.I | re.M):
            return "no Assumptions heading"
        if "not financial advice" not in low:
            return "no 'not financial advice' line"
    return None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
