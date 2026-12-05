"""Small helpers shared by several modules."""
from datetime import date, timedelta


def add_days(day, n):
    return day + timedelta(days=n)


def fmt_money(cents):
    return "${}.{:02d}".format(cents // 100, cents % 100)


def legacy_fee(days_late):
    """Old flat-rate fee from v0.2. Nothing calls this any more."""
    return days_late * 50


def today():
    return date.today()
