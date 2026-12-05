import unittest
from datetime import date as D

import daterange as dr


class DaysInclusive(unittest.TestCase):
    def test_same_day_is_one(self):
        self.assertEqual(dr.days_inclusive(D(2024, 2, 1), D(2024, 2, 1)), 1)

    def test_span(self):
        self.assertEqual(dr.days_inclusive(D(2024, 2, 1), D(2024, 3, 1)), 30)

    def test_reversed_is_zero(self):
        self.assertEqual(dr.days_inclusive(D(2024, 2, 2), D(2024, 2, 1)), 0)
        self.assertEqual(dr.days_inclusive(D(2024, 2, 10), D(2024, 2, 1)), 0)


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

    def test_bad_range_raises(self):
        bad = (D(2024, 1, 5), D(2024, 1, 4))
        with self.assertRaises(ValueError):
            dr.overlap(bad, self.A)
        with self.assertRaises(ValueError):
            dr.overlap(self.A, bad)


class Merge(unittest.TestCase):
    def test_adjacent_ranges_are_merged(self):
        got = dr.merge([(D(2024, 1, 1), D(2024, 1, 5)), (D(2024, 1, 6), D(2024, 1, 9))])
        self.assertEqual(got, [(D(2024, 1, 1), D(2024, 1, 9))])

    def test_adjacent_over_year_end(self):
        got = dr.merge([(D(2024, 1, 1), D(2024, 1, 2)), (D(2023, 12, 31), D(2023, 12, 31))])
        self.assertEqual(got, [(D(2023, 12, 31), D(2024, 1, 2))])

    def test_gap_of_one_day_is_kept(self):
        r = [(D(2024, 1, 1), D(2024, 1, 5)), (D(2024, 1, 7), D(2024, 1, 9))]
        self.assertEqual(dr.merge(r), r)

    def test_unsorted_overlapping_and_nested(self):
        r = [(D(2024, 3, 1), D(2024, 3, 3)), (D(2024, 1, 1), D(2024, 2, 1)), (D(2024, 1, 10), D(2024, 1, 12)),
             (D(2024, 1, 30), D(2024, 2, 10))]
        self.assertEqual(dr.merge(r), [(D(2024, 1, 1), D(2024, 2, 10)), (D(2024, 3, 1), D(2024, 3, 3))])

    def test_empty_and_single(self):
        self.assertEqual(dr.merge([]), [])
        self.assertEqual(dr.merge([(D(2024, 1, 1), D(2024, 1, 1))]), [(D(2024, 1, 1), D(2024, 1, 1))])

    def test_bad_range_raises(self):
        with self.assertRaises(ValueError):
            dr.merge([(D(2024, 1, 2), D(2024, 1, 1))])

    def test_input_unchanged(self):
        r = [(D(2024, 1, 6), D(2024, 1, 9)), (D(2024, 1, 1), D(2024, 1, 5))]
        before = list(r)
        dr.merge(r)
        self.assertEqual(r, before)


class AddMonths(unittest.TestCase):
    def check(self, d, n, want):
        self.assertEqual(dr.add_months(D(*d), n), D(*want))

    def test_forward(self):
        self.check((2024, 1, 15), 1, (2024, 2, 15))
        self.check((2024, 12, 5), 1, (2025, 1, 5))
        self.check((2024, 12, 5), 25, (2027, 1, 5))

    def test_zero(self):
        self.check((2024, 5, 5), 0, (2024, 5, 5))

    def test_backward_across_year(self):
        self.check((2024, 1, 15), -1, (2023, 12, 15))
        self.check((2024, 1, 15), -13, (2022, 12, 15))
        self.check((2024, 6, 15), -6, (2023, 12, 15))
        self.check((2024, 1, 15), -12, (2023, 1, 15))

    def test_clamps_to_month_end(self):
        self.check((2024, 1, 31), 1, (2024, 2, 29))
        self.check((2023, 1, 31), 1, (2023, 2, 28))
        self.check((2024, 3, 31), -1, (2024, 2, 29))
        self.check((2024, 2, 29), 12, (2025, 2, 28))
        self.check((2024, 10, 31), 4, (2025, 2, 28))


class BusinessDays(unittest.TestCase):
    def test_week_and_weekend(self):
        self.assertEqual(dr.business_days(D(2024, 1, 1), D(2024, 1, 7)), 5)
        self.assertEqual(dr.business_days(D(2024, 1, 6), D(2024, 1, 7)), 0)

    def test_single_days(self):
        self.assertEqual(dr.business_days(D(2024, 1, 3), D(2024, 1, 3)), 1)
        self.assertEqual(dr.business_days(D(2024, 1, 6), D(2024, 1, 6)), 0)
        self.assertEqual(dr.business_days(D(2024, 1, 7), D(2024, 1, 7)), 0)

    def test_friday_to_monday(self):
        self.assertEqual(dr.business_days(D(2024, 1, 5), D(2024, 1, 8)), 2)

    def test_reversed_is_zero(self):
        self.assertEqual(dr.business_days(D(2024, 1, 9), D(2024, 1, 8)), 0)


class SplitByMonth(unittest.TestCase):
    def test_three_months(self):
        self.assertEqual(dr.split_by_month(D(2024, 1, 20), D(2024, 3, 5)),
                         [(D(2024, 1, 20), D(2024, 1, 31)), (D(2024, 2, 1), D(2024, 2, 29)),
                          (D(2024, 3, 1), D(2024, 3, 5))])

    def test_year_end(self):
        self.assertEqual(dr.split_by_month(D(2023, 12, 30), D(2024, 1, 2)),
                         [(D(2023, 12, 30), D(2023, 12, 31)), (D(2024, 1, 1), D(2024, 1, 2))])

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

    def test_ranges_outside_window(self):
        r = [(D(2023, 1, 1), D(2023, 1, 5)), (D(2024, 3, 1), D(2024, 3, 5))]
        self.assertEqual(dr.gaps(r, self.S, self.E), [(self.S, self.E)])

    def test_one_day_gaps_at_edges(self):
        self.assertEqual(dr.gaps([(D(2024, 1, 2), D(2024, 1, 30))], self.S, self.E),
                         [(self.S, self.S), (self.E, self.E)])

    def test_reversed_window_and_bad_range(self):
        self.assertEqual(dr.gaps([], self.E, self.S), [])
        with self.assertRaises(ValueError):
            dr.gaps([(D(2024, 1, 9), D(2024, 1, 8))], self.S, self.E)


if __name__ == "__main__":
    unittest.main()
