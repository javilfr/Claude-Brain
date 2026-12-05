import unittest
from datetime import date as D

import daterange as m


class Merge(unittest.TestCase):
    def test_adjacent_ranges_merge(self):
        self.assertEqual(m.merge([(D(2024, 1, 1), D(2024, 1, 5)), (D(2024, 1, 6), D(2024, 1, 9))]),
                         [(D(2024, 1, 1), D(2024, 1, 9))])

    def test_one_day_gap_does_not_merge(self):
        r = [(D(2024, 1, 1), D(2024, 1, 5)), (D(2024, 1, 7), D(2024, 1, 9))]
        self.assertEqual(m.merge(r), r)

    def test_adjacent_across_month_and_year(self):
        self.assertEqual(m.merge([(D(2023, 12, 31), D(2023, 12, 31)), (D(2024, 1, 1), D(2024, 1, 2))]),
                         [(D(2023, 12, 31), D(2024, 1, 2))])

    def test_overlap_nested_unsorted(self):
        r = [(D(2024, 3, 1), D(2024, 3, 3)), (D(2024, 1, 1), D(2024, 2, 1)), (D(2024, 1, 10), D(2024, 1, 12)),
             (D(2024, 1, 30), D(2024, 2, 10))]
        self.assertEqual(m.merge(r), [(D(2024, 1, 1), D(2024, 2, 10)), (D(2024, 3, 1), D(2024, 3, 3))])

    def test_empty_and_single_and_bad(self):
        self.assertEqual(m.merge([]), [])
        self.assertEqual(m.merge([(D(2024, 1, 1), D(2024, 1, 1))]), [(D(2024, 1, 1), D(2024, 1, 1))])
        with self.assertRaises(ValueError):
            m.merge([(D(2024, 1, 2), D(2024, 1, 1))])

    def test_input_not_modified(self):
        r = [(D(2024, 1, 6), D(2024, 1, 9)), (D(2024, 1, 1), D(2024, 1, 5))]
        copy = list(r)
        m.merge(r)
        self.assertEqual(r, copy)


class AddMonths(unittest.TestCase):
    def test_table(self):
        cases = [((2024, 1, 15), 1, (2024, 2, 15)), ((2024, 1, 15), -1, (2023, 12, 15)),
                 ((2024, 1, 31), 1, (2024, 2, 29)), ((2023, 1, 31), 1, (2023, 2, 28)),
                 ((2024, 3, 31), -1, (2024, 2, 29)), ((2024, 1, 15), -13, (2022, 12, 15)),
                 ((2024, 1, 15), -12, (2023, 1, 15)), ((2024, 12, 5), 1, (2025, 1, 5)),
                 ((2024, 12, 5), 25, (2027, 1, 5)), ((2024, 5, 5), 0, (2024, 5, 5)),
                 ((2024, 2, 29), 12, (2025, 2, 28)), ((2024, 2, 29), 48, (2028, 2, 29)),
                 ((2024, 6, 15), -6, (2023, 12, 15)), ((2024, 6, 15), -18, (2022, 12, 15)),
                 ((2024, 1, 1), -24, (2022, 1, 1)), ((2024, 10, 31), 4, (2025, 2, 28)),
                 ((2024, 1, 30), 13, (2025, 2, 28))]
        for d, n, want in cases:
            self.assertEqual(m.add_months(D(*d), n), D(*want), (d, n))


