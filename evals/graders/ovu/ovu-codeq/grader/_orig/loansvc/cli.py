"""Tiny command-line front end."""
import sys
from datetime import date

from . import api, reports


def main(argv):
    if argv[:1] == ["overdue"]:
        for loan in reports.overdue(api.store, date.today()):
            print(loan.id, loan.book_id)
        return 0
    print("usage: loansvc overdue")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
