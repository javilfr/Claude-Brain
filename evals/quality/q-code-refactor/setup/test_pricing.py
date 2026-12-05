import unittest
from pricing import calc


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calc([{'price': 10, 'qty': 2}], 'ES'), 30.19)


if __name__ == '__main__':
    unittest.main()