class Others(unittest.TestCase):
    def test_days_inclusive(self):
        self.assertEqual(m.days_inclusive(D(2024, 2, 1), D(2024, 2, 1)), 1)
        self.assertEqual(m.days_inclusive(D(2024, 2, 1), D(2024, 3, 1)), 30)
        self.assertEqual(m.days_inclusive(D(2024, 2, 2), D(2024, 2, 1)), 0)
        self.assertEqual(m.days_inclusive(D(2024, 3, 1), D(2023, 3, 1)), 0)

    def test_overlap(self):
        a, b = (D(2024, 1, 1), D(2024, 1, 10)), (D(2024, 1, 10), D(2024, 1, 20))
        self.assertEqual(m.overlap(a, b), (D(2024, 1, 10), D(2024, 1, 10)))
        self.assertEqual(m.overlap(b, a), (D(2024, 1, 10), D(2024, 1, 10)))
        self.assertIsNone(m.overlap(a, (D(2024, 1, 11), D(2024, 1, 12))))
        self.assertEqual(m.overlap(a, (D(2024, 1, 3), D(2024, 1, 4))), (D(2024, 1, 3), D(2024, 1, 4)))
        self.assertEqual(m.overlap(a, a), a)
        with self.assertRaises(ValueError):
            m.overlap((D(2024, 1, 5), D(2024, 1, 4)), a)
        with self.assertRaises(ValueError):
            m.overlap(a, (D(2024, 1, 5), D(2024, 1, 4)))

    def test_business_days(self):
        self.assertEqual(m.business_days(D(2024, 1, 1), D(2024, 1, 7)), 5)
        self.assertEqual(m.business_days(D(2024, 1, 6), D(2024, 1, 7)), 0)
        self.assertEqual(m.business_days(D(2024, 1, 5), D(2024, 1, 8)), 2)
        self.assertEqual(m.business_days(D(2024, 1, 3), D(2024, 1, 3)), 1)
        self.assertEqual(m.business_days(D(2024, 1, 6), D(2024, 1, 6)), 0)
        self.assertEqual(m.business_days(D(2024, 1, 1), D(2024, 1, 31)), 23)
        self.assertEqual(m.business_days(D(2024, 1, 9), D(2024, 1, 8)), 0)

    def test_split_by_month(self):
        self.assertEqual(m.split_by_month(D(2024, 1, 20), D(2024, 3, 5)),
                         [(D(2024, 1, 20), D(2024, 1, 31)), (D(2024, 2, 1), D(2024, 2, 29)),
                          (D(2024, 3, 1), D(2024, 3, 5))])
        self.assertEqual(m.split_by_month(D(2023, 12, 30), D(2024, 1, 2)),
                         [(D(2023, 12, 30), D(2023, 12, 31)), (D(2024, 1, 1), D(2024, 1, 2))])
        self.assertEqual(m.split_by_month(D(2024, 5, 3), D(2024, 5, 9)), [(D(2024, 5, 3), D(2024, 5, 9))])
        self.assertEqual(m.split_by_month(D(2024, 5, 9), D(2024, 5, 3)), [])
        self.assertEqual(m.split_by_month(D(2024, 5, 1), D(2024, 5, 31)), [(D(2024, 5, 1), D(2024, 5, 31))])

    def test_gaps(self):
        s, e = D(2024, 1, 1), D(2024, 1, 31)
        r = [(D(2024, 1, 5), D(2024, 1, 10)), (D(2024, 1, 8), D(2024, 1, 12)), (D(2024, 1, 20), D(2024, 1, 25))]
        self.assertEqual(m.gaps(r, s, e), [(D(2024, 1, 1), D(2024, 1, 4)), (D(2024, 1, 13), D(2024, 1, 19)),
                                           (D(2024, 1, 26), D(2024, 1, 31))])
        self.assertEqual(m.gaps([], s, e), [(s, e)])
        self.assertEqual(m.gaps([(D(2023, 12, 1), D(2024, 2, 1))], s, e), [])
        self.assertEqual(m.gaps([(D(2024, 1, 1), D(2024, 1, 31))], s, e), [])
        self.assertEqual(m.gaps([(D(2024, 1, 1), D(2024, 1, 3)), (D(2024, 1, 4), D(2024, 1, 31))], s, e), [])
        self.assertEqual(m.gaps([(D(2023, 1, 1), D(2023, 1, 5)), (D(2024, 3, 1), D(2024, 3, 5))], s, e), [(s, e)])
        self.assertEqual(m.gaps(r, e, s), [])
        self.assertEqual(m.gaps([(D(2024, 1, 2), D(2024, 1, 30))], s, e), [(s, s), (e, e)])
        with self.assertRaises(ValueError):
            m.gaps([(D(2024, 1, 9), D(2024, 1, 8))], s, e)


if __name__ == "__main__":
    unittest.main()
