"""Reports over stored loans."""
from . import storage
from .utils import fmt_money
from .fees import compute_late_fee


def overdue(store, today):
    return [l for l in store.loans.values() if l.returned is None and l.due < today]


def outstanding_fees(store, today):
    total = sum(compute_late_fee(l.due, today) for l in overdue(store, today))
    return fmt_money(total)


def new_store(path=None):
    return storage.Store(path)
