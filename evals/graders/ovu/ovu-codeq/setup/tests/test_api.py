import os
import unittest
from datetime import date

os.environ["LOANSVC_PROFILE"] = "test"
from loansvc import api, config
from loansvc.models import Member


class ApiTests(unittest.TestCase):
    def setUp(self):
        config.reset()
        api.store.loans.clear()
        api.store.add_member(Member("m1", "Ann"))

    def test_checkout_and_return(self):
        r = api.checkout("m1", "b1", date(2024, 1, 1))
        self.assertEqual(r["status"], 201)
        self.assertEqual(api.return_book(r["loan_id"], date(2024, 1, 20))["fee_cents"], 50)

    def test_unknown_loan(self):
        self.assertEqual(api.return_book("nope", date(2024, 1, 1))["status"], 404)
