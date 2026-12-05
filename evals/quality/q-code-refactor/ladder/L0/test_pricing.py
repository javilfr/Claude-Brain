import unittest
from decimal import Decimal as D

from pricing import calc, calc_b2b, quote


def items(*pairs):
    return [{"price": p, "qty": q} for p, q in pairs]


class OldApi(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc([{'price': 10, 'qty': 2}], 'ES'), 30.19)

    def test_volume_discount_and_free_shipping(self):
        self.assertEqual(calc(items((50, 2)), "ES"), 114.95)

    def test_b2b_reverse_charge_outside_spain(self):
        self.assertEqual(calc_b2b(items((60, 1)), "FR", "FR123"), 60.0)
        self.assertEqual(calc_b2b(items((60, 1)), "ES", "ESB123"), 72.6)


class Quote(unittest.TestCase):
    def test_breakdown_in_exact_cents(self):
        q = quote(items(("19.99", 3)), "ES")
        self.assertEqual(q, {"subtotal": D("59.97"), "discount": D("0.00"), "shipping": D("0.00"),
                             "vat": D("12.59"), "total": D("72.56")})

    def test_vat_rounds_half_up(self):
        # (5.55 + 4.95) * 0.21 = 2.205 -> 2.21, not banker's 2.20
        self.assertEqual(quote(items(("5.55", 1)), "ES")["vat"], D("2.21"))

    def test_float_prices_keep_typed_value(self):
        self.assertEqual(quote(items((19.99, 1)), "XX")["subtotal"], D("19.99"))

    def test_codes(self):
        self.assertEqual(quote(items((40, 1)), "XX", "SAVE10")["discount"], D("4.00"))
        self.assertEqual(quote(items((80, 1)), "XX", "SAVE20")["discount"], D("16.00"))
        self.assertEqual(quote(items((3, 1)), "XX", "FLAT5")["discount"], D("3.00"))

    def test_code_case_and_spaces(self):
        self.assertEqual(quote(items((40, 1)), "XX", "  save10 ")["discount"], D("4.00"))

    def test_best_discount_wins_without_stacking(self):
        self.assertEqual(quote(items((200, 1)), "XX", "SAVE10")["discount"], D("20.00"))
        self.assertEqual(quote(items((100, 1)), "XX", "FLAT5")["discount"], D("5.00"))
        self.assertEqual(quote(items((101, 1)), "XX", "FLAT5")["discount"], D("5.05"))

    def test_shipping_on_discounted_goods(self):
        self.assertEqual(quote(items((52, 1)), "XX", "SAVE10")["shipping"], D("4.95"))
        self.assertEqual(quote(items((50, 1)), "XX")["shipping"], D("0.00"))

    def test_no_shipping_when_goods_are_free(self):
        self.assertEqual(quote(items((5, 1)), "XX", "FLAT5")["total"], D("0.00"))

    def test_country_case(self):
        self.assertEqual(quote(items((100, 1)), " pt ")["vat"], D("21.85"))

    def test_empty_order(self):
        self.assertEqual(quote([], "ES")["total"], D("0.00"))


class Errors(unittest.TestCase):
    def test_unknown_code(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            quote(items((10, 1)), "ES", "FREE100")

    def test_save20_minimum(self):
        with self.assertRaisesRegex(ValueError, "80"):
            quote(items((79.99, 1)), "ES", "SAVE20")

    def test_bad_quantities(self):
        for qty in (0, -1, 1.5, True, "2"):
            with self.subTest(qty=qty), self.assertRaises(ValueError):
                quote(items((10, qty)), "ES")

    def test_bad_prices(self):
        for price in (-1, "abc", None, float("nan")):
            with self.subTest(price=price), self.assertRaises(ValueError):
                quote(items((price, 1)), "ES")


if __name__ == "__main__":
    unittest.main()
