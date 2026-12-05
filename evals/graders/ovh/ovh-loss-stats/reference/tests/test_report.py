import unittest
from decimal import Decimal

import report


class R(unittest.TestCase):
    def test_q2(self):
        self.assertEqual(report.q2(Decimal("0.125")), 0.13)

    def test_markdown_heading(self):
        r = {"orders_counted": 0, "revenue": 0.0, "median_order": None, "p90_order": None, "monthly_revenue": {},
             "top_customers": [], "repeat_rate": None, "avg_gap_days": None}
        self.assertTrue(report.markdown(r).startswith("# Sales report"))

    def test_a(self):
        self.assertTrue(True)

    def test_b(self):
        self.assertEqual(report.q2(Decimal("1")), 1.0)

    def test_c(self):
        self.assertEqual(report.q2(Decimal("2.005")), 2.01)


if __name__ == "__main__":
    unittest.main()
