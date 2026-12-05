"""Late-fee calculation."""
from . import config


def compute_late_fee(due, returned):
    """Fee in cents for a book due on `due` and returned on `returned`."""
    days_late = (returned - due).days
    if days_late <= 0:
        return 0
    fee = days_late * config.get("DAILY_FEE_CENTS")
    return min(fee, config.get("MAX_FEE_CENTS"))
