"""Reminder messages. Does not touch storage: callers pass loans in."""
from .models import Loan
from .utils import fmt_money


def reminder(loan: Loan, fee_cents=0):
    text = "Book %s is due %s." % (loan.book_id, loan.due.isoformat())
    if fee_cents:
        text += " Late fee so far: " + fmt_money(fee_cents)
    return text
