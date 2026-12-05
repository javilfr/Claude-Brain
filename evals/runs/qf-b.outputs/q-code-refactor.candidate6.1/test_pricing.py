import unittest
from decimal import Decimal as D

import pricing
from pricing import calc, calc_b2b, quote


class LegacyCalc(unittest.TestCase):
    """Golden values captured from the original pricing.py before the refactor."""

    CASES = [
        ([{'price': 10, 'qty': 2}], 'ES', None, 30.19, 30.19),
        ([{'price': 19.99, 'qty': 3}], 'PT', None, 73.76, 73.76),
        ([{'price': 49.99, 'qty': 1}], 'FR', None, 65.93, 65.93),
        ([{'price': 50, 'qty': 1}], 'DE', None, 59.5, 59.5),
        ([{'price': 100, 'qty': 1}], 'IT', None, 115.9, 115.9),
        ([{'price': 33.33, 'qty': 3}], 'US', None, 99.99, 99.99),
        ([], 'ES', None, 0.0, 0.0),
        ([{'price': 120, 'qty': 1}], 'FR', 'FR123', 136.8, 114.0),
        ([{'price': 120, 'qty': 1}], 'ES', 'ESB1', 137.94, 137.94),
        ([{'price': 40, 'qty': 1}], 'DE', 'DE9', 53.49, 44.95),
    ]

    def test_golden_values(self):
        for items, country, vat_id, b2c, b2b in self.CASES:
            with self.subTest(items=items, country=country, vat_id=vat_id):
                self.assertEqual(calc(items, country), b2c)
                self.assertEqual(calc_b2b(items, country, vat_id), b2b)

    def test_calc_still_sets_last(self):
        calc([{'price': 10, 'qty': 2}], 'ES')
        self.assertAlmostEqual(pricing.last, 30.1895)

    def test_returns_float(self):
        self.assertIsInstance(calc([{'price': 10, 'qty': 2}], 'ES'), float)


def q(price, qty=1, country='ES', **kw):
    return quote([{'price': price, 'qty': qty}], country, **kw)


class QuoteBasics(unittest.TestCase):
    def test_breakdown_all_decimal_cents(self):
        r = q(10, 2)
        self.assertEqual(r, {'subtotal': D('20.00'), 'discount': D('0.00'),
                             'shipping': D('4.95'), 'vat': D('5.24'),
                             'total': D('30.19')})
        for v in r.values():
            self.assertIsInstance(v, D)
            self.assertEqual(v.as_tuple().exponent, -2)

    def test_parts_add_up(self):
        r = q('19.99', 3, 'PT', code='save10')
        self.assertEqual(r['total'],
                         r['subtotal'] - r['discount'] + r['shipping'] + r['vat'])

    def test_price_types_are_exact(self):
        expected = D('59.97')
        for price in (19.99, '19.99', ' 19.99 ', D('19.99')):
            with self.subTest(price=price):
                self.assertEqual(q(price, 3)['subtotal'], expected)
        self.assertEqual(q(20, 3)['subtotal'], D('60.00'))

    def test_round_half_up(self):
        # 0.125 * 1 -> 0.13 (banker's rounding would give 0.12)
        self.assertEqual(q('0.125')['subtotal'], D('0.13'))
        # VAT: (0.175 -> 0.18 + 4.95) * 20% = 1.026 -> 1.03
        self.assertEqual(q('0.175', country='FR')['vat'], D('1.03'))
        # discount: 10% of 0.25 = 0.025 -> 0.03
        self.assertEqual(q('0.25', code='SAVE10')['discount'], D('0.03'))

    def test_empty_order_is_all_zero(self):
        r = quote([], 'ES')
        self.assertEqual(set(r.values()), {D('0')})
        self.assertEqual(quote([], 'ES', code='FLAT5')['total'], D('0'))

    def test_free_item_ships_free(self):
        self.assertEqual(q(0)['shipping'], D('0'))


