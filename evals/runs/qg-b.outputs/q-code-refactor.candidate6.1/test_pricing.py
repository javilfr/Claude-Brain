import random
import unittest
from decimal import Decimal as D

import pricing
from pricing import calc, calc_b2b, quote


def it(price, qty=1):
    return {'price': price, 'qty': qty}


# Verbatim copy of the pre-refactor functions: calc/calc_b2b must keep
# returning exactly the same floats for every order.
def _orig_calc(items, country):
    t = 0
    for i in items:
        t = t + i['price'] * i['qty']
    if t >= 100:
        t = t - t * 0.05
    if t < 50 and t > 0:
        ship = 4.95
    else:
        ship = 0
    vat = {'ES': 0.21, 'PT': 0.23, 'FR': 0.20, 'DE': 0.19, 'IT': 0.22}.get(country, 0)
    return round((t + ship) * (1 + vat), 2), (t + ship) * (1 + vat)


def _orig_calc_b2b(items, country, vat_id):
    t = 0
    for i in items:
        t = t + i['price'] * i['qty']
    if t >= 100:
        t = t - t * 0.05
    if t < 50 and t > 0:
        ship = 4.95
    else:
        ship = 0
    vat = {'ES': 0.21, 'PT': 0.23, 'FR': 0.20, 'DE': 0.19, 'IT': 0.22}.get(country, 0)
    if vat_id and country != 'ES':
        vat = 0
    return round((t + ship) * (1 + vat), 2)


class Legacy(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc([{'price': 10, 'qty': 2}], 'ES'), 30.19)

    def test_same_results_as_before(self):
        rnd = random.Random(1234)
        countries = ['ES', 'PT', 'FR', 'DE', 'IT', 'US', 'es', '']
        prices = [0, 1, 9.99, 19.99, 25, 33.33, 49.99, 50, 99.99, 100, 0.1, 12.5]
        for _ in range(5000):
            items = [it(rnd.choice(prices + [round(rnd.uniform(0, 120), 2)]), rnd.randint(1, 5))
                     for _ in range(rnd.randint(0, 4))]
            c = rnd.choice(countries)
            vid = rnd.choice([None, '', 'ESB123', 'FR999'])
            rounded, raw = _orig_calc(items, c)
            self.assertEqual(calc(items, c), rounded)
            self.assertEqual(pricing.last, raw)
            self.assertEqual(calc_b2b(items, c, vid), _orig_calc_b2b(items, c, vid))

    def test_returns_float(self):
        self.assertIsInstance(calc([it(19.99, 3)], 'FR'), float)

    def test_b2b_reverse_charge(self):
        self.assertEqual(calc_b2b([it(100)], 'FR', 'FR123'), 95.0)
        self.assertEqual(calc_b2b([it(100)], 'ES', 'B123'), 114.95)


