"""Plain data objects."""
from dataclasses import dataclass
from datetime import date

from . import config
from .utils import add_days

STUDENT_LOAN_DAYS = 28


@dataclass
class Member:
    id: str
    name: str
    tier: str = "standard"


@dataclass
class Loan:
    id: str
    member_id: str
    book_id: str
    out: date
    due: date
    returned: date = None


def loan_days_for(member):
    """Length of the loan period for this member."""
    if member.tier == "student":
        return STUDENT_LOAN_DAYS
    return config.get("LOAN_DAYS")


def due_date(member, out):
    return add_days(out, loan_days_for(member))
