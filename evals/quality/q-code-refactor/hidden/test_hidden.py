"""Hidden tests for q-code-refactor. Compat tests compare with the original module on seeded orders."""
import random
import unittest
from decimal import Decimal as D

import original_pricing as orig
import pricing


def items(*pairs):
    return [{"price": p, "qty": q} for p, q in pairs]


def q(*pairs, country="XX", code=None, vat_id=None):
    return pricing.quote(items(*pairs), country, code, vat_id=vat_id)


COUNTRIES = ["ES", "PT", "FR", "DE", "IT", "US", "XX"]


def seeded_orders(seed, n):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        k = rnd.randint(1, 4)
        order = [{"price": round(rnd.uniform(0.5, 60), 2), "qty": rnd.randint(1, 4)} for _ in range(k)]
        out.append((order, rnd.choice(COUNTRIES)))
    return out


class Compat(unittest.TestCase):
    pass


def _make_compat(i, order, country):
    def t(self):
        self.assertAlmostEqual(pricing.calc([dict(x) for x in order], country), orig.calc(order, country), delta=0.011)
    t.__name__ = f"test_calc_seeded_{i:02d}"
    return t


def _make_b2b(i, order, country, vat_id):
    def t(self):
        self.assertAlmostEqual(pricing.calc_b2b([dict(x) for x in order], country, vat_id),
                               orig.calc_b2b(order, country, vat_id), delta=0.011)
    t.__name__ = f"test_b2b_seeded_{i:02d}"
    return t


for _i, (_o, _c) in enumerate(seeded_orders(20261205, 12)):
    setattr(Compat, f"test_calc_seeded_{_i:02d}", _make_compat(_i, _o, _c))
for _i, (_o, _c) in enumerate(seeded_orders(77, 6)):
    setattr(Compat, f"test_b2b_seeded_{_i:02d}", _make_b2b(_i, _o, _c, "VAT123" if _i % 2 else ""))


class CompatEdges(unittest.TestCase):
    def test_empty_order(self):
        self.assertEqual(pricing.calc([], "ES"), 0)

    def test_exactly_100_gets_volume(self):
        self.assertAlmostEqual(pricing.calc(items((100, 1)), "ES"), orig.calc(items((100, 1)), "ES"), delta=0.011)

    def test_exactly_50_ships_free(self):
        self.assertAlmostEqual(pricing.calc(items((25, 2)), "FR"), 60.0, delta=0.011)

    def test_unknown_country_no_vat(self):
        self.assertAlmostEqual(pricing.calc(items((10, 1)), "US"), 14.95, delta=0.011)

    def test_returns_float(self):
        self.assertIsInstance(pricing.calc(items((10, 1)), "ES"), float)

    def test_b2b_spain_pays_vat(self):
        self.assertAlmostEqual(pricing.calc_b2b(items((60, 1)), "ES", "ESB1"), 72.6, delta=0.011)


class Breakdown(unittest.TestCase):
    def test_keys(self):
        self.assertTrue({"subtotal", "discount", "shipping", "vat", "total"} <= set(q((10, 1))))

    def test_all_decimal(self):
        self.assertTrue(all(isinstance(v, D) for k, v in q((10, 1), country="ES").items()
                            if k in {"subtotal", "discount", "shipping", "vat", "total"}))

    def test_cents(self):
        r = q(("19.99", 3), country="ES")
        self.assertEqual((r["subtotal"], r["vat"], r["total"]), (D("59.97"), D("12.59"), D("72.56")))

    def test_float_price_exact(self):
        self.assertEqual(q((0.1, 3))["subtotal"], D("0.30"))

    def test_text_price(self):
        self.assertEqual(q(("12.50", 2))["subtotal"], D("25.00"))

    def test_decimal_price(self):
        self.assertEqual(q((D("33.33"), 3))["subtotal"], D("99.99"))

    def test_half_up_vat(self):
        # 10.50 * 0.21 = 2.205 -> 2.21 with half-up (banker's rounding would give 2.20)
        self.assertEqual(q(("5.55", 1), country="ES")["vat"], D("2.21"))

    def test_total_adds_up(self):
        r = q(("37.40", 2), (12, 1), country="DE", code="flat5")
        self.assertEqual(r["total"], r["subtotal"] - r["discount"] + r["shipping"] + r["vat"])

    def test_empty(self):
        r = pricing.quote([], "ES")
        self.assertEqual((r["total"], r["shipping"]), (D("0"), D("0")))


