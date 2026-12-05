import random
import unittest
from decimal import Decimal as D

import legacy_pricing_reference as old
import pricing
from pricing import calc, calc_b2b, quote


def item(price, qty=1):
    return {'price': price, 'qty': qty}


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc([{'price': 10, 'qty': 2}], 'ES'), 30.19)


class LegacyUnchanged(unittest.TestCase):
    """calc/calc_b2b must return exactly what the pre-refactor code returned."""

    COUNTRIES = ['ES', 'PT', 'FR', 'DE', 'IT', 'US', 'es', '', None]
    VAT_IDS = [None, '', 'B12345678', 'FR123']

    def random_items(self, rng):
        prices = [rng.choice([0, 1, 9.99, 19.99, 24.95, 33.33, 49.99, 50, 0.1,
                              round(rng.uniform(0, 150), 2), rng.randint(0, 120)])
                  for _ in range(rng.randint(0, 5))]
        return [item(p, rng.randint(1, 4)) for p in prices]

    def test_fuzz_against_frozen_copy(self):
        rng = random.Random(1234)
        for _ in range(5000):
            items = self.random_items(rng)
            country = rng.choice(self.COUNTRIES)
            vat_id = rng.choice(self.VAT_IDS)
            self.assertEqual(calc(items, country), old.calc(items, country))
            self.assertEqual(pricing.last, old.last)
            self.assertEqual(calc_b2b(items, country, vat_id),
                             old.calc_b2b(items, country, vat_id))

    def test_boundaries(self):
        for total in [0, 49.99, 50, 50.01, 99.99, 100, 100.01, 52.6, 52.65]:
            for c in self.COUNTRIES:
                self.assertEqual(calc([item(total)], c), old.calc([item(total)], c))
                for v in self.VAT_IDS:
                    self.assertEqual(calc_b2b([item(total)], c, v),
                                     old.calc_b2b([item(total)], c, v))

    def test_b2b_does_not_touch_last(self):
        pricing.last = 'sentinel'
        calc_b2b([item(10)], 'ES', 'X')
        self.assertEqual(pricing.last, 'sentinel')


class QuoteBasics(unittest.TestCase):
    def test_keys_and_types(self):
        q = quote([item(10, 2)], 'ES')
        self.assertEqual(set(q), {'subtotal', 'discount', 'shipping', 'vat', 'total'})
        for v in q.values():
            self.assertIsInstance(v, D)
            self.assertEqual(v.as_tuple().exponent, -2)

    def test_matches_legacy_example(self):
        self.assertEqual(quote([item(10, 2)], 'ES'), {
            'subtotal': D('20.00'), 'discount': D('0.00'), 'shipping': D('4.95'),
            'vat': D('5.24'), 'total': D('30.19')})

    def test_empty_order(self):
        self.assertEqual(quote([], 'ES'), dict.fromkeys(
            ['subtotal', 'discount', 'shipping', 'vat', 'total'], D('0')))

    def test_total_is_sum_of_parts(self):
        rng = random.Random(7)
        for _ in range(2000):
            items = [item(str(D(rng.randint(0, 9000)) / 100), rng.randint(1, 3))
                     for _ in range(rng.randint(0, 4))]
            code = rng.choice([None, 'SAVE10', 'FLAT5'])
            q = quote(items, rng.choice(['ES', 'PT', 'US']), code)
            self.assertEqual(q['total'],
                             q['subtotal'] - q['discount'] + q['shipping'] + q['vat'])
            self.assertGreaterEqual(q['discount'], 0)
            self.assertLessEqual(q['discount'], q['subtotal'])


class QuotePrices(unittest.TestCase):
    def test_all_price_types_equal(self):
        expected = quote([item(D('19.99'), 3)], 'ES')
        for p in [19.99, '19.99', ' 19.99 ', D('19.99')]:
            self.assertEqual(quote([item(p, 3)], 'ES'), expected)
        self.assertEqual(expected['subtotal'], D('59.97'))

    def test_float_uses_written_value(self):
        # 0.1 + 0.2 in floats is 0.30000000000000004; here it must be exact.
        self.assertEqual(quote([item(0.1), item(0.2)], 'US')['subtotal'], D('0.30'))

    def test_int_and_zero_price(self):
        self.assertEqual(quote([item(0, 3)], 'ES')['total'], D('0.00'))
        self.assertEqual(quote([item(60)], 'US')['total'], D('60.00'))

    def test_bad_prices(self):
        for p in [-1, '-0.01', 'abc', '', None, True, [1], float('nan'),
                  float('inf'), 'Infinity', D('NaN')]:
            with self.subTest(p=p), self.assertRaises(ValueError):
                quote([item(p)], 'ES')

    def test_bad_quantities(self):
        for q in [0, -1, 1.5, 2.0, '2', None, True, False]:
            with self.subTest(q=q), self.assertRaises(ValueError):
                quote([item(10, q)], 'ES')

    def test_malformed_items(self):
        for it in [{'price': 10}, {'qty': 1}, None, 5]:
            with self.subTest(it=it), self.assertRaises(ValueError):
                quote([it], 'ES')


