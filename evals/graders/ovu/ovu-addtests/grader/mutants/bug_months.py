"""Date-range helpers. A range is a (start, end) tuple of datetime.date, both ends inclusive."""
import calendar
from datetime import date, timedelta

ONE_DAY = timedelta(days=1)


def _check(r):
    if r[0] > r[1]:
        raise ValueError("bad range")


def days_inclusive(start, end):
    if end < start:
        return 0
    return (end - start).days + 1


def overlap(a, b):
    _check(a)
    _check(b)
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    if lo > hi:
        return None
    return (lo, hi)


def merge(ranges):
    for r in ranges:
        _check(r)
    out = []
    for r in sorted(ranges):
        if out and r[0] <= out[-1][1] + ONE_DAY:
            if r[1] > out[-1][1]:
                out[-1] = (out[-1][0], r[1])
        else:
            out.append((r[0], r[1]))
    return out


def add_months(d, n):
    total = d.year * 12 + (d.month - 1) + n
    year = d.year + int((d.month - 1 + n) / 12)
    month = (d.month - 1 + n) % 12 + 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last))


def business_days(start, end):
    n = 0
    d = start
    while d <= end:
        if d.weekday() < 5:
            n += 1
        d += ONE_DAY
    return n


def split_by_month(start, end):
    out = []
    cur = start
    while cur <= end:
        last = date(cur.year, cur.month, calendar.monthrange(cur.year, cur.month)[1])
        stop = min(last, end)
        out.append((cur, stop))
        cur = stop + ONE_DAY
    return out


def gaps(ranges, start, end):
    if end < start:
        return []
    free = []
    cur = start
    for s, e in merge(ranges):
        if e < cur:
            continue
        if s > end:
            break
        if s > cur:
            free.append((cur, s - ONE_DAY))
        cur = max(cur, e + ONE_DAY)
    if cur <= end:
        free.append((cur, end))
    return free
