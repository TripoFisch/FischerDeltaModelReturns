import math

import numpy as np


def effective_storage(z, a, stage, target, original_bottom):
    """Preserve the active area curve and book the remaining deep volume.

    Deep water below the lowest modeled level is not a measured bottom
    profile. Represent the required fixed inventory with one linear ramp.
    Preserve the source curve above the anchor and check support after solving.
    """
    from cache_hypothesis import volume

    anchor = min(0.0, stage)
    shallow = volume(z, a, stage) - volume(z, a, anchor)
    stored = target - shallow
    waterline = float(np.interp(anchor, z, a))
    bottom = anchor - 2 * stored / (waterline + 1.0)
    if not original_bottom <= bottom < anchor or waterline <= 1.0:
        raise ValueError("unrepresentable deep volume within the prior basin")
    keep = z > anchor
    levels = np.r_[bottom, anchor, z[keep]]
    values = np.r_[1.0, waterline, a[keep]]
    matched = volume(levels, values, stage)
    assert np.all(np.diff(levels) > 0) and np.all(np.diff(values) >= 0)
    assert math.isclose(matched, target, rel_tol=1e-10)
    return (
        levels,
        values,
        {
            "anchor_m": anchor,
            "bookkeeping_bottom_m": bottom,
            "constant_m3": stored,
            "natural_m3": volume(z, a, stage),
            "target_m3": target,
            "matched_m3": matched,
        },
    )
