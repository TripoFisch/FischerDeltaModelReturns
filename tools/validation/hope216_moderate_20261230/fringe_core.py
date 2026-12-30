"""Spatial water fractions only. No storage, flow or terrain mutation."""

from dataclasses import dataclass
import numpy as np
from scipy.ndimage import binary_propagation
from scipy.optimize import isotonic_regression


@dataclass(frozen=True)
class Patch:
    membership: np.ndarray
    levels: np.ndarray
    fractions: np.ndarray
    onset_rank: np.ndarray
    max_tie: float

    def apply(self, stage):
        if not np.isfinite(stage):
            raise ValueError("Expected a finite water level")
        fraction = float(np.interp(stage, self.levels, self.fractions))
        active = self.onset_rank < fraction
        # An exact tie is never broken by how an array happened to be stored.
        assert abs(active.mean() - fraction) <= 0.5 * self.max_tie + 1.0e-10
        return active


def ranking(fields):
    """Fields are ordered most important first, smaller keys flood earlier."""
    f = [np.asarray(v, dtype=float) for v in fields]
    if (
        not f
        or f[0].ndim != 1
        or not len(f[0])
        or any(v.shape != f[0].shape or not np.isfinite(v).all() for v in f)
    ):
        raise ValueError("Expected consistent, finite rank keys")
    order = np.lexsort(f[::-1])
    boundary = np.any(np.diff(np.stack(f)[:, order], axis=1) != 0.0, axis=0)
    breaks = np.r_[0, np.flatnonzero(boundary) + 1, len(order)]
    mid = (breaks[:-1] + breaks[1:]) / (2.0 * len(order))
    sizes = np.diff(breaks)
    result = np.zeros(len(order))
    result[order] = np.repeat(mid, sizes)
    return result, float(max(sizes) / len(order))


def fit_patch(levels, visible, wet, where, keys, min_coverage):
    levels = np.asarray(levels, dtype=float)
    if (
        not 0.0 < min_coverage <= 1.0
        or not np.isfinite(levels).all()
        or not where.any()
        or visible.shape != wet.shape
        or visible.shape != (len(levels), *where.shape)
    ):
        raise ValueError("Inconsistent support")
    good = visible[:, where]
    votes = good & wet[:, where]
    seen = good.mean(axis=1) >= min_coverage
    if seen.sum() < 2:
        raise ValueError("Insufficient coverage")
    take = votes[seen].sum(axis=1) / good[seen].sum(axis=1)
    # Group equal stages first. The total weight per image is one.
    x, ix, n = np.unique(levels[seen], return_inverse=True, return_counts=True)
    if len(x) < 2:
        raise ValueError("Insufficient stage variation")
    y = isotonic_regression(np.bincount(ix, weights=take) / n, weights=n).x
    assert np.all(np.diff(y) >= 0) and y.min() >= 0 and y.max() <= 1.0
    rank, tie = ranking([a[where] for a in keys])
    return Patch(where.copy(), x, y, rank, tie)


def paint(shape, profiles, level):
    wet = np.zeros(shape, bool)
    placed = np.zeros(shape, bool)
    for profile in profiles:
        active = profile.membership
        if np.any(placed & active):
            raise ValueError("Overlapping domains")
        wet[active] = profile.apply(level)
        placed |= active
    return wet


def reach(access, origins, barriers):
    """Restrict access to four-face paths. A dry source does not create water."""
    if access.shape != origins.shape or access.shape != barriers.shape:
        raise ValueError("Geometry mismatch")
    allowed = access & ~barriers
    seeded = allowed & origins
    got = binary_propagation(seeded, mask=allowed)
    assert not np.any(got & ~allowed)
    return got


def checks():
    keys = np.array([[1.0, 2.0, 2.0], [1.0, 2.0, 2.0]])
    left = np.array([[True, True, True], [False, False, False]])
    level = np.arange(4.0)
    water = np.array([keys < z for z in [0.0, 1.5, 1.5, 3.0]])
    known = np.ones_like(water, bool)
    shifted = []
    for shift in [0, 17]:
        a = fit_patch(level + shift, known, water, left, [keys], 0.65)
        b = fit_patch(
            (level + shift)[::-1], known[::-1], water[::-1], ~left, [keys], 0.65
        )
        prior = np.zeros(keys.shape, bool)
        arrays = []
        for x in np.linspace(-1, 4, 21):
            w = paint(keys.shape, [a, b], x + shift)
            assert np.array_equal(w[0], w[1]) and not np.any(prior & ~w)
            assert np.array_equal(w, paint(keys.shape, [b, a], x + shift))
            prior = w
            arrays.append(w)
        shifted.append(arrays)
    assert np.array_equal(*shifted)
    blocked = np.zeros_like(left)
    blocked[:, 1] = True
    seeds = np.zeros_like(left)
    seeds[0, 0] = True
    assert reach(np.ones_like(left), seeds, blocked).sum() == 2
    assert not reach(~seeds, seeds, blocked).any()
    for fn in (
        lambda: a.apply(np.nan),
        lambda: paint(keys.shape, [a, a], 1.0),
        lambda: fit_patch(level, known & False, water, left, [keys], 0.65),
    ):
        try:
            fn()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid case accepted")
    return dict(
        monotone=True,
        translated=True,
        reversible_order=True,
        dry=True,
        blocked=True,
        invalid=3,
    )
