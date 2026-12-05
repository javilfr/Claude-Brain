import unittest
from review import review, savings_tax, fifo_gain

def cart(rows):
    return [dict(zip("ticker tipo participaciones precio ter_pct objetivo_pct".split(), r)) for r in rows]

def lot(t, f, n, p):
    return {"ticker": t, "fecha": f, "participaciones": n, "precio_compra": p}

class T(unittest.TestCase):
    def test_brackets(self):
        self.assertAlmostEqual(savings_tax(6000), 1140)
        self.assertAlmostEqual(savings_tax(10000), 1140 + 840)
        self.assertEqual(savings_tax(0), 0)

    def test_fifo_uses_oldest_first(self):
        lots = [{"fecha": "2022", "participaciones": 10, "precio_compra": 90},
                {"fecha": "2019", "participaciones": 10, "precio_compra": 50}]
        self.assertAlmostEqual(fifo_gain(lots, 5, 100), 250)
        self.assertAlmostEqual(fifo_gain(lots, 15, 100), 500 + 50)

    def test_fund_to_fund_is_traspaso_no_tax(self):
        r = review(cart([("A", "fondo", 100, 10, 1, 50), ("B", "fondo", 0, 10, 0.1, 50)]),
                   [lot("A", "2020", 100, 5)], 0)
        self.assertEqual(r["trades"], {"A": -500, "B": 500})
        self.assertEqual(r["tax_eur"], 0)

    def test_etf_sale_taxed_and_exact_target(self):
        r = review(cart([("E", "ETF", 100, 10, 0.2, 50), ("B", "fondo", 0, 10, 0.1, 50)]),
                   [lot("E", "2020", 100, 5)], 200)
        self.assertEqual(r["trades"], {"E": -400, "B": 600})
        self.assertAlmostEqual(r["taxable_gain_eur"], 200)
        self.assertAlmostEqual(r["tax_eur"], 38)

    def test_losses_offset_gains(self):
        r = review(cart([("E", "ETF", 100, 10, 0.2, 25), ("F", "ETF", 100, 10, 0.2, 25),
                         ("B", "ETF", 0, 10, 0.1, 50)]),
                   [lot("E", "2020", 100, 5), lot("F", "2020", 100, 20)], 0)
        self.assertAlmostEqual(r["taxable_gain_eur"], 250 - 500)
        self.assertEqual(r["tax_eur"], 0)

    def test_fund_excess_over_fund_buys_is_taxed(self):
        r = review(cart([("A", "fondo", 100, 10, 1, 0), ("E", "ETF", 0, 10, 0.2, 100)]),
                   [lot("A", "2020", 100, 6)], 0)
        self.assertAlmostEqual(r["taxable_gain_eur"], 400)

    def test_bad_targets(self):
        with self.assertRaises(ValueError):
            review(cart([("A", "fondo", 1, 1, 1, 90)]), [lot("A", "2020", 1, 1)], 0)

if __name__ == "__main__":
    unittest.main()
