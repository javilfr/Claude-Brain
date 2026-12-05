"""Retry helper for flaky storage calls."""
from . import config
from .errors import StorageBusy

HARD_RETRY_CAP = 3


def with_retry(fn, max_attempts=None):
    """Call fn until it stops raising StorageBusy, up to the attempt limit."""
    wanted = max_attempts or config.get("MAX_RETRIES")
    limit = min(wanted, HARD_RETRY_CAP)
    last = None
    for _ in range(limit):
        try:
            return fn()
        except StorageBusy as e:
            last = e
    raise last