class QuoteDiscounts(unittest.TestCase):
    def test_volume_discount_from_100(self):
        self.assertEqual(q('99.99')['discount'], D('0'))
        self.assertEqual(q(100)['discount'], D('5.00'))

    def test_save10(self):
        self.assertEqual(q(40, code='SAVE10')['discount'], D('4.00'))

    def test_save20_minimum(self):
        self.assertEqual(q(80, code='SAVE20')['discount'], D('16.00'))
        with self.assertRaisesRegex(ValueError, 'SAVE20.*80'):
            q('79.99', code='SAVE20')

    def test_flat5_never_negative(self):
        self.assertEqual(q(30, code='FLAT5')['discount'], D('5'))
        r = q(3, code='FLAT5')
        self.assertEqual(r['discount'], D('3'))
        self.assertEqual(r['total'], D('0'))   # nothing left: no shipping, no VAT

    def test_best_of_code_and_volume_not_stacked(self):
        self.assertEqual(q(200, code='FLAT5')['discount'], D('10.00'))   # volume wins
        self.assertEqual(q(200, code='SAVE10')['discount'], D('20.00'))  # code wins
        self.assertEqual(q(200, code='SAVE20')['discount'], D('40.00'))

    def test_code_normalisation(self):
        for code in ('save10', '  Save10 ', 'SAVE10'):
            self.assertEqual(q(40, code=code)['discount'], D('4.00'))
        for code in (None, '', '   '):
            self.assertEqual(q(40, code=code)['discount'], D('0'))

    def test_unknown_code(self):
        with self.assertRaisesRegex(ValueError, 'unknown discount code'):
            q(40, code='SAVE99')
        with self.assertRaises(ValueError):
            q(40, code=10)


class QuoteShippingAndVat(unittest.TestCase):
    def test_shipping_uses_amount_after_discount(self):
        self.assertEqual(q(50)['shipping'], D('0'))
        self.assertEqual(q(50, code='SAVE10')['shipping'], D('4.95'))
        self.assertEqual(q('49.99')['shipping'], D('4.95'))

    def test_vat_rates_and_country_normalisation(self):
        for country, rate in (('ES', '0.21'), ('PT', '0.23'), ('FR', '0.20'),
                              ('DE', '0.19'), ('IT', '0.22'), ('US', '0')):
            with self.subTest(country=country):
                self.assertEqual(q(100, country=country)['vat'], D('95.00') * D(rate))
        self.assertEqual(q(100, country=' es ')['vat'], D('19.95'))

    def test_vat_includes_shipping(self):
        self.assertEqual(q(10)['vat'], D('3.14'))   # (10 + 4.95) * 21% = 3.1395

    def test_reverse_charge(self):
        self.assertEqual(q(100, country='FR', vat_id='FR123')['vat'], D('0'))
        self.assertEqual(q(100, country='ES', vat_id='ESB1')['vat'], D('19.95'))
        self.assertEqual(q(100, country=' es', vat_id='ESB1')['vat'], D('19.95'))
        for empty in ('', '  ', None):
            self.assertEqual(q(100, country='FR', vat_id=empty)['vat'], D('19.00'))

    def test_matches_legacy_on_ordinary_orders(self):
        for price, qty, country in ((10, 2, 'ES'), (19.99, 3, 'PT'), (120, 1, 'FR'),
                                    (40, 1, 'DE'), (100, 1, 'IT'), (33.33, 3, 'US')):
            items = [{'price': price, 'qty': qty}]
            self.assertEqual(float(quote(items, country)['total']), calc(items, country))


class QuoteInvalidInput(unittest.TestCase):
    def test_bad_quantities(self):
        for qty in (0, -1, 1.5, 2.0, '2', True, None):
            with self.subTest(qty=qty), self.assertRaisesRegex(ValueError, 'quantity'):
                q(10, qty)

    def test_bad_prices(self):
        for price in (-1, '-0.01', 'abc', '', None, True, float('nan'),
                      float('inf'), D('NaN'), 'Infinity', [10]):
            with self.subTest(price=price), self.assertRaisesRegex(ValueError, 'price'):
                q(price)

    def test_malformed_item(self):
        with self.assertRaises(ValueError):
            quote([{'price': 10}], 'ES')

    def test_bad_country(self):
        with self.assertRaises(ValueError):
            q(10, country=None)


if __name__ == '__main__':
    unittest.main()
