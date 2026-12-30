"""Reference storage budget for an optional, reversible bank fringe.

Exterior pixels become active above the lowest connecting saddle. This counts
only connected volume above that elevation. It deliberately omits trapped
water below a sill and does not simulate travel time or breach discharge.
The core footprint is retained exactly for every candidate.
"""

from heapq import heapify, heappop, heappush

import numpy as np
from scipy.ndimage import binary_dilation


def saddle(z, core, extra, barrier):
    """Return the minimum pass height from any allowed wet core cell.

    Four-face paths require every crossed cell, including the source and
    destination, to be free of mapped barriers. No diagonal corner crossing.
    Returned elevations apply only to additional storage.
    """
    if z.ndim != 2 or any(
        m.shape != z.shape or m.dtype != bool for m in (core, extra, barrier)
    ):
        raise ValueError(
            "regular elevation grid and three aligned boolean masks required"
        )
    if np.any(core & extra) or not np.isfinite(z[core | extra]).all():
        raise ValueError("overlapping footprints or non-finite elevations")
    allowed = extra & ~barrier
    start = core & ~barrier & binary_dilation(allowed)
    level = np.full(z.shape, np.inf)
    level[start] = z[start]
    heap = [(float(z[i, j]), i, j) for i, j in zip(*np.nonzero(start))]
    heapify(heap)
    rows, cols = z.shape
    while heap:
        h, i, j = heappop(heap)
        if h != level[i, j]:
            continue
        for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
            if not (0 <= a < rows and 0 <= b < cols and allowed[a, b]):
                continue
            candidate = max(h, float(z[a, b]))
            if candidate < level[a, b]:
                level[a, b] = candidate
                heappush(heap, (candidate, a, b))
    level[start] = np.inf
    return level


class Storage:
    """Piecewise linear volume in m3 with a constant horizontal pixel area."""

    def __init__(self, core_bed, extra_bed, area):
        if not np.isfinite(area) or area <= 0:
            raise ValueError("positive finite area required")
        self.core = np.asarray(core_bed, dtype=float).ravel()
        self.fringe = np.asarray(extra_bed, dtype=float).ravel()
        if (
            not self.core.size
            or not np.isfinite(self.core).all()
            or not np.isfinite(self.fringe).all()
        ):
            raise ValueError("need a core and finite reachable elevations")
        self.area = area
        elevations = np.sort(np.r_[self.core, self.fringe])
        self.elevations = elevations
        capacity = (
            np.r_[0.0, np.cumsum(np.diff(elevations) * np.arange(1, len(elevations)))]
            * area
        )
        self.capacity = capacity

    def level(self, volume):
        if not np.isfinite(volume) or volume < 0:
            raise ValueError("nonnegative volume required")
        k = np.searchsorted(self.capacity, volume, side="right") - 1
        return float(
            self.elevations[k] + (volume - self.capacity[k]) / (self.area * (k + 1))
        )

    def volumes(self, h):
        return tuple(
            float(np.maximum(h - bed, 0).sum() * self.area)
            for bed in (self.core, self.fringe)
        )


def checks():
    bed = np.array([[1.0, 4.0, 2.0, 1.0, 5.0, -0.5], [0.0, 3.0, 1.0, 3.0, 6.0, -0.5]])
    core = np.zeros_like(bed, dtype=bool)
    core[:, 0] = True
    barrier = np.zeros_like(core)
    barrier[:, 4] = True
    added = saddle(bed, core, ~core, barrier)
    assert np.isinf(added[:, 0]).all() and np.isinf(added[:, 4:]).all()
    assert np.array_equal(added[:, 1:4], np.array([[4.0, 3.0, 3.0], [3.0, 3.0, 3.0]]))
    assert np.array_equal(added, saddle(bed.T, core.T, ~core.T, barrier.T).T)
    assert np.array_equal(
        added, saddle(bed[::-1], core[::-1], ~core[::-1], barrier[::-1])[::-1]
    )
    assert np.isinf(saddle(bed, core, ~core, core)).all()
    blocked = saddle(bed, core, ~core, barrier | np.array([[False], [True]]))
    assert blocked[0, 3] == 4.0
    dry = Storage(bed[core], [], 2.0)
    wc = Storage(bed[core], added[np.isfinite(added)], 2.0)
    assert (
        wc.level(0.0) == 0.0
        and wc.level(10.0) == 3.0
        and wc.volumes(3.0) == (10.0, 0.0)
    )
    levels = []
    for volume in np.r_[np.linspace(0, 40, 81), np.linspace(40, 0, 81)]:
        h = wc.level(volume)
        a, b = wc.volumes(h)
        assert abs(a + b - volume) < 1e-10 and h <= dry.level(volume) + 1e-10
        levels.append(h)
    assert levels == levels[::-1] and np.all(np.diff(levels[:81]) > 0)
    for fn, args in [
        (wc.level, (-1.0,)),
        (Storage, ([0.0], [np.inf], 2.0)),
        (saddle, (bed, core, core, barrier)),
        (saddle, (bed, core, ~core, barrier.astype(int))),
    ]:
        try:
            fn(*args)
        except ValueError:
            continue
        raise AssertionError("invalid geometry or volume accepted")
    return dict(
        connected=True,
        dry=True,
        transposed=True,
        reversed=True,
        blocked=True,
        cycles=162,
        invalid=4,
    )


if __name__ == "__main__":
    assert __debug__
    print(checks())
