import unittest
from decimal import Decimal as D

from pricing import calc, calc_b2b, quote


class LegacyTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc([{'price': 10, 'qty': 2}], 'ES'), 30.19)

    def test_volume_discount_and_free_shipping(self):
        self.assertEqual(calc([{'price': 60, 'qty': 2}], 'FR'), 136.8)

    def test_b2b_reverse_charge_outside_spain(self):
        items = [{'price': 60, 'qty': 2}]
        self.assertEqual(calc_b2b(items, 'FR', 'FR123'), 114.0)
        self.assertEqual(calc_b2b(items, 'ES', 'ES123'), 137.94)
        self.assertEqual(calc_b2b(items, 'FR', ''), 136.8)

    def test_empty_order(self):
        self.assertEqual(calc([], 'ES'), 0)


def item(price, qty=1):
    return {'price': price, 'qty': qty}


class QuoteTest(unittest.TestCase):
    def assertQuote(self, q, subtotal, discount, shipping, vat, total):
        expected = dict(subtotal=D(subtotal), discount=D(discount),
                        shipping=D(shipping), vat=D(vat), total=D(total))
        self.assertEqual(q, expected)
        for value in q.values():
            self.assertIsInstance(value, D)
            self.assertEqual(value.as_tuple().exponent, -2)

    def test_small_order_pays_shipping(self):
        self.assertQuote(quote([item(10, 2)], 'ES'),
                         '20.00', '0.00', '4.95', '5.24', '30.19')

    def test_volume_discount(self):
        self.assertQuote(quote([item(60, 2)], 'FR'),
                         '120.00', '6.00', '0.00', '22.80', '136.80')

    def test_price_types_are_exact(self):
        for price in (19.99, '19.99', ' 19.99 ', D('19.99')):
            q = quote([item(price, 3)], 'XX')
            self.assertEqual(q['subtotal'], D('59.97'), price)

    def test_float_sum_is_exact(self):
        q = quote([item(0.1), item(0.2)], 'XX')
        self.assertEqual(q['subtotal'], D('0.30'))

    def test_half_up_rounding(self):
        # 0.125 * 0.20 -> 0.025 -> 0.03 (ROUND_HALF_EVEN daría 0.02)
        q = quote([item('0.125')], 'FR')
        self.assertEqual(q['subtotal'], D('0.13'))

    def test_save10(self):
        self.assertQuote(quote([item(40)], 'ES', 'SAVE10'),
                         '40.00', '4.00', '4.95', '8.60', '49.55')

    def test_save20(self):
        self.assertQuote(quote([item(80)], 'XX', 'SAVE20'),
                         '80.00', '16.00', '0.00', '0.00', '64.00')

    def test_save20_below_minimum(self):
        with self.assertRaisesRegex(ValueError, 'SAVE20'):
            quote([item('79.99')], 'ES', 'SAVE20')

    def test_flat5_never_below_zero(self):
        self.assertQuote(quote([item(3)], 'ES', 'FLAT5'),
                         '3.00', '3.00', '0.00', '0.00', '0.00')
        self.assertQuote(quote([item(20)], 'XX', 'FLAT5'),
                         '20.00', '5.00', '4.95', '0.00', '19.95')

    def test_codes_do_not_stack_with_volume(self):
        # volumen 5 % = 10 > FLAT5
        self.assertEqual(quote([item(200)], 'XX', 'FLAT5')['discount'], D('10.00'))
        # SAVE10 = 20 > volumen
        self.assertEqual(quote([item(200)], 'XX', 'SAVE10')['discount'], D('20.00'))

    def test_code_normalization(self):
        for code in ('save10', '  Save10 ', 'SAVE10'):
            self.assertEqual(quote([item(40)], 'XX', code)['discount'], D('4.00'))
        for code in (None, '', '   '):
            self.assertEqual(quote([item(40)], 'XX', code)['discount'], D('0.00'))

    def test_unknown_code(self):
        with self.assertRaisesRegex(ValueError, 'desconocido'):
            quote([item(40)], 'ES', 'SAVE99')

    def test_shipping_boundaries(self):
        self.assertEqual(quote([item(50)], 'XX')['shipping'], D('0.00'))
        self.assertEqual(quote([item('49.99')], 'XX')['shipping'], D('4.95'))
        # el envío mira el importe tras descuento
        self.assertEqual(quote([item(50)], 'XX', 'SAVE10')['shipping'], D('4.95'))

    def test_vat_rates_and_country_normalization(self):
        expected = {'ES': '21.00', 'PT': '23.00', 'FR': '20.00',
                    'DE': '19.00', 'IT': '22.00', 'US': '0.00'}
        for country, vat in expected.items():
            self.assertEqual(quote([item(100)], country)['vat'],
                             D(vat) * D('0.95'), country)
        self.assertEqual(quote([item(50)], ' es ')['vat'], D('10.50'))

    def test_business_reverse_charge(self):
        self.assertEqual(quote([item(50)], 'FR', vat_id='FR1')['vat'], D('0.00'))
        self.assertEqual(quote([item(50)], 'es', vat_id='ES1')['vat'], D('10.50'))
        self.assertEqual(quote([item(50)], 'FR', vat_id='')['vat'], D('10.00'))

    def test_empty_order(self):
        self.assertQuote(quote([], 'ES'), '0.00', '0.00', '0.00', '0.00', '0.00')

    def test_invalid_qty(self):
        for qty in (0, -1, 1.5, '2', True, None):
            with self.assertRaises(ValueError, msg=repr(qty)):
                quote([item(10, qty)], 'ES')

    def test_invalid_price(self):
        for price in (-1, 'abc', '', None, True, float('nan'), 'Infinity', [1]):
            with self.assertRaises(ValueError, msg=repr(price)):
                quote([item(price)], 'ES')

    def test_missing_fields(self):
        with self.assertRaises(ValueError):
            quote([{'qty': 1}], 'ES')
        with self.assertRaises(ValueError):
            quote([{'price': 1}], 'ES')


if __name__ == '__main__':
    unittest.main()
