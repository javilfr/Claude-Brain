import unittest

from tempconv import c_to_f, f_to_c


class TestConv(unittest.TestCase):
    def test_freezing(self):
        self.assertEqual(c_to_f(0), 32)

    def test_round_trip(self):
        self.assertAlmostEqual(f_to_c(c_to_f(37.5)), 37.5)


if __name__ == "__main__":
    unittest.main()
