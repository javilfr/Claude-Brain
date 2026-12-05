"""Exceptions raised inside loansvc."""


class LoanError(Exception):
    """Base class for all loansvc errors."""


class LoanNotFound(LoanError):
    pass


class LimitReached(LoanError):
    pass


class StorageBusy(LoanError):
    """The data file was locked; the caller may try again."""
