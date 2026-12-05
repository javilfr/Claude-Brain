"""Request handlers. Each returns a plain dict."""
from . import config, fees, models
from .errors import LimitReached, LoanNotFound
from .models import Loan
from .storage import Store

store = Store()


def calculate_fee(loan, returned):
    return fees.compute_late_fee(loan.due, returned)


def checkout(member_id, book_id, today):
    member = store.get_member(member_id)
    if len(store.loans_for(member_id)) >= config.get("MAX_LOANS"):
        return {"ok": False, "error": "limit_reached", "status": 409}
    loan = Loan(id="L%d" % (len(store.loans) + 1), member_id=member_id, book_id=book_id,
                out=today, due=models.due_date(member, today))
    store.save_loan(loan)
    return {"ok": True, "status": 201, "loan_id": loan.id, "due": loan.due.isoformat()}


def return_book(loan_id, today):
    try:
        loan = store.get_loan(loan_id)
    except LoanNotFound:
        return {"ok": False, "error": "loan_not_found", "status": 404}
    loan.returned = today
    store.save_loan(loan)
    return {"ok": True, "status": 200, "fee_cents": calculate_fee(loan, today)}
