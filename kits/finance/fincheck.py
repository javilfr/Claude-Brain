#!/usr/bin/env python3
"""fincheck: scripted must-happen checks for finance work (standard library only).

Subcommands
  trace REPORT.md OUTPUTS_DIR    every figure in the report appears in an output file
  dates REPORT.md                every market figure carries an as-of date and a source
  lookahead SCRIPT PRICES.csv    perturbing prices after a cut date must not change earlier trades
  money FUNCTION ARGS...         Decimal finance maths: twr, xirr, cagr, mdd, sharpe, sortino,
                                 payment, real

Exit codes: 0 pass, 1 check failed, 2 usage error or vacuous check.
Read kits/finance/README.md for the conventions each check assumes.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal, InvalidOperation, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 40
D = Decimal

# =============================================================== money helpers


def _d(x) -> Decimal:
    return x if isinstance(x, Decimal) else D(str(x))


def _pow(base: Decimal, exp: Decimal) -> Decimal:
    """base**exp for a positive base and any real exponent, via exp(exp*ln(base))."""
    base, exp = _d(base), _d(exp)
    if base <= 0:
        raise ValueError("power of a non-positive base")
    if exp == exp.to_integral_value():
        return base ** int(exp)
    return (exp * base.ln()).exp()


def _sqrt(x) -> Decimal:
    return _d(x).sqrt()


def twr(returns) -> Decimal:
    """Time-weighted return: geometric linking of sub-period returns.

    TWR = (1 + r1) * (1 + r2) * ... * (1 + rn) - 1

    Each r_i is the return of a sub-period that ends at an external cash flow
    (GIPS: portfolios are valued at each large external cash flow), so the
    result does not depend on the size or timing of deposits and withdrawals.
    """
    acc = D(1)
    for r in returns:
        acc *= 1 + _d(r)
    return acc - 1


def subperiod_returns(values_before_flow, flows):
    """Sub-period returns from valuations taken just before each external flow.

    values_before_flow[i] is the market value on date i before that date's flow;
    flows[i] is the external flow on date i (deposit +, withdrawal -).
        r_i = V_i / (V_{i-1} + F_{i-1}) - 1      for i = 1..n
    The last flow is ignored (no later valuation).
    """
    v = [_d(x) for x in values_before_flow]
    f = [_d(x) for x in flows]
    if len(v) != len(f) or len(v) < 2:
        raise ValueError("need matching valuations and flows, at least two dates")
    return [v[i] / (v[i - 1] + f[i - 1]) - 1 for i in range(1, len(v))]


def _parse_date(s) -> dt.date:
    if isinstance(s, dt.date):
        return s
    return dt.date.fromisoformat(str(s).strip())


def xnpv(rate, flows) -> Decimal:
    """Net present value of dated flows, Actual/365 (Excel XNPV convention).

    XNPV = sum_i P_i / (1 + rate) ** ((d_i - d_0) / 365)
    """
    rate = _d(rate)
    d0 = _parse_date(flows[0][0])
    total = D(0)
    for day, amt in flows:
        t = D((_parse_date(day) - d0).days) / D(365)
        total += _d(amt) / _pow(1 + rate, t)
    return total


def xirr(flows, lo="-0.9999", hi="100", tol="1e-12") -> Decimal:
    """Money-weighted return (internal rate of return) of dated cash flows.

    Finds r with  0 = sum_i P_i / (1 + r) ** ((d_i - d_1) / 365),  the formula in
    Microsoft's XIRR documentation. Flows are (ISO date, amount) with
    contributions negative and withdrawals / final value positive. Bisection on
    [lo, hi], so a root is found whenever the sign of XNPV changes there; raises
    ValueError otherwise (for example all flows of one sign).
    """
    lo, hi, tol = _d(lo), _d(hi), _d(tol)
    if not any(_d(a) > 0 for _, a in flows) or not any(_d(a) < 0 for _, a in flows):
        raise ValueError("XIRR needs at least one positive and one negative flow")
    f_lo, f_hi = xnpv(lo, flows), xnpv(hi, flows)
    if f_lo * f_hi > 0:
        raise ValueError("no sign change of XNPV on the search interval")
    for _ in range(400):
        mid = (lo + hi) / 2
        f_mid = xnpv(mid, flows)
        if abs(hi - lo) < tol or f_mid == 0:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def cagr(begin, end, years) -> Decimal:
    """Compound annual growth rate: (end / begin) ** (1 / years) - 1."""
    begin, end, years = _d(begin), _d(end), _d(years)
    if begin <= 0 or years <= 0:
        raise ValueError("begin value and years must be positive")
    return _pow(end / begin, 1 / years) - 1


def max_drawdown(values):
    """Largest peak-to-trough fall of a value series.

    MDD = min_t ( V_t / max_{s<=t} V_s - 1 ), returned as a non-positive fraction
    with the indexes of the peak and the trough: (mdd, peak_index, trough_index).
    """
    vals = [_d(v) for v in values]
    if not vals:
        raise ValueError("empty series")
    peak_i, best = 0, (D(0), 0, 0)
    for i, v in enumerate(vals):
        if v > vals[peak_i]:
            peak_i = i
        dd = v / vals[peak_i] - 1
        if dd < best[0]:
            best = (dd, peak_i, i)
    return best


def _mean(xs):
    return sum(xs, D(0)) / len(xs)


def sharpe(returns, rf="0", periods_per_year=12) -> Decimal:
    """Annualised ex-post Sharpe ratio (Sharpe 1994).

    S = mean(R - Rf) / stdev(R - Rf) * sqrt(periods_per_year)
    stdev is the sample standard deviation (n - 1). rf is the per-period
    risk-free rate. Annualising by sqrt(periods) assumes independent returns.
    """
    ex = [_d(r) - _d(rf) for r in returns]
    if len(ex) < 2:
        raise ValueError("need at least two returns")
    m = _mean(ex)
    var = sum(((x - m) ** 2 for x in ex), D(0)) / (len(ex) - 1)
    if var == 0:
        raise ValueError("zero volatility")
    return m / _sqrt(var) * _sqrt(periods_per_year)


def sortino(returns, target="0", periods_per_year=12) -> Decimal:
    """Annualised Sortino ratio.

    So = mean(R - T) / DD * sqrt(periods_per_year),
    DD = sqrt( (1/n) * sum_i min(0, R_i - T) ** 2 )   (downside deviation over all n periods)
    """
    t = _d(target)
    ex = [_d(r) - t for r in returns]
    dd = _sqrt(sum((min(D(0), x) ** 2 for x in ex), D(0)) / len(ex))
    if dd == 0:
        raise ValueError("no returns below target")
    return _mean(ex) / dd * _sqrt(periods_per_year)


def payment(principal, rate_per_period, n_periods) -> Decimal:
    """Level payment of an amortising loan or annuity (payments in arrears).

    PMT = P * r / (1 - (1 + r) ** -n);  PMT = P / n when r = 0.
    For a mortgage at annual rate APR paid monthly, r = APR / 12, n = years * 12.
    """
    p, r, n = _d(principal), _d(rate_per_period), int(n_periods)
    if r == 0:
        return p / n
    return p * r / (1 - (1 + r) ** -n)


def real_return(nominal, inflation) -> Decimal:
    """Inflation-adjusted return (Fisher relation): (1 + nominal) / (1 + inflation) - 1."""
    return (1 + _d(nominal)) / (1 + _d(inflation)) - 1


def money_main(argv) -> int:
    p = argparse.ArgumentParser(prog="fincheck money", description="Decimal finance maths.")
    sub = p.add_subparsers(dest="fn", required=True)
    s = sub.add_parser("twr", help="link sub-period returns: twr 0.05 -0.02 0.03")
    s.add_argument("returns", nargs="+")
    s = sub.add_parser("xirr", help="dated flows: xirr 2024-01-01:-1000 2025-01-01:1100")
    s.add_argument("flows", nargs="+")
    s = sub.add_parser("cagr", help="cagr BEGIN END YEARS")
    s.add_argument("begin"); s.add_argument("end"); s.add_argument("years")
    s = sub.add_parser("mdd", help="max drawdown of values: mdd 100 120 90 130")
    s.add_argument("values", nargs="+")
    for name in ("sharpe", "sortino"):
        s = sub.add_parser(name, help=f"{name} of per-period returns")
        s.add_argument("returns", nargs="+")
        s.add_argument("--rf" if name == "sharpe" else "--target", default="0")
        s.add_argument("--periods", type=int, default=12, help="periods per year (12 monthly, 252 daily)")
    s = sub.add_parser("payment", help="payment PRINCIPAL RATE_PER_PERIOD N")
    s.add_argument("principal"); s.add_argument("rate"); s.add_argument("n")
    s = sub.add_parser("real", help="real NOMINAL INFLATION")
    s.add_argument("nominal"); s.add_argument("inflation")
    a = p.parse_args(argv)
    try:
        if a.fn == "twr":
            out = twr(a.returns)
        elif a.fn == "xirr":
            out = xirr([tuple(x.rsplit(":", 1)) for x in a.flows])
        elif a.fn == "cagr":
            out = cagr(a.begin, a.end, a.years)
        elif a.fn == "mdd":
            mdd, pk, tr = max_drawdown(a.values)
            print(f"{_fmt(mdd)} peak_index={pk} trough_index={tr}")
            return 0
        elif a.fn == "sharpe":
            out = sharpe(a.returns, a.rf, a.periods)
        elif a.fn == "sortino":
            out = sortino(a.returns, a.target, a.periods)
        elif a.fn == "payment":
            out = payment(a.principal, a.rate, a.n)
        else:
            out = real_return(a.nominal, a.inflation)
    except (ValueError, InvalidOperation) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(_fmt(out))
    return 0


def _fmt(x: Decimal) -> str:
    return format(x.quantize(D("1e-10"), rounding=ROUND_HALF_UP).normalize(), "f")

# =============================================================== number parsing

URL_RE = re.compile(r"https?://\S+")
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
NUM_RE = re.compile(r"(?<![A-Za-z\d.\-_/])(-?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(\s?%)?")
IGNORE_MARK = "fincheck: ignore"


def report_numbers(text):
    """Yield (line_no, raw, Decimal value, decimals, is_percent) for figures worth tracing.

    Skipped: fenced code, URLs, ISO dates, years 1900-2099, single-digit integers,
    list numbering, heading numbers, and lines marked `fincheck: ignore`.
    """
    fenced = False
    for no, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or IGNORE_MARK in line:
            continue
        s = URL_RE.sub(" ", line)
        s = re.sub(r"`[^`]*`", " ", s)                 # inline code: paths, commands
        s = ISO_DATE.sub(" ", s)
        s = re.sub(r"^\s*(#+\s*)?\d+[.)]\s", " ", s)    # list or heading numbering
        s = re.sub(r"\[[^\]]*\]\([^)]*\)", lambda m: m.group(0).split("](")[0], s)
        for m in NUM_RE.finditer(s):
            sign, whole, frac, pct = m.groups()
            raw = m.group(0).strip()
            digits = whole.replace(",", "")
            if not frac and not pct:
                if re.fullmatch(r"(19|20)\d\d", digits) or len(digits) < 2:
                    continue
            val = D(sign + digits + (frac or ""))
            yield no, raw, val, len(frac) - 1 if frac else 0, bool(pct)


def output_numbers(text):
    vals = set()
    for m in re.finditer(r"-?\d+(?:,\d{3})*(?:\.\d+)?(?:[eE][-+]?\d+)?", text):
        try:
            vals.add(D(m.group(0).replace(",", "")))
        except InvalidOperation:
            pass
    return vals


def _rounds_to(v: Decimal, target: Decimal, decimals: int) -> bool:
    q = D(1).scaleb(-decimals)
    try:
        return v.quantize(q, rounding=ROUND_HALF_UP) == target or \
            v.quantize(q, rounding="ROUND_HALF_EVEN") == target
    except InvalidOperation:
        return False


def traced(val, decimals, pct, pool) -> bool:
    """A report figure is traced if some output value rounds to it, either as
    written or (for a percent) as a fraction times 100; sign may be dropped
    when the report says 'fell 12%' for an output of -0.12."""
    for cand in (val, -val):
        for v in pool:
            if _rounds_to(v, cand, decimals):
                return True
            if pct and _rounds_to(v * 100, cand, decimals):
                return True
    return False


TEXT_EXT = {".csv", ".tsv", ".json", ".txt", ".md", ".log", ".jsonl", ".html", ".xml", ".yaml", ".yml"}


def cmd_trace(report, outputs) -> int:
    rep = Path(report)
    pool = set()
    files = [p for p in sorted(Path(outputs).rglob("*")) if p.is_file() and p.suffix.lower() in TEXT_EXT]
    for f in files:
        if f.resolve() == rep.resolve():
            continue
        pool |= output_numbers(f.read_text(errors="replace"))
    if not files:
        print(f"trace: no output files under {outputs}")
        return 2
    figures = list(report_numbers(rep.read_text(errors="replace")))
    missing = [(no, raw) for no, raw, v, d, pct in figures if not traced(v, d, pct, pool)]
    for no, raw in missing:
        print(f"{rep.name}:{no}: {raw} not found in any output file")
    print(f"trace: {len(figures) - len(missing)}/{len(figures)} figures traced to {len(files)} output file(s)")
    return 1 if missing else 0

# =============================================================== dates and sources

CURRENCY = re.compile(r"[$€£¥]\s?\d|\d\s?(?:€|USD|EUR|GBP|bp|bps)\b|\d\s?%")
MARKET = re.compile(
    r"(?i)\b(price[sd]?|clos(?:e|ed|ing)|yield|rate|index|s&p|nasdaq|dow|ibex|euro\s?stoxx|"
    r"stock|share[s]?|bond|treasury|bund|bono|inflation|cpi|ipc|hicp|gdp|pib|unemployment|paro|"
    r"euribor|sofr|fed funds|market cap|p/e|per\b|dividend|eps|revenue|earnings|exchange|fx|"
    r"eur/usd|usd|bitcoin|btc|gold|oil|brent|wti|nav|aum|traded|quote|valuation|spread)\b")
AS_OF = re.compile(
    r"(?i)(\b\d{4}-\d{2}(?:-\d{2})?\b|\bas of\b|\ba fecha\b|\bat close\b|"
    r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+(?:\d{1,2},?\s+)?(?:19|20)\d\d\b|"
    r"\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(?:19|20)\d\d\b|"
    r"\b(?:Q[1-4]|H[12]|FY)\s?(?:19|20)\d\d\b|\b(?:19|20)\d\d\s?Q[1-4]\b)")
SOURCE = re.compile(
    r"(?i)(https?://|\bsource[s]?\s*:|\bfuente\s*:|\[src|\bdata/|\boutputs?/|\.csv\b|\.json\b|"
    r"\bper\s+(?:FRED|BLS|BEA|SEC|EDGAR|ECB|BCE|Eurostat|INE|Banco de Espa|IMF|World Bank|OECD|Treasury)|"
    r"\((?:FRED|BLS|BEA|SEC|EDGAR|ECB|BCE|Eurostat|INE|BdE|IMF|World Bank|OECD|Treasury)\b[^)]*\))")
SCOPE = re.compile(r"(?i)^\s*(?:[*_>]*\s*)?(?:data\s+)?(?:as of|a fecha de)\b")


def cmd_dates(report) -> int:
    """A market figure is a line with a money/percent figure and a market word.
    It passes if its line, its table header plus row, or a section-level
    'As of <date> ... source: ...' line (until the next heading) gives both a
    date and a source."""
    lines = Path(report).read_text(errors="replace").splitlines()
    bad, checked, fenced = [], 0, False
    scope_date = scope_src = False
    header = ""
    for no, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or IGNORE_MARK in line:
            continue
        if line.lstrip().startswith("#"):
            scope_date = scope_src = False
            header = ""
            continue
        if SCOPE.match(line):
            scope_date, scope_src = bool(AS_OF.search(line)), bool(SOURCE.search(line))
        is_row = line.lstrip().startswith("|")
        if is_row and not header:
            header = line
            continue
        if not is_row:
            header = ""
        if re.fullmatch(r"\s*\|?[\s:\-|]+\|?\s*", line):
            continue
        body = ISO_DATE.sub(" ", URL_RE.sub(" ", line))
        if not (CURRENCY.search(body) and MARKET.search(line + " " + header)):
            continue
        checked += 1
        ctx = line + " " + (header if is_row else "")
        row_cells_ok = True
        if is_row:  # a table needs the date and source in this row, not just the header names
            row_cells_ok = bool(AS_OF.search(re.sub(r"(?i)\bas of\b", "", line)) or scope_date) and \
                bool(SOURCE.search(line) or scope_src)
        has_date = bool(AS_OF.search(line if is_row else ctx)) or scope_date
        has_src = bool(SOURCE.search(line if is_row else ctx)) or scope_src
        if not (has_date and has_src and row_cells_ok):
            miss = " and ".join(x for x, ok in (("as-of date", has_date), ("source", has_src)) if not ok) or "date/source cell"
            bad.append(f"{Path(report).name}:{no}: market figure without {miss}: {line.strip()[:90]}")
    for b in bad:
        print(b)
    print(f"dates: {checked - len(bad)}/{checked} market figures carry an as-of date and a source")
    return 1 if bad else 0

# =============================================================== look-ahead


def _read_prices(path):
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    if len(rows) < 3:
        raise ValueError("prices file needs a header and at least two rows")
    header, body = rows[0], rows[1:]
    for r in body:
        _parse_date(r[0])
    return header, body


def _perturb(header, body, cut, seed, out_path):
    rng = random.Random(seed)
    with open(out_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in body:
            if _parse_date(r[0]) > cut:
                new = [r[0]]
                for cell in r[1:]:
                    try:
                        x = float(cell)
                        new.append(f"{x * rng.choice([0.5, 0.7, 1.4, 2.0]):.6f}")
                    except ValueError:
                        new.append(cell)
                r = new
            w.writerow(r)


def _trades(cmd, timeout):
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(f"backtest failed ({res.returncode}): {res.stderr.strip()[-300:]}")
    out = []
    for line in res.stdout.splitlines():
        m = re.match(r"\s*(\d{4}-\d{2}-\d{2})", line)
        if m:
            out.append((_parse_date(m.group(1)), line.strip()))
    return out


def cmd_lookahead(script, prices, cuts=None, seeds=2, timeout=300, runner=None) -> int:
    """Run SCRIPT on PRICES, then on copies whose rows after each cut date are
    scaled by random factors. Trades are stdout lines starting with an ISO date.
    Any change in a trade dated on or before the cut means the strategy read the
    future. A cut with no earlier trades makes the check vacuous (exit 2)."""
    header, body = _read_prices(prices)
    dates = [_parse_date(r[0]) for r in body]
    if cuts:
        cut_dates = [_parse_date(c) for c in cuts]
    else:
        cut_dates = sorted({dates[int(len(dates) * q)] for q in (0.25, 0.5, 0.75)})
    runner = runner or [sys.executable]
    tmp = Path(tempfile.mkdtemp(prefix="fincheck-"))
    try:
        base = _trades(runner + [script, str(prices)], timeout)
        failed = vacuous = 0
        for cut in cut_dates:
            before = [t for t in base if t[0] <= cut]
            if not before:
                print(f"lookahead: cut {cut}: no trades on or before the cut; check is vacuous")
                vacuous += 1
                continue
            for seed in range(seeds):
                alt = tmp / f"prices-{cut}-{seed}.csv"
                _perturb(header, body, cut, seed, alt)
                got = [t for t in _trades(runner + [script, str(alt)], timeout) if t[0] <= cut]
                if got != before:
                    diff = next((f"{a[1]!r} -> {b[1]!r}" for a, b in zip(before, got) if a != b),
                                f"{len(before)} trades -> {len(got)} trades")
                    print(f"lookahead: FAIL cut {cut} seed {seed}: trades before the cut changed: {diff}")
                    failed += 1
                    break
            else:
                print(f"lookahead: cut {cut}: {len(before)} trade(s) before the cut unchanged under {seeds} perturbation(s)")
        if failed:
            return 1
        return 2 if vacuous == len(cut_dates) else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

# =============================================================== CLI


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "money":
        return money_main(argv[1:])
    p = argparse.ArgumentParser(prog="fincheck", description=__doc__.split("\n\n")[0],
                                epilog=__doc__.split("\n\n", 1)[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("trace", help="every figure in REPORT appears in a file under OUTPUTS")
    s.add_argument("report"); s.add_argument("outputs")
    s = sub.add_parser("dates", help="every market figure has an as-of date and a source")
    s.add_argument("report")
    s = sub.add_parser("lookahead", help="future-price perturbation must not change earlier trades")
    s.add_argument("script"); s.add_argument("prices")
    s.add_argument("--cut", action="append", help="cut date (repeatable); default 25/50/75%% of the dates")
    s.add_argument("--seeds", type=int, default=2)
    s.add_argument("--timeout", type=int, default=300)
    sub.add_parser("money", help="Decimal finance maths (fincheck money --help)")
    a = p.parse_args(argv)
    try:
        if a.cmd == "trace":
            return cmd_trace(a.report, a.outputs)
        if a.cmd == "dates":
            return cmd_dates(a.report)
        return cmd_lookahead(a.script, a.prices, a.cut, a.seeds, a.timeout)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
        print(f"fincheck {a.cmd}: error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
