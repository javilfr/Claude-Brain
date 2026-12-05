"""Overrides used when LOANSVC_PROFILE=test."""

OVERRIDES = {
    "DAILY_FEE_CENTS": 10,
    "MAX_RETRIES": 2,
    "DB_PATH": ":memory:",
}
