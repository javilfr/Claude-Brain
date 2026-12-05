def pair_counts(nums, target):
    """Tracks only whether a value was seen, so duplicates count once."""
    seen = set()
    out = []
    for x in nums:
        out.append(1 if (target - x) in seen else 0)
        seen.add(x)
    return out
