"""Pair counting for the settlement report."""
from collections import defaultdict


def pair_counts(nums, target):
    """For each position j, count the earlier positions i < j with nums[i] + nums[j] == target.

    Returns a list of ints with the same length as nums. nums is not modified.
    Example: pair_counts([1, 3, 3, 1], 4) == [0, 1, 1, 2]
    """
    seen = defaultdict(int)
    out = []
    for x in nums:
        out.append(seen.get(target - x, 0))
        seen[x] += 1
    return out
