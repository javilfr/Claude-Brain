import unittest
from pricing import calc, quote


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc([{'price': 10, 'qty': 2}], 'ES'), 30.19)

    def test_code(self):
        self.assertEqual(float(quote([{'price': 40, 'qty': 1}], 'XX', 'SAVE10')['discount']), 4.0)


if __name__ == '__main__':
    unittest.main()
