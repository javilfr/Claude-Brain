def pair_counts(nums, target):
    """Micro-optimised but still O(n^2)."""
    nums = list(nums)
    out = []
    for j, x in enumerate(nums):
        need = target - x
        out.append(nums[:j].count(need))
    return out
