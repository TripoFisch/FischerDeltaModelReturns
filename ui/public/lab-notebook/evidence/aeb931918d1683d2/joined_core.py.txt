"""Inside-support monotone correction that exactly rejoins a baseline law."""

from dataclasses import dataclass
import numpy as np
from scipy.optimize import isotonic_regression


@dataclass(frozen=True)
class Profile:
    law: object
    flow: np.ndarray
    direct: np.ndarray
    constrained: np.ndarray

    @classmethod
    def fit(cls, law, q, width, area):
        Q, W, A = (np.asarray(v, dtype=float) for v in (q, width, area))
        if (
            Q.ndim != 1
            or W.shape != Q.shape
            or A.shape != Q.shape
            or len(Q) < 8
            or not (np.isfinite(Q + W + A).all() and min(Q.min(), W.min(), A.min()) > 0)
        ):
            raise ValueError("Expected at least eight finite positive records")
        order = np.lexsort([A, W, Q])
        x, index, n = np.unique(Q[order], return_inverse=True, return_counts=True)
        if len(x) < 5:
            raise ValueError("Too few distinct levels")
        control = np.log([[law.width(v), law.area(v)] for v in x])
        if (
            not np.isfinite(control).all()
            or (np.diff(control, axis=0) < -1.0e-12).any()
        ):
            raise ValueError("Non-monotone or invalid control")
        raw = []
        for values in (W, A):
            z = np.bincount(index, weights=np.log(values[order])) / n
            raw.append(isotonic_regression(z, weights=n).x)
        unbounded = np.array(raw).T
        joined = np.clip(unbounded, control[0], control[-1])
        joined[[0, -1]] = control[[0, -1]]
        assert (np.diff(joined, axis=0) >= 0.0).all()
        return cls(law, x, unbounded, joined)

    def estimate(self, q):
        if not np.isfinite(q) or q <= 0:
            raise ValueError("Positive finite discharge only")
        ref = np.array([self.law.width(q), self.law.area(q)])
        if not np.isfinite(ref).all() or (ref <= 0.0).any():
            raise ValueError("Bad reference")

        def at(curve):
            return np.exp(
                [np.interp(np.log(q), np.log(self.flow), column) for column in curve.T]
            )

        mono = at(self.direct)
        out = q < self.flow[0] or q > self.flow[-1]
        if q <= self.flow[0] or q >= self.flow[-1]:
            bounded = half = ref
        else:
            bounded = at(self.constrained)
            half = np.exp(0.5 * (np.log(bounded) + np.log(ref)))
        return dict(
            reference=ref,
            mono=mono,
            abrupt=ref if out else mono,
            joined=bounded,
            half=half,
        ), bool(out)


def checks():
    class Example:
        def __init__(self, s):
            self.s = s

        def width(self, q):
            return self.s * 2 * (q / self.s**3) ** 0.25

        def area(self, q):
            return self.s**2 * (q / self.s**3) ** 0.7

    ref = Example(1.0)
    q = np.array([1.0, 1.0, 1.5, 2.0, 3.0, 6.0, 7.0, 10.0])
    w = ref.width(q) * [0.9, 0.8, 0.9, 1.1, 1.4, 1.2, 1.0, 0.95]
    a = ref.area(q) * [1.1, 1.5, 1.1, 1.1, 0.8, 1.0, 0.95, 0.92]
    model = Profile.fit(ref, q, w, a)
    other = Profile.fit(Example(3.0), q[::-1] * 27, w[::-1] * 3, a[::-1] * 9)
    assert len(model.flow) == 7
    prev = {}
    for v in np.unique(np.r_[q, np.geomspace(0.1, 100.0, 250)]):
        states, out = model.estimate(v)
        for key in ("joined", "half"):
            values = states[key]
            assert np.allclose(values, other.estimate(v * 27)[0][key] / [3.0, 9.0])
            if v <= 1.0 or v >= 10.0:
                assert np.array_equal(values, states["reference"])
            if key in prev:
                assert (prev[key] <= values + 1e-12).all()
            prev[key] = values
    for failure in (
        lambda: model.estimate(0.0),
        lambda: model.estimate(np.inf),
        lambda: Profile.fit(ref, q, w, a * -1.0),
        lambda: Profile.fit(ref, q * 0 + 1, w, a),
    ):
        try:
            failure()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid sample accepted")
    return dict(
        monotone=True, endpoint=True, scale=True, ties=True, order=True, invalid=4
    )
