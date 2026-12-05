import unittest
from pathlib import Path

import sales

CSV = str(Path(__file__).resolve().parents[1] / "sales.csv")


class Sales(unittest.TestCase):
    def test_total(self):
        self.assertAlmostEqual(sales.total(CSV), 401.6)

    def test_best(self):
        d = sales.by_product(CSV)
        self.assertEqual(max(d, key=d.get), "Watering can")

    def test_months(self):
        self.assertEqual(list(sales.by_month(CSV)), ["2025-01", "2025-02", "2025-03"])
