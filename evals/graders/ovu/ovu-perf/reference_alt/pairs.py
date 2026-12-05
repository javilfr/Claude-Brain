"""Pair counting for the settlement report."""
from collections import Counter


def pair_counts(nums, target):
    """Running-count version: O(n) time."""
    tally = Counter()
    result = [0] * len(nums)
    for pos, value in enumerate(nums):
        need = target - value
        if need in tally:
            result[pos] = tally[need]
        tally[value] += 1
    return result
