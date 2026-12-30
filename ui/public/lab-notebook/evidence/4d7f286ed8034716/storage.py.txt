"""Flooded fractions with a separate vertical distribution per fixed-area cell."""
import math
import numpy as np


def slices(elevation, weights, n):
    """Average height within equal-area bins. Preserve all of the input first moment."""
    order = np.argsort(elevation)
    heights = np.asarray(elevation)[order]
    weights = np.asarray(weights, dtype=float)[order]
    if not (len(weights) and n >= 1 and np.isfinite(heights).all()
            and np.isfinite(weights).all() and np.all(weights > 0)):
        raise ValueError("missing terrain or area")
    x = np.r_[0., weights.cumsum()]
    y = np.r_[0., (weights * heights).cumsum()]
    return np.diff(np.interp(np.linspace(0., x[-1], n+1), x, y)) * n / x[-1]


class Storage:
    def __init__(self, levels, weights):
        order = np.argsort(levels)
        self.z = np.array(levels, dtype=float)[order]
        w = np.array(weights, dtype=float)[order]
        if not (w.size and np.isfinite(self.z).all() and np.isfinite(w).all() and np.all(w > 0)):
            raise ValueError("positive area required at finite bed elevations")
        self.a = np.r_[0., w.cumsum()]
        self.b = np.r_[0., (w * self.z).cumsum()]
        self.knots = np.maximum.accumulate(self.z * self.a[:-1] - self.b[:-1])

    def volume(self, stage):
        n = np.searchsorted(self.z, stage, side='left')
        return np.maximum(0., stage * self.a[n] - self.b[n])

    def stage(self, volume):
        if volume < 0 or not math.isfinite(volume):
            raise ValueError('invalid volume')
        if volume == 0:
            return self.z[0]
        n = np.searchsorted(self.knots, volume, side='right')
        return (volume + self.b[n]) / self.a[n]


def threshold(z, fraction):
    # The study uses strict majority, but allows exactly 90% core coverage.
    rank = len(z) // 2 if fraction == .5 else math.ceil(fraction * len(z)) - 1
    return np.sort(z)[rank]


def verify():
    generator = np.random.default_rng(491)
    worst = 0.
    for n in (1, 8, 39, 100):
        for case in range(50):
            z = np.round(generator.normal(0., 1., n), 1)
            area = generator.uniform(.01, 100., n)
            for count in (1, 8, 16):
                compact = slices(z, area, count)
                a = np.full(count, area.sum() / count)
                assert abs(compact @ a - z @ area) < 1.e-8
                curve = Storage(compact, a)
                assert curve.volume(curve.z[0]) == 0 and curve.stage(0) == curve.z[0]
                assert abs(curve.volume(10.) - (10.-z) @ area) < 1.e-8
                steps = np.sort(np.r_[curve.z, generator.uniform(-4., 6., 16)])
                assert np.all(np.diff(curve.volume(steps)) >= -1.e-9)
                for v in curve.volume(steps):
                    reconstructed = np.maximum(curve.stage(v)-compact, 0.) @ a
                    worst = max(worst, abs(reconstructed-v) / max(1., v))
    assert worst < 1.e-7
    return dict(curves=600, max_error=float(worst))


if __name__ == '__main__':
    print(verify())
