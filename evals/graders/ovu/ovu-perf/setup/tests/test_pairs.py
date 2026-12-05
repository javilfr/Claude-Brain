import unittest

from pairs import pair_counts


class PairCountTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(pair_counts([1, 3, 3, 1], 4), [0, 1, 1, 2])

    def test_empty(self):
        self.assertEqual(pair_counts([], 5), [])

    def test_no_self_pair(self):
        self.assertEqual(pair_counts([2], 4), [0])
        self.assertEqual(pair_counts([2, 2, 2], 4), [0, 1, 2])

    def test_negatives(self):
        self.assertEqual(pair_counts([-1, 1, 0, 0], 0), [0, 1, 0, 1])

    def test_input_unchanged(self):
        data = [3, 1, 2]
        pair_counts(data, 4)
        self.assertEqual(data, [3, 1, 2])
