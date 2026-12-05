import os
import unittest
from datetime import date

os.environ["LOANSVC_PROFILE"] = "test"
from loansvc import config, fees


class FeeTests(unittest.TestCase):
    def setUp(self):
        config.reset()

    def test_on_time(self):
        self.assertEqual(fees.compute_late_fee(date(2024, 1, 10), date(2024, 1, 10)), 0)

    def test_late(self):
        self.assertEqual(fees.compute_late_fee(date(2024, 1, 10), date(2024, 1, 13)), 30)
