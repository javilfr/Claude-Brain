"""Date-range helpers; a range is (start, end), both dates inclusive."""
import calendar
import datetime as _dt

_DAY = _dt.timedelta(1)


def _valid(rng):
    start, end = rng
    if start > end:
        raise ValueError("range starts after it ends")
    return start, end


def days_inclusive(start, end):
    return max(0, (end - start).days + 1)


def overlap(a, b):
    (s1, e1), (s2, e2) = _valid(a), _valid(b)
    s, e = max(s1, s2), min(e1, e2)
    return (s, e) if s <= e else None


def merge(ranges):
    items = sorted(_valid(r) for r in ranges)
    merged = []
    for start, end in items:
        if merged and start - merged[-1][1] <= _DAY:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def add_months(d, n):
    index = (d.year * 12 + d.month - 1) + n
    year, month0 = index // 12, index % 12
    days_there = calendar.monthrange(year, month0 + 1)[1]
    return _dt.date(year, month0 + 1, d.day if d.day <= days_there else days_there)


def business_days(start, end):
    span = days_inclusive(start, end)
    return sum(1 for i in range(span) if (start + _dt.timedelta(i)).weekday() <= 4)


def split_by_month(start, end):
    pieces = []
    while start <= end:
        month_end = _dt.date(start.year, start.month, calendar.monthrange(start.year, start.month)[1])
        pieces.append((start, min(month_end, end)))
        start = month_end + _DAY
    return pieces


def gaps(ranges, start, end):
    if end < start:
        return []
    free, cursor = [], start
    for s, e in merge(ranges):
        if s > cursor:
            free.append((cursor, min(s - _DAY, end)))
        cursor = max(cursor, e + _DAY)
        if cursor > end:
            return free
    if cursor <= end:
        free.append((cursor, end))
    return free