class QuoteDiscounts(unittest.TestCase):
    def test_volume_threshold(self):
        self.assertEqual(quote([item('99.99')], 'US')['discount'], D('0.00'))
        self.assertEqual(quote([item(100)], 'US')['discount'], D('5.00'))

    def test_save10(self):
        q = quote([item(40)], 'US', 'SAVE10')
        self.assertEqual((q['discount'], q['shipping'], q['total']),
                         (D('4.00'), D('4.95'), D('40.95')))

    def test_save10_rounds_half_up(self):
        # 10 % of 0.25 = 0.025 -> 0.03 (half up), not 0.02 (banker's)
        self.assertEqual(quote([item('0.25')], 'US', 'SAVE10')['discount'], D('0.03'))

    def test_save20_minimum(self):
        self.assertEqual(quote([item(80)], 'US', 'SAVE20')['discount'], D('16.00'))
        with self.assertRaisesRegex(ValueError, 'SAVE20.*80'):
            quote([item('79.99')], 'US', 'SAVE20')
        with self.assertRaises(ValueError):
            quote([], 'US', 'SAVE20')

    def test_flat5_never_negative(self):
        q = quote([item(3)], 'ES', 'FLAT5')
        self.assertEqual((q['discount'], q['shipping'], q['vat'], q['total']),
                         (D('3.00'), D('0.00'), D('0.00'), D('0.00')))
        self.assertEqual(quote([], 'ES', 'FLAT5')['total'], D('0.00'))

    def test_best_of_code_and_volume_not_stacked(self):
        self.assertEqual(quote([item(200)], 'US', 'SAVE10')['discount'], D('20.00'))
        self.assertEqual(quote([item(200)], 'US', 'FLAT5')['discount'], D('10.00'))
        self.assertEqual(quote([item(100)], 'US', 'FLAT5')['discount'], D('5.00'))

    def test_code_normalisation(self):
        for c in ['save10', ' Save10 ', '\tSAVE10\n']:
            self.assertEqual(quote([item(40)], 'US', c)['discount'], D('4.00'))
        for c in [None, '', '   ']:
            self.assertEqual(quote([item(40)], 'US', c)['discount'], D('0.00'))

    def test_unknown_code(self):
        for c in ['SAVE30', 'SAVE 10', 'FLAT', 42]:
            with self.subTest(c=c), self.assertRaises(ValueError):
                quote([item(40)], 'US', c)
        with self.assertRaisesRegex(ValueError, 'unknown'):
            quote([item(40)], 'US', 'NOPE')


class QuoteShippingAndVat(unittest.TestCase):
    def test_shipping_uses_amount_after_discount(self):
        self.assertEqual(quote([item(50)], 'US')['shipping'], D('0.00'))
        self.assertEqual(quote([item(50)], 'US', 'SAVE10')['shipping'], D('4.95'))
        self.assertEqual(quote([item('49.99')], 'US')['shipping'], D('4.95'))

    def test_vat_rates_and_country_normalisation(self):
        rates = {'ES': '21', 'PT': '23', 'FR': '20', 'DE': '19', 'IT': '22', 'US': '0'}
        for c, r in rates.items():
            for variant in [c, c.lower(), f'  {c.lower()} ']:
                self.assertEqual(quote([item(100)], variant)['vat'],
                                 (D('95') * D(r) / 100).quantize(D('0.01')))

    def test_vat_includes_shipping(self):
        self.assertEqual(quote([item(10)], 'ES')['vat'], D('3.14'))  # 14.95 * 21 %

    def test_reverse_charge(self):
        self.assertEqual(quote([item(100)], 'FR', vat_id='FR123')['vat'], D('0.00'))
        self.assertEqual(quote([item(100)], 'fr ', vat_id='FR123')['vat'], D('0.00'))
        self.assertEqual(quote([item(100)], 'es', vat_id='B123')['vat'], D('19.95'))
        for empty in [None, '', '   ']:
            self.assertEqual(quote([item(100)], 'FR', vat_id=empty)['vat'], D('19.00'))

    def test_bad_country(self):
        with self.assertRaises(ValueError):
            quote([item(10)], None)


if __name__ == '__main__':
    unittest.main()
