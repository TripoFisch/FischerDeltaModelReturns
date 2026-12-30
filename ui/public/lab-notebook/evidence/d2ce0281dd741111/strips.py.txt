"""Fit an integrated stage-width-area section to ordinary surveyed visits."""

from dataclasses import dataclass
import numpy as np
from scipy.optimize import nnls


@dataclass(frozen=True)
class Section:
    heights: np.ndarray
    widths: np.ndarray
    capacity: np.ndarray

    @classmethod
    def build(cls, beds, strips):
        z, w = (np.asarray(x, dtype=float) for x in [beds, strips])
        if (
            z.ndim != 1
            or z.shape != w.shape
            or not np.isfinite(z + w).all()
            or not (w >= 0).all()
            or not w.any()
        ):
            raise ValueError("Finite nonnegative strip widths required")
        unique, index = np.unique(z, return_inverse=True)
        parts = np.bincount(index, weights=w)
        active = parts > 0.0
        z = unique[active]
        total = np.cumsum(parts[active])
        a = np.r_[0.0, np.cumsum(np.diff(z) * total[:-1])]
        return cls(z, total, a)

    @classmethod
    def fit(cls, stages, widths, areas):
        h, b, a = (np.asarray(x, dtype=float) for x in (stages, widths, areas))
        if (
            h.ndim != 1
            or a.shape != h.shape
            or b.shape != h.shape
            or h.size < 2
            or not (np.isfinite(h + b + a).all() and (b > 0).all() and (a > 0).all())
        ):
            raise ValueError("Finite stages and positive area and width required")
        order = np.lexsort([a, b, h])
        h, a, b = h[order], a[order], b[order]
        levels = np.unique(h)
        z = np.unique(np.r_[h - a / b, 0.5 * (levels[1:] + levels[:-1])])
        span = h[:, None] - z
        w0 = np.median(b)
        a0 = np.median(a)
        terms = np.vstack([(span > 0.0) / w0, np.maximum(span, 0.0) / a0])
        widths, _ = nnls(terms, np.r_[b / w0, a / a0], maxiter=20 * len(z))
        return cls.build(z, widths)

    def predict(self, h):
        if not np.isfinite(h):
            raise ValueError("Non-finite stage")
        k = np.searchsorted(self.heights, h, side="left") - 1
        if k < 0:
            return [0.0, 0.0]
        return [
            float(self.widths[k]),
            float(self.capacity[k] + (h - self.heights[k]) * self.widths[k]),
        ]

    def level(self, a):
        if not (np.isfinite(a) and a >= 0.0):
            raise ValueError("Nonnegative finite area required")
        k = np.searchsorted(self.capacity, a, side="right") - 1
        return float(self.heights[k] + (a - self.capacity[k]) / self.widths[k])


def checks():
    sample = Section.build([1.0, 0.0, 1.0, 2.0], [2.0, 3.0, 4.0, 0.0])
    assert (
        sample.predict(0.0) == [0.0, 0.0]
        and sample.predict(1.0) == [3.0, 3.0]
        and sample.predict(2.0) == [9.0, 12.0]
    )
    assert sample.level(0) == 0.0 and sample.level(3.0) == 1.0
    h = np.array([0.25, 0.75, 1.25, 1.75])
    b, a = np.array([sample.predict(v) for v in h]).T
    first = Section.fit(h, b, a)
    shifted = Section.fit(h[::-1] + 10, b[::-1], a[::-1])
    for t in np.linspace(-1.0, 4.0, 101):
        assert np.allclose(first.predict(t), shifted.predict(t + 10.0))
        w, y = first.predict(t)
        if y > 0:
            assert abs(first.level(y) - t) < 1e-10
    for bad in [
        lambda: Section.build([1], [0]),
        lambda: Section.fit(h, -b, a),
        lambda: first.predict(np.inf),
        lambda: first.level(-1.0),
    ]:
        try:
            bad()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid input accepted")
    return dict(inverted=True, ties=True, translated=True, shuffled=True, invalid=4)
