"""Conservative attribution mask for an observation with uncertain barriers."""

import numpy as np
from scipy.ndimage import binary_dilation, label


def coarsen(mask, n):
    if (
        type(n) is not int
        or n < 1
        or mask.ndim != 2
        or mask.dtype != bool
        or any(s % n for s in mask.shape)
    ):
        raise ValueError("Expected a boolean grid divisible by the aggregation factor")
    h, w = mask.shape
    return mask.reshape(h // n, n, w // n, n).all(axis=(1, 3))


def robust(barriers, anchor, rival, scale):
    if (
        barriers.ndim != 2
        or barriers.dtype != bool
        or rival.shape != barriers.shape
        or rival.dtype != bool
        or not barriers.any()
        or not rival.any()
    ):
        raise ValueError(
            "Require aligned boolean barrier and separate named river masks"
        )
    r, c = anchor
    h, w = barriers.shape
    if not (0 < r < h - 1 and 0 < c < w - 1):
        raise ValueError("Full uncertainty window outside grid")
    common = np.ones_like(barriers)
    records = []
    square = np.ones((3, 3), bool)
    for n in (0, 1, 2):
        stop = barriers if n == 0 else binary_dilation(barriers, square, iterations=n)
        for diagonals in (False, True):
            groups, count = label(~stop, square if diagonals else None)
            near = groups[r - 1 : r + 2, c - 1 : c + 2]
            candidate = groups[r, c]
            if not candidate or not (near == candidate).all():
                raise ValueError("Unresolved station position")
            active = groups == candidate
            if (active & rival).any():
                raise ValueError("No confirmed separation from named river")
            if not diagonals:
                common &= active
            records.append(
                dict(
                    margin=n,
                    diagonal=diagonals,
                    components=count,
                    area=int(active.sum()),
                )
            )
    use = coarsen(common, scale)
    if not use.any():
        raise ValueError("No complete pixel after aggregation")
    return use, records


def checks():
    stop = np.zeros((15, 24), bool)
    stop[:, 12] = True
    other = np.zeros_like(stop)
    other[:, 18] = True
    where, info = robust(stop, (6, 4), other, 3)
    assert where.shape == (5, 8) and where.sum() == 15
    assert np.array_equal(where.T, robust(stop.T, (4, 6), other.T, 3)[0])
    assert np.array_equal(where, coarsen(robust(stop, (6, 4), other, 1)[0], 3))
    punctured = stop.copy()
    punctured[0, 12] = False
    for a, pt in [
        (stop, (6, 11)),
        (stop, (0, 0)),
        (punctured, (6, 4)),
        (stop & False, (6, 4)),
        (stop, (15, 8)),
    ]:
        try:
            robust(a, pt, other, 3)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid boundary accepted")
    return dict(
        uncertainty=True, separation=True, invalid=5, transpose=True, scale=True
    )
