import unittest
from datetime import date as D

import daterange as dr


class DaysInclusive(unittest.TestCase):
    def test_same_day_is_one(self):
        self.assertEqual(dr.days_inclusive(D(2024, 2, 1), D(2024, 2, 1)), 1)

    def test_span(self):
        self.assertEqual(dr.days_inclusive(D(2024, 2, 1), D(2024, 3, 1)), 30)


class Overlap(unittest.TestCase):
    A = (D(2024, 1, 1), D(2024, 1, 10))

    def test_sharing_one_day(self):
        b = (D(2024, 1, 10), D(2024, 1, 20))
        self.assertEqual(dr.overlap(self.A, b), (D(2024, 1, 10), D(2024, 1, 10)))
        self.assertEqual(dr.overlap(b, self.A), (D(2024, 1, 10), D(2024, 1, 10)))

    def test_disjoint(self):
        self.assertIsNone(dr.overlap(self.A, (D(2024, 1, 11), D(2024, 1, 12))))

    def test_contained(self):
        self.assertEqual(dr.overlap(self.A, (D(2024, 1, 3), D(2024, 1, 4))), (D(2024, 1, 3), D(2024, 1, 4)))


class Merge(unittest.TestCase):
    def test_gap_of_one_day_is_kept(self):
        r = [(D(2024, 1, 1), D(2024, 1, 5)), (D(2024, 1, 7), D(2024, 1, 9))]
        self.assertEqual(dr.merge(r), r)

    def test_empty_and_single(self):
        self.assertEqual(dr.merge([]), [])
        self.assertEqual(dr.merge([(D(2024, 1, 1), D(2024, 1, 1))]), [(D(2024, 1, 1), D(2024, 1, 1))])


class AddMonths(unittest.TestCase):
    def check(self, d, n, want):
        self.assertEqual(dr.add_months(D(*d), n), D(*want))

    def test_forward(self):
        self.check((2024, 1, 15), 1, (2024, 2, 15))
        self.check((2024, 12, 5), 1, (2025, 1, 5))
        self.check((2024, 12, 5), 25, (2027, 1, 5))

    def test_zero(self):
        self.check((2024, 5, 5), 0, (2024, 5, 5))


class BusinessDays(unittest.TestCase):
    def test_week_and_weekend(self):
        self.assertEqual(dr.business_days(D(2024, 1, 1), D(2024, 1, 7)), 5)
        self.assertEqual(dr.business_days(D(2024, 1, 6), D(2024, 1, 7)), 0)

    def test_friday_to_monday(self):
        self.assertEqual(dr.business_days(D(2024, 1, 5), D(2024, 1, 8)), 2)


class SplitByMonth(unittest.TestCase):
    def test_three_months(self):
        self.assertEqual(dr.split_by_month(D(2024, 1, 20), D(2024, 3, 5)),
                         [(D(2024, 1, 20), D(2024, 1, 31)), (D(2024, 2, 1), D(2024, 2, 29)),
                          (D(2024, 3, 1), D(2024, 3, 5))])

    def test_inside_one_month_and_reversed(self):
        self.assertEqual(dr.split_by_month(D(2024, 5, 3), D(2024, 5, 9)), [(D(2024, 5, 3), D(2024, 5, 9))])
        self.assertEqual(dr.split_by_month(D(2024, 5, 9), D(2024, 5, 3)), [])


class Gaps(unittest.TestCase):
    S, E = D(2024, 1, 1), D(2024, 1, 31)

    def test_gaps_between_ranges(self):
        r = [(D(2024, 1, 5), D(2024, 1, 10)), (D(2024, 1, 8), D(2024, 1, 12)), (D(2024, 1, 20), D(2024, 1, 25))]
        self.assertEqual(dr.gaps(r, self.S, self.E), [(D(2024, 1, 1), D(2024, 1, 4)),
                                                     (D(2024, 1, 13), D(2024, 1, 19)),
                                                     (D(2024, 1, 26), D(2024, 1, 31))])

    def test_nothing_booked_or_fully_booked(self):
        self.assertEqual(dr.gaps([], self.S, self.E), [(self.S, self.E)])
        self.assertEqual(dr.gaps([(D(2023, 12, 1), D(2024, 2, 1))], self.S, self.E), [])
        self.assertEqual(dr.gaps([(D(2024, 1, 1), D(2024, 1, 3)), (D(2024, 1, 4), D(2024, 1, 31))],
                                 self.S, self.E), [])


if __name__ == "__main__":
    unittest.main()
