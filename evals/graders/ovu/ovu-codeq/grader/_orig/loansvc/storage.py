"""JSON-file storage for loans and members."""
import json
import os

from . import config
from .errors import LoanNotFound, StorageBusy
from .models import Loan, Member
from .retry import with_retry


class Store:
    def __init__(self, path=None):
        self.path = path or config.get("DB_PATH")
        self.loans = {}
        self.members = {}
        self.busy_count = 0  # tests set this to simulate a locked file

    def add_member(self, member):
        self.members[member.id] = member

    def get_member(self, member_id):
        return self.members[member_id]

    def get_loan(self, loan_id):
        try:
            return self.loans[loan_id]
        except KeyError:
            raise LoanNotFound(loan_id)

    def loans_for(self, member_id):
        return [l for l in self.loans.values() if l.member_id == member_id and l.returned is None]

    def _write(self):
        if self.busy_count > 0:
            self.busy_count -= 1
            raise StorageBusy(self.path)
        if self.path != ":memory:" and os.path.isdir(os.path.dirname(self.path) or "."):
            with open(self.path, "w") as f:
                json.dump({k: str(v) for k, v in self.loans.items()}, f)

    def save_loan(self, loan):
        self.loans[loan.id] = loan
        with_retry(self._write)
        return loan
