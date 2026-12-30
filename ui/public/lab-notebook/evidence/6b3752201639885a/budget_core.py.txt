"""Conditional storage under a localized terrain hypothesis."""

from dataclasses import dataclass

import numpy as np

from storage216 import Storage, saddle


def centered(ref, target, limit=None):
    """Least squares departure subject to zero total change and a symmetric cap."""
    v = np.asarray(target, dtype=float) - np.asarray(ref, dtype=float)
    if (
        v.ndim != 1
        or not v.size
        or not np.isfinite(v).all()
        or np.shape(ref) != np.shape(target)
        or limit is not None
        and not (np.isfinite(limit) and limit > 0)
    ):
        raise ValueError("Expected two finite vectors and a positive optional bound")
    if limit is None:
        y = v - v.mean()
    else:
        # Clip v minus one common Lagrange multiplier. Its sum is nonincreasing.
        low, high = v.min() - limit, v.max() + limit
        for i in range(72):
            mid = 0.5 * (low + high)
            if np.clip(v - mid, -limit, limit).sum() > 0:
                low = mid
            else:
                high = mid
        y = np.clip(v - 0.5 * (low + high), -limit, limit)
        assert abs(y).max() <= limit
    assert abs(y.mean()) < 1e-12
    return np.asarray(ref) + y


@dataclass(frozen=True)
class Volume:
    bed: np.ndarray
    entrance: np.ndarray
    law: Storage

    @classmethod
    def make(cls, z, channel, barrier, area):
        if (
            z.shape != channel.shape
            or z.shape != barrier.shape
            or z.ndim != 2
            or not np.isfinite(z).all()
        ):
            raise ValueError("Expected aligned finite elevations and masks")
        start = channel & ~barrier
        fringe = saddle(z, start, ~start & ~barrier, barrier)
        active = np.isfinite(fringe)
        contour = np.where(start, z, fringe)
        assert not np.any(active & start) and not np.any(barrier & np.isfinite(contour))
        assert np.all(contour >= z)
        return cls(z.copy(), contour, Storage(z[start], fringe[active], area))

    def water(self, h):
        volume = sum(self.law.volumes(h))
        assert (
            abs(volume - np.maximum(h - self.entrance, 0.0).sum() * self.law.area)
            < 1e-5
        )
        return volume

    def match(self, goal):
        h = self.law.level(goal)
        err = abs(self.water(h) - goal)
        assert err < 1e-5
        return h, err


def checks():
    src = np.array([0.0, 2.0, 2.0, 2.0, 2.0, 3.0])
    objective = np.array([1.0, 2.0, 0.5, 0.5, 0.5, 5.0])
    for l in (None, 0.12):
        dest = centered(src, objective, l)
        assert np.allclose(
            dest, centered(src[::-1] + 12, objective[::-1] + 12, l)[::-1] - 12
        )
        assert np.allclose(centered(src, src + 2.0, l), src)
        assert dest[2] == dest[3] == dest[4]
        assert abs(sum(dest - src)) < 1e-10
    for a, b, c in [(src, np.zeros(4), 1.0), (src, src, 0.0), (src, src + np.nan, 0.2)]:
        try:
            centered(a, b, c)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid shape, cost or limits passed")
    z = np.array([[0.0, 2.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 1.0, 0.0]])
    seed = np.zeros_like(z, bool)
    seed[:, 0] = True
    barrier = np.zeros_like(seed)
    barrier[:, 3] = True
    w = Volume.make(z, seed, barrier, 2.0)
    assert np.isinf(w.entrance[:, 3:]).all()
    assert np.array_equal(
        w.entrance, Volume.make(z.T, seed.T, barrier.T, 2.0).entrance.T
    )
    assert w.water(1.5) == 9.0
    levels = np.r_[np.arange(50), np.arange(50)[::-1]]
    matched = [w.match(t)[0] for t in levels]
    assert np.all(np.diff(matched[:50]) > 0) and matched == matched[::-1]
    return dict(
        matched=len(matched), translation=True, symmetry=True, ties=True, invalid=3
    )
