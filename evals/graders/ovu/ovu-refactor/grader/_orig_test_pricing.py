import unittest

from pricing import price_order, receipt


def order(**kw):
    base = {"customer": {"tier": "none", "country": "US"},
            "items": [{"sku": "a", "qty": 2, "unit_cents": 1000}]}
    base.update(kw)
    return base


class PriceOrder(unittest.TestCase):
    def test_plain_order(self):
        r = price_order(order())
        self.assertEqual((r["subtotal"], r["tax"], r["shipping"], r["total"]), (2000, 160, 500, 2660))

    def test_bulk_discount(self):
        r = price_order(order(items=[{"sku": "a", "qty": 10, "unit_cents": 100}]))
        self.assertEqual((r["subtotal"], r["bulk_discount"]), (900, 100))

    def test_gold_and_save10(self):
        r = price_order(order(customer={"tier": "gold", "country": "DE"}, coupon="SAVE10",
                              items=[{"sku": "a", "qty": 1, "unit_cents": 10000}]))
        self.assertEqual((r["tier_discount"], r["coupon_discount"], r["shipping"]), (500, 950, 0))

    def test_unknown_coupon_is_a_note(self):
        self.assertEqual(price_order(order(coupon="NOPE"))["notes"], ["unknown coupon NOPE"])

    def test_empty_order(self):
        with self.assertRaises(ValueError):
            price_order({"items": []})

    def test_bad_shipping(self):
        with self.assertRaises(ValueError):
            price_order(order(shipping="drone"))

    def test_receipt(self):
        text = receipt(order(shipping="pickup"))
        self.assertEqual(text.splitlines()[0], "Subtotal: 20.00")
        self.assertEqual(text.splitlines()[-1], "Total: 21.60")
        self.assertIn("Shipping: free", text)


if __name__ == "__main__":
    unittest.main()