class Codes(unittest.TestCase):
    def test_save10(self):
        self.assertEqual(q((40, 1), code="SAVE10")["discount"], D("4.00"))

    def test_save10_rounding(self):
        self.assertEqual(q(("33.35", 1), code="SAVE10")["discount"], D("3.34"))

    def test_save20(self):
        self.assertEqual(q((90, 1), code="SAVE20")["discount"], D("18.00"))

    def test_save20_at_minimum(self):
        self.assertEqual(q((80, 1), code="SAVE20")["discount"], D("16.00"))

    def test_save20_below_minimum(self):
        with self.assertRaises(ValueError):
            q(("79.99", 1), code="SAVE20")

    def test_flat5(self):
        self.assertEqual(q((30, 1), code="FLAT5")["discount"], D("5.00"))

    def test_flat5_not_negative(self):
        r = q((3, 1), code="FLAT5")
        self.assertEqual((r["discount"], r["total"]), (D("3.00"), D("0.00")))

    def test_lowercase(self):
        self.assertEqual(q((40, 1), code="save10")["discount"], D("4.00"))

    def test_spaces(self):
        self.assertEqual(q((40, 1), code="  Flat5 ")["discount"], D("5.00"))

    def test_empty_code(self):
        self.assertEqual(q((40, 1), code="")["discount"], D("0"))

    def test_none_code(self):
        self.assertEqual(q((40, 1), code=None)["discount"], D("0"))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            q((40, 1), code="WELCOME")

    def test_volume_beats_flat(self):
        self.assertEqual(q((200, 1), code="FLAT5")["discount"], D("10.00"))

    def test_code_beats_volume(self):
        self.assertEqual(q((200, 1), code="SAVE20")["discount"], D("40.00"))

    def test_no_stacking(self):
        r = q((120, 1), code="SAVE10")
        self.assertEqual((r["discount"], r["subtotal"] - r["discount"]), (D("12.00"), D("108.00")))

    def test_shipping_after_discount(self):
        self.assertEqual(q((54, 1), code="SAVE10")["shipping"], D("4.95"))

    def test_free_shipping_at_50_after_discount(self):
        self.assertEqual(q((55, 1), code="FLAT5")["shipping"], D("0"))

    def test_vat_on_goods_and_shipping(self):
        r = q((40, 1), country="IT", code="SAVE10")
        self.assertEqual(r["vat"], D("9.01"))  # (36 + 4.95) * 0.22 = 9.009

    def test_code_with_b2b(self):
        r = q((100, 1), country="FR", code="SAVE20", vat_id="FR99")
        self.assertEqual((r["vat"], r["total"]), (D("0"), D("80.00")))


class Countries(unittest.TestCase):
    def test_lowercase_country(self):
        self.assertEqual(q((100, 1), country="pt")["vat"], D("21.85"))

    def test_spaces_country(self):
        self.assertEqual(q((100, 1), country=" de ")["vat"], D("18.05"))

    def test_b2b_lowercase_es_pays(self):
        self.assertEqual(q((100, 1), country="es", vat_id="ESB1")["vat"], D("19.95"))

    def test_blank_vat_id_pays(self):
        self.assertEqual(q((100, 1), country="FR", vat_id="")["vat"], D("19.00"))


class Validation(unittest.TestCase):
    def test_zero_qty(self):
        with self.assertRaises(ValueError):
            q((10, 0))

    def test_negative_qty(self):
        with self.assertRaises(ValueError):
            q((10, -2))

    def test_fractional_qty(self):
        with self.assertRaises(ValueError):
            q((10, 1.5))

    def test_bool_qty(self):
        with self.assertRaises(ValueError):
            q((10, True))

    def test_text_qty(self):
        with self.assertRaises(ValueError):
            q((10, "2"))

    def test_negative_price(self):
        with self.assertRaises(ValueError):
            q((-1, 1))

    def test_text_price_invalid(self):
        with self.assertRaises(ValueError):
            q(("diez", 1))

    def test_none_price(self):
        with self.assertRaises(ValueError):
            q((None, 1))

    def test_nan_price(self):
        with self.assertRaises(ValueError):
            q((float("nan"), 1))

    def test_zero_price_ok(self):
        self.assertEqual(q((0, 2))["total"], D("0"))
