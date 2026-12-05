import unittest
from datetime import date as D

import daterange as dr


class Few(unittest.TestCase):
    def test_merge_adjacent(self):
        got = dr.merge([(D(2024, 1, 1), D(2024, 1, 5)), (D(2024, 1, 6), D(2024, 1, 9))])
        self.assertEqual(got, [(D(2024, 1, 1), D(2024, 1, 9))])

    def test_add_months_back(self):
        self.assertEqual(dr.add_months(D(2024, 1, 15), -1), D(2023, 12, 15))

    def test_clamp(self):
        self.assertEqual(dr.add_months(D(2024, 1, 31), 1), D(2024, 2, 29))
