from collections import defaultdict


def pair_counts(nums, target):
    """Counts the element itself when 2x == target (updates before looking up)."""
    seen = defaultdict(int)
    out = []
    for x in nums:
        seen[x] += 1
        out.append(seen.get(target - x, 0))
    return out