class Quote(unittest.TestCase):
    def q(self, items, country='ES', **kw):
        return quote(items, country, **kw)

    def test_basic_shape_and_types(self):
        r = self.q([it(10, 2)])
        self.assertEqual(r, {'subtotal': D('20.00'), 'discount': D('0.00'), 'shipping': D('4.95'),
                             'vat': D('5.24'), 'total': D('30.19')})
        for v in r.values():
            self.assertIsInstance(v, D)
            self.assertEqual(v.as_tuple().exponent, -2)

    def test_price_types_exact(self):
        for p in (19.99, '19.99', ' 19.99 ', D('19.99')):
            self.assertEqual(self.q([it(p, 3)], 'US')['subtotal'], D('59.97'))
        self.assertEqual(self.q([it(20, 3)], 'US')['subtotal'], D('60.00'))
        # 0.1 * 3 is 0.30000000000000004 in float; exact here
        self.assertEqual(self.q([it(0.1, 3)], 'US')['subtotal'], D('0.30'))

    def test_half_up_rounding(self):
        # 0.125 -> 0.13 (banker's rounding would give 0.12)
        self.assertEqual(self.q([it('0.125')], 'US')['subtotal'], D('0.13'))
        # VAT: (10 + 4.95) * 0.21 = 3.1395 -> 3.14
        self.assertEqual(self.q([it(10)])['vat'], D('3.14'))

    def test_volume_discount(self):
        self.assertEqual(self.q([it('99.99')], 'US')['discount'], D('0.00'))
        r = self.q([it(100)], 'US')
        self.assertEqual((r['discount'], r['shipping'], r['total']), (D('5.00'), D('0.00'), D('95.00')))

    def test_codes(self):
        self.assertEqual(self.q([it(60)], 'US', code='SAVE10')['discount'], D('6.00'))
        self.assertEqual(self.q([it(80)], 'US', code='SAVE20')['discount'], D('16.00'))
        self.assertEqual(self.q([it(30)], 'US', code='FLAT5')['discount'], D('5.00'))

    def test_code_case_and_spaces(self):
        for c in ('save10', ' Save10 ', 'SAVE10\n'):
            self.assertEqual(self.q([it(60)], 'US', code=c)['discount'], D('6.00'))

    def test_no_code(self):
        for c in (None, '', '   '):
            self.assertEqual(self.q([it(60)], 'US', code=c)['discount'], D('0.00'))

    def test_unknown_code(self):
        with self.assertRaisesRegex(ValueError, 'unknown discount code'):
            self.q([it(60)], code='SAVE99')
        with self.assertRaises(ValueError):
            self.q([it(60)], code=10)

    def test_save20_minimum(self):
        with self.assertRaisesRegex(ValueError, 'SAVE20.*80'):
            self.q([it('79.99')], code='SAVE20')
        with self.assertRaisesRegex(ValueError, 'SAVE20'):
            self.q([], code='SAVE20')

    def test_codes_do_not_stack_larger_wins(self):
        # 200: volume 10, SAVE10 20 -> 20
        self.assertEqual(self.q([it(200)], 'US', code='SAVE10')['discount'], D('20.00'))
        # 100: volume 5, FLAT5 5 -> 5 (not 10)
        self.assertEqual(self.q([it(100)], 'US', code='FLAT5')['discount'], D('5.00'))
        # 150: volume 7.50 beats FLAT5
        self.assertEqual(self.q([it(150)], 'US', code='FLAT5')['discount'], D('7.50'))

    def test_flat5_never_below_zero(self):
        r = self.q([it(3)], 'ES', code='FLAT5')
        self.assertEqual(r, {'subtotal': D('3.00'), 'discount': D('3.00'), 'shipping': D('0.00'),
                             'vat': D('0.00'), 'total': D('0.00')})

    def test_shipping_uses_amount_after_discount(self):
        # 55 - 5.50 = 49.50 -> shipping charged
        self.assertEqual(self.q([it(55)], 'US', code='SAVE10')['shipping'], D('4.95'))
        self.assertEqual(self.q([it(50)], 'US')['shipping'], D('0.00'))
        self.assertEqual(self.q([it('49.99')], 'US')['shipping'], D('4.95'))

    def test_vat_rates_and_country_format(self):
        expected = {'ES': '21.00', 'PT': '23.00', 'FR': '20.00', 'DE': '19.00', 'IT': '22.00', 'US': '0.00'}
        for c, v in expected.items():
            self.assertEqual(self.q([it(100)], c, code='SAVE10')['vat'], D(v) * D('0.9'), c)
        self.assertEqual(self.q([it(100)], ' es ')['vat'], D('19.95'))
        self.assertEqual(self.q([it(100)], 'fr')['vat'], D('19.00'))

    def test_vat_on_goods_plus_shipping(self):
        r = self.q([it(20)], 'DE')
        self.assertEqual(r['vat'], D('4.74'))  # (20 + 4.95) * 0.19 = 4.7405
        self.assertEqual(r['total'], D('29.69'))

    def test_reverse_charge(self):
        self.assertEqual(self.q([it(100)], 'FR', vat_id='FR123')['vat'], D('0.00'))
        self.assertEqual(self.q([it(100)], ' fr ', vat_id='FR123')['vat'], D('0.00'))
        self.assertEqual(self.q([it(100)], 'ES', vat_id='B123')['vat'], D('19.95'))
        self.assertEqual(self.q([it(100)], 'es', vat_id='B123')['vat'], D('19.95'))
        for empty in (None, '', '  '):
            self.assertEqual(self.q([it(100)], 'FR', vat_id=empty)['vat'], D('19.00'))

    def test_total_is_sum_of_parts(self):
        rnd = random.Random(7)
        for _ in range(2000):
            items = [it(D(rnd.randint(0, 15000)) / 100, rnd.randint(1, 4)) for _ in range(rnd.randint(0, 3))]
            r = self.q(items, rnd.choice(['ES', 'PT', 'US']), code=rnd.choice([None, 'SAVE10', 'FLAT5']))
            self.assertEqual(r['total'], r['subtotal'] - r['discount'] + r['shipping'] + r['vat'])
            self.assertGreaterEqual(r['subtotal'] - r['discount'], 0)

    def test_empty_order(self):
        r = self.q([])
        self.assertEqual(set(r.values()), {D('0')})
        self.assertEqual(self.q([], code='FLAT5')['total'], D('0'))
        self.assertEqual(self.q([], code='SAVE10')['total'], D('0'))

    def test_free_items(self):
        self.assertEqual(self.q([it(0, 2)])['total'], D('0.00'))

    def test_invalid_qty(self):
        for qty in (0, -1, 1.5, 2.0, '2', True, False, None):
            with self.assertRaisesRegex(ValueError, 'quantity', msg=repr(qty)):
                self.q([it(10, qty)])

    def test_invalid_price(self):
        for p in (-1, '-0.01', 'abc', '', None, True, float('nan'), float('inf'), 'NaN', [1]):
            with self.assertRaises(ValueError, msg=repr(p)):
                self.q([it(p)])

    def test_malformed_item(self):
        for bad in ({'price': 1}, {'qty': 1}, None, 5):
            with self.assertRaises(ValueError):
                self.q([bad])

    def test_invalid_country(self):
        with self.assertRaises(ValueError):
            self.q([it(1)], None)


if __name__ == '__main__':
    unittest.main()
