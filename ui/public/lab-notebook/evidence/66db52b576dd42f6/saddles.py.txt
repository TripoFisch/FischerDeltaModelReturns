"""Lowest pass to a receding water body and conservative local storage.

A drain denotes the ideal receiving surface of a geometric sensitivity check.
No routing to a channel, reservoir, or pump is prescribed here.
"""

from heapq import heapify, heappop, heappush
import numpy as np
from scipy import ndimage


def passes(heights, interior, drains, diagonal=False):
    """Minimum over paths of the highest bed on the path. Infinity if isolated."""
    assert heights.ndim == 2 and heights.shape == interior.shape == drains.shape
    assert np.any(drains) and not np.any(drains & ~interior)
    assert np.all(np.isfinite(heights[interior]))
    shape = (heights.shape[0] + 2, heights.shape[1] + 2)
    n = shape[1]
    offsets = [1, -1, n, -n]
    if diagonal:
        offsets += [n - 1, n + 1, -n - 1, -n + 1]
    # A padded rim forbids row wrap. Push a neighbour once. A later parent
    # cannot lower its pass because parents leave the queue in ascending order.
    bed = np.pad(heights, 1).ravel().tolist()
    seen = bytearray(np.pad((~interior) | drains, 1, constant_values=True).tobytes())
    result = [float("inf")] * len(bed)
    queue = []
    for pos in np.flatnonzero(np.pad(drains, 1)).tolist():
        result[pos] = bed[pos]
        queue.append((bed[pos], pos))
    heapify(queue)
    while queue:
        level, cell = heappop(queue)
        for offset in offsets:
            other = cell + offset
            if seen[other]:
                continue
            seen[other] = 1
            reach = max(level, bed[other])
            result[other] = reach
            heappush(queue, (reach, other))
    return np.array(result, dtype=float).reshape(shape)[1:-1, 1:-1]


def lowpoints(heights, interior, level, diagonal=False):
    """Choose the lowest pixel per terminal island of water, largest area first."""
    links = ndimage.generate_binary_structure(2, 2 if diagonal else 1)
    parts, n = ndimage.label(interior & (heights < level), links)
    assert n > 0
    sizes = np.bincount(parts.ravel())
    # Row-major label order breaks area ties. Within a pool use the first
    # occurrence of its minimum, including exact-flat surveys.
    order = 1 + np.argsort(-sizes[1:], kind="stable")
    roots = []
    for label in order[:4]:
        where = np.flatnonzero(parts.ravel() == label)
        roots.append(int(where[heights.ravel()[where].argmin()]))
    return roots, sizes[order]


def report_balance(request, actual):
    error = abs(request - actual)
    assert error <= 1e-4 + 1e-9 * request
    return float(error)


class Sump:
    """Water in a bed cell equals fixed depth plus any depth above the pass."""

    def __init__(self, z, crest, initial, area, curve):
        assert np.all(crest >= z)
        self.z = z
        self.area = area
        # A local high cannot retain more water than was present initially.
        # Pixels above the starting stage remain dry, even if unreachable.
        self.floor = np.maximum(z, np.minimum(crest, initial))
        self.fixed = float((self.floor - z).sum() * area)
        self.curve = curve(self.floor, area)
        self.initial = float(np.maximum(initial - z, 0).sum() * area)
        report_balance(self.initial, self.fixed + self.curve.volume(initial))

    def at_volume(self, volume):
        """Return infeasible if the control removes more than can leave."""
        assert 0 <= volume <= self.initial + 1e-4
        if volume < self.fixed:
            return None
        surface = float(self.curve.elevation(volume - self.fixed))
        water = np.maximum(self.floor, surface) - self.z
        assert water.min() >= 0
        residual = report_balance(volume, water.sum() * self.area)
        return water > 0, surface, residual


def check(curve):
    # This depression connects across a 2 m high pass. A masked pixel
    # blocks a separate depression completely. Its initial water must stay.
    z = np.array([[0.0, 2.0, -1.0, 0.0, -1.0]])
    domain = np.array([[True, True, True, False, True]])
    drain = np.array([[True, False, False, False, False]])
    crest = passes(z, domain, drain)
    np.testing.assert_array_equal(crest, [[0.0, 2.0, 2.0, np.inf, np.inf]])
    q = Sump(z[domain], crest[domain], 3.0, 2.0, curve)
    assert q.fixed == 14 and q.initial == 24
    assert q.at_volume(13.0) is None
    wet, h, _ = q.at_volume(16.0)
    assert h == 1.0
    np.testing.assert_array_equal(wet, [True, False, True, True])
    early = Sump(z[domain], crest[domain], 1.0, 2.0, curve)
    assert early.fixed == 8.0 and early.initial == 10.0
    same = np.zeros((3, 3))
    selected = np.eye(3, dtype=bool)
    seed = np.zeros_like(selected)
    seed[0, 0] = True
    assert np.isinf(passes(same, selected, seed)[2, 2])
    assert passes(same, selected, seed, True)[2, 2] == 0.0
    both = np.ones_like(selected)
    test = passes(same, both, seed)
    assert not test.any()
    roots, sizes = lowpoints(same, both, 1.0)
    assert roots == [0] and sizes.tolist() == [9]
    # Independent flood-fill at each distinct threshold on small grids.
    rng = np.random.default_rng(348)
    count = 0
    for diagonal in (False, True):
        for _ in range(12):
            field = rng.integers(-5, 8, (13, 11))
            valid = rng.random(field.shape) > 0.15
            seeds = valid & (rng.random(field.shape) > 0.92)
            assert np.any(seeds)
            crest = passes(field, valid, seeds, diagonal)
            for h in np.unique(field):
                below = valid & (field <= h)
                flooded = ndimage.binary_propagation(
                    seeds & below,
                    mask=below,
                    structure=ndimage.generate_binary_structure(
                        2, 2 if diagonal else 1
                    ),
                )
                np.testing.assert_array_equal(flooded, crest <= h)
                count += 1
    return count
