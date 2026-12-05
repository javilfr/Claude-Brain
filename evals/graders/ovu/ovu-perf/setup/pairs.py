"""Pair counting for the settlement report."""


def pair_counts(nums, target):
    """For each position j, count the earlier positions i < j with nums[i] + nums[j] == target.

    Returns a list of ints with the same length as nums. nums is not modified.
    Example: pair_counts([1, 3, 3, 1], 4) == [0, 1, 1, 2]
    """
    out = []
    for j in range(len(nums)):
        c = 0
        for i in range(j):
            if nums[i] + nums[j] == target:
                c += 1
        out.append(c)
    return out
