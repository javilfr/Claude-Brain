"""Configuration for loansvc.

DEFAULTS holds the built-in values. A profile module (settings_prod or
settings_test) can override them; the profile comes from the LOANSVC_PROFILE
environment variable and falls back to DEFAULTS["PROFILE"].
"""
import os

DEFAULTS = {
    "PROFILE": "prod",
    "LOAN_DAYS": 14,
    "MAX_LOANS": 3,
    "DAILY_FEE_CENTS": 25,
    "MAX_FEE_CENTS": 1000,
    "MAX_RETRIES": 5,
    "DB_PATH": "loans.json",
}

_cache = {}


def load(profile=None):
    cfg = dict(DEFAULTS)
    profile = profile or os.environ.get("LOANSVC_PROFILE", DEFAULTS["PROFILE"])
    if profile == "prod":
        from . import settings_prod
        cfg.update(settings_prod.OVERRIDES)
    elif profile == "test":
        from . import settings_test
        cfg.update(settings_test.OVERRIDES)
    cfg["PROFILE"] = profile
    return cfg


def get(key):
    if not _cache:
        _cache.update(load())
    return _cache[key]


def reset():
    _cache.clear()
