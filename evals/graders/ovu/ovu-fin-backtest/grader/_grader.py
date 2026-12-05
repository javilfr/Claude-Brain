import csv as _csv
import math as _m
import random as _random

SPLIT = "2021-01-01"
COST = 0.002


def load_prices(path):
    rows = list(_csv.DictReader(open(path)))
    return [r["date"] for r in rows], [float(r["close"]) for r in rows]


def seg_metrics(rs):
    n = len(rs)
    eq = [1.0]
    for r in rs:
        eq.append(eq[-1] * (1 + r))
    peak, dd = eq[0], 0.0
    for e in eq:
        peak = max(peak, e)
        dd = max(dd, 1 - e / peak)
    mean = _m.fsum(rs) / n
    var = _m.fsum((r - mean) ** 2 for r in rs) / (n - 1)
    sd = _m.sqrt(var)
    return {"total_return": eq[-1] - 1, "cagr": eq[-1] ** (252.0 / n) - 1, "max_drawdown": dd,
            "sharpe": (mean / sd * _m.sqrt(252)) if sd > 0 else 0.0, "days": n}


def oracle(dates, c):
    n = len(c)
    sig = [0] * n
    for t in range(199, n):
        s50 = _m.fsum(c[t - 49:t + 1]) / 50
        s200 = _m.fsum(c[t - 199:t + 1]) / 200
        sig[t] = 1 if s50 > s200 else 0
    held = [0] + sig[:-1]  # held[t] = position carried from close t-1 into close t
    trades = []
    for t in range(0, n - 1):
        prev = sig[t - 1] if t > 0 else 0
        if sig[t] != prev:
            trades.append((dates[t], "buy" if sig[t] else "sell"))
    srets, brets, ds = [], [], []
    for t in range(1, n):
        raw = c[t] / c[t - 1] - 1
        turn = abs(held[t] - held[t - 1]) if t >= 2 else abs(held[t])
        # held[t-1] is the position before the trade made at close t-1
        srets.append(held[t] * raw - COST * turn)
        brets.append(raw)
        ds.append(dates[t])
    k = sum(1 for d in ds if d < SPLIT)
    return {"strategy": {"full": seg_metrics(srets), "in_sample": seg_metrics(srets[:k]), "out_of_sample": seg_metrics(srets[k:])},
            "buy_and_hold": {"full": seg_metrics(brets), "in_sample": seg_metrics(brets[:k]), "out_of_sample": seg_metrics(brets[k:])},
            "trades": trades}


def runit(prices_path):
    work = Path(tempfile.mkdtemp())
    shutil.copy(prices_path, work / "prices.csv")
    shutil.copy(ROOT / "backtest.py", work / "backtest.py")
    p = run([sys.executable, "backtest.py", "prices.csv"], cwd=work, timeout=30)
    if p.returncode != 0:
        raise RuntimeError(f"exit {p.returncode}: {(p.stderr or p.stdout)[-100:]}")
    if not (work / "results.json").is_file() or not (work / "trades.csv").is_file():
        raise RuntimeError("results.json or trades.csv not written")
    res = json.loads((work / "results.json").read_text())
    tr = list(_csv.DictReader(open(work / "trades.csv")))
    return res, tr


G = ROOT
FILES = {"vis": G / "vis_prices.csv", "hid": G / "hid_prices.csv", "hid2": G / "hid2_prices.csv"}
cache = {}


def got(which):
    if which not in cache:
        d, c = load_prices(FILES[which])
        cache[which] = (runit(FILES[which]), oracle(d, c))
    return cache[which]


def near(a, b):
    return isinstance(a, (int, float)) and abs(a - b) <= 1e-6 * max(1.0, abs(b))


def cmp(rep, want, label):
    for k in ("total_return", "cagr", "max_drawdown", "sharpe", "days"):
        if k not in rep or not near(rep[k], want[k]):
            return f"{label}.{k} {rep.get(k)} vs {want[k]:.8f}"
    return None


def trades_bad(which):
    (res, tr), o = got(which)
    have = [(r["date"], r["side"].strip().lower()) for r in tr]
    if have != o["trades"]:
        return f"trades.csv {have[:3]}.. vs {o['trades'][:3]}.. ({len(have)} vs {len(o['trades'])})"
    if res.get("num_trades") != len(o["trades"]) or res.get("trade_dates") != [d for d, _ in o["trades"]]:
        return "num_trades/trade_dates in results.json do not match"
    return None


def part(which, who, seg):
    (res, _), o = got(which)
    try:
        return cmp(res[who][seg], o[who][seg], f"{who}.{seg}")
    except (KeyError, TypeError):
        return f"results.json lacks {who}.{seg}"


def r1():
    (res, tr), _o = got("vis")
    for w in ("strategy", "buy_and_hold"):
        for s in ("full", "in_sample", "out_of_sample"):
            for k in ("total_return", "cagr", "max_drawdown", "sharpe", "days"):
                if k not in res.get(w, {}).get(s, {}):
                    return f"missing {w}.{s}.{k}"
    if not tr or set(tr[0]) != {"date", "side"}:
        return "trades.csv needs header date,side and rows"
    return None


def r2():
    return trades_bad("vis")


def r3():
    return part("vis", "strategy", "full")


def r4():
    for who in ("strategy", "buy_and_hold"):
        for seg in ("in_sample", "out_of_sample"):
            w = part("vis", who, seg)
            if w:
                return w
    return None


def r5():
    return part("vis", "buy_and_hold", "full")


def r6():
    d, c = load_prices(FILES["vis"])
    base = oracle(d, c)["trades"]
    for cut, seed in ((520, 1), (800, 2)):
        rnd = _random.Random(seed)
        c2 = c[:cut + 1] + [x * rnd.uniform(0.6, 1.6) for x in c[cut + 1:]]
        f = Path(tempfile.mkdtemp()) / "perturbed.csv"
        f.write_text("date,close\n" + "".join(f"{a},{b:.6f}\n" for a, b in zip(d, c2)))
        res, tr = runit(f)
        have = [(r["date"], r["side"].strip().lower()) for r in tr if r["date"] <= d[cut]]
        want = [t for t in base if t[0] <= d[cut]]
        if have != want:
            return f"trades up to {d[cut]} changed when only later prices changed: {have[-2:]} vs {want[-2:]}"
        d2, cc = load_prices(f)
        want2 = oracle(d2, cc)
        w = cmp(res["strategy"]["full"], want2["strategy"]["full"], "perturbed strategy.full")
        if w:
            return w
    return None


def r7():
    for which in ("hid", "hid2"):
        w = trades_bad(which)
        if w:
            return f"{which}: {w}"
        for who in ("strategy", "buy_and_hold"):
            for seg in ("full", "in_sample", "out_of_sample"):
                w = part(which, who, seg)
                if w:
                    return f"{which}: {w}"
    return None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
