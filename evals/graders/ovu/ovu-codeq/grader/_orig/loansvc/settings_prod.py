"""Production overrides, applied on top of config.DEFAULTS."""

OVERRIDES = {
    "DAILY_FEE_CENTS": 40,
    "MAX_FEE_CENTS": 1500,
    "DB_PATH": "/var/lib/loansvc/loans.json",
}
