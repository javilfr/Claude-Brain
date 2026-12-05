import unittest

from shipping import quote


class Quote(unittest.TestCase):
    def test_round_up(self):
        self.assertEqual(quote(0.2, "DE")["base"], 540)

    def test_express_half_up(self):
        self.assertEqual(quote(0.5, "FR", express=True)["express"], 383)

    def test_free_express(self):
        self.assertEqual(quote(5, "US", express=True)["express"], 0)

    def test_code(self):
        self.assertEqual(quote(1, "DE", code="SAVE10")["total"], 531)

    def test_errors(self):
        with self.assertRaises(ValueError):
            quote(31, "DE")

    def test_ints(self):
        self.assertIs(type(quote(1.5, "FR")["total"]), int)


if __name__ == "__main__":
    unittest.main()
