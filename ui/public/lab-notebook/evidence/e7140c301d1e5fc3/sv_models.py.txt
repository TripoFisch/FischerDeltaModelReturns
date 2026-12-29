"""Station-specific hydraulic geometry candidates. Predictors receive only time and flow."""

import itertools
import math
from dataclasses import asdict, dataclass

import fdmr_py
import numpy as np
from fdmr_plugins.river_routing import channel
from scipy.optimize import minimize

from sv_measure import STARTS


@dataclass(frozen=True)
class Targets:
    t: np.ndarray
    q: np.ndarray


@dataclass(frozen=True)
class Training:
    t: np.ndarray
    q: np.ndarray
    area: np.ndarray
    width: np.ndarray
    cutoff: int

    @property
    def x(self):
        return np.log(self.q)

    @property
    def y(self):
        return np.stack([np.log(self.area), np.log(self.width)], axis=1)


def inputs(rows, cut):
    use = [v.m for v in rows if v.valid]
    assert all(v.t < STARTS[cut] for v in use)
    return Training(
        *[
            np.array([getattr(v, k) for v in use])
            for k in ("t", "flow", "area", "width")
        ],
        STARTS[cut],
    )


def year_clock(t):
    phase = t * (2.0 * np.pi / (365.2425 * 86400.0))
    return np.stack((np.sin(phase), np.cos(phase)), axis=1)


def design(x, knots=()):
    return np.column_stack([np.ones(len(x)), x] + [np.maximum(x - k, 0) for k in knots])


def irls(x, y, weights=None, loops=1):
    if weights is None:
        weights = np.ones(len(x))
    w = weights.copy()
    for _ in range(loops):
        scale = np.sqrt(w[:, None])
        beta = np.linalg.lstsq(x * scale, y * scale, rcond=None)[0]
        r = y - x @ beta
        sigma = np.maximum(
            0.05, 1.4826 * np.median(abs(r - np.median(r, axis=0)), axis=0)
        )
        radius = np.sqrt(np.sum((r / sigma) ** 2, axis=1))
        w = weights * np.minimum(1.0, 1.5 / np.maximum(radius, 1.0e-12))
    return beta, w


def native(t):
    fits = [
        fdmr_py.fit_power_law(t.q.tolist(), col.tolist()) for col in (t.area, t.width)
    ]
    assert all(f is not None for f in fits)
    return np.array([[math.log(a), b] for a, b, *_ in fits]).T


def monotone(x, y, knots, cost):
    # Log area slope a and log width slope w imply log-depth slope
    # a-w and log-speed slope 1-a at exactly continuous discharge.
    # Build integrated segment lengths so the fit is continuous at a knot.
    def matrix(z):
        knots_all = np.array([z.min(), *knots, z.max()])
        return np.column_stack(
            [
                np.clip(z - left, 0.0, right - left)
                for left, right in itertools.pairwise(knots_all)
            ]
        )

    h = matrix(x)
    Z = h - h.mean(axis=0)
    response = y - y.mean(0)
    penalty = np.diff(np.eye(h.shape[1]), axis=0)
    H = Z.T @ Z + cost * penalty.T @ penalty
    linear = Z.T @ response

    def loss(p):
        v = p.reshape(-1, 2)
        return ((H @ v - 2 * linear) * v).sum(), (2 * (H @ v - linear)).ravel()

    m = h.shape[1]
    gap = np.kron(np.eye(m), np.array([1.0, -1.0]))

    def fun(p):
        return gap @ p

    result = minimize(
        loss,
        np.tile([0.6, 0.15], m),
        jac=True,
        method="SLSQP",
        bounds=[(1.0e-5, 1.0), (0.0, 1.0)] * m,
        constraints={"type": "ineq", "fun": fun, "jac": lambda p: gap},
        options={"ftol": 1.0e-10, "maxiter": 500},
    )
    if not result.success:
        raise ValueError("No constrained solution")
    slopes = result.x.reshape(-1, 2)
    assert np.all(slopes[:, 0] - slopes[:, 1] >= -1.0e-7)
    beta = np.vstack([np.zeros(2), slopes[:1], np.diff(slopes, axis=0)])
    beta[0] = np.mean(y - design(x, knots) @ beta, axis=0)
    return beta


def depth_exponents(t):
    z = np.log(t.q / t.width)
    y = np.log(t.area / t.width)

    def local(x, d):
        scale = np.sum((x - x.mean()) ** 2)
        beta = (
            np.sum((x - x.mean()) * (d - d.mean())) / scale if scale > 1.0e-12 else 0.5
        )
        error = d - d.mean() - beta * (x - x.mean())
        noise2 = max(0.05**2, np.sum(error**2) / max(1, len(x) - 2))
        a = 0.15**2 * scale
        weight = a / (a + noise2)
        shrunk = 0.5 + (beta - 0.5) * weight
        return np.clip(beta, 0.2, 0.8), np.clip(shrunk, 0.2, 0.8), weight

    raw, pool, w = local(z, y)
    ii = [np.argmin(abs(z - cut)) for cut in np.quantile(z, [0.25, 0.75])]
    _, anchors, w2 = local(z[ii], y[ii])
    robust, _ = irls(design(z), y[:, None], loops=20)
    methods = {
        k: np.array([np.mean(y - b * z), b])
        for k, b in (
            ("shallow", 0.4),
            ("manning", 0.6),
            ("neutral", 0.5),
            ("bounded", raw),
            ("weighted", pool),
        )
    }
    methods["quartile"] = np.array([np.mean(y[ii] - anchors * z[ii]), anchors])
    methods["unit_robust"] = robust[:, 0]
    return methods, {"full_weight": w, "anchor_weight": w2}


def capped(beta):
    a, w = beta
    return np.array([np.clip(a, 0.05, 1.0), np.clip(w, 0.0, np.clip(a, 0.05, 1.0))])


class Geometry:
    def __init__(self, measurements, cut):
        t = inputs(measurements, cut)
        self.training = t
        shape = channel.fit([v.m for v in measurements])
        if shape is None:
            raise LookupError("No production shape")
        self.shape = shape
        self.details = {"production": asdict(shape)}
        x, y = t.x, t.y
        self.fits = {}
        knots = (np.log(shape.q_break),) if shape.q_break > 0 else ()
        single = native(t)
        self.fits["single"] = ((), single)
        for key, breaks in (("robust", ()), ("robust_break", knots)):
            beta, _w = irls(design(x, breaks), y, loops=20)
            self.fits[key] = (breaks, beta)
        self.details["effective_n"] = {}
        for age in (365, 730):
            weights = 2.0 ** (-(t.cutoff - t.t) / 86400.0 / age)
            beta, _ = irls(design(x), y, weights=weights)
            key = "days_" + str(age)
            self.fits[key] = ((), beta)
            self.details["effective_n"][key] = weights.sum() ** 2 / (weights @ weights)
        phase = year_clock(t.t)
        self.season = np.linalg.solve(
            phase.T @ phase + 10 * np.eye(2), phase.T @ (y - design(x) @ single)
        )
        self.depth, local = depth_exponents(t)
        self.details.update(local)
        levels = np.unique(np.quantile(x, [1.0 / 3.0, 2.0 / 3.0]))
        internal = tuple(v for v in levels if x.min() < v < x.max())
        for key, breaks, cost in (
            ("physical", (), 0.0),
            ("curve", internal, 1.0),
            ("smooth_curve", internal, 10.0),
        ):
            self.fits[key] = (breaks, monotone(x, y, breaks, cost))
        self.details["unit_slopes"] = {k: v[1] for k, v in self.depth.items()}
        self.details["slopes"] = {
            k: np.cumsum(c[1:], 0).tolist() for k, (_, c) in self.fits.items()
        }

    def baseline(self, q):
        return np.stack(
            [np.log(self.shape.area(q)), np.log(self.shape.width(q))], axis=1
        )

    def slope(self, high):
        s = self.shape
        if high and s.q_break > 0:
            return np.array([s.area_b2, s.width_b2])
        return np.array([s.area_b, s.width_b])

    def shoulders(self, x, orig):
        s = self.shape
        if s.q_break <= 0:
            return orig.copy()
        excess = x - np.log(s.q_break)
        diff = 0.15 * np.logaddexp(0.0, excess / 0.15) - np.maximum(excess, 0.0)
        return orig + diff[:, None] * (self.slope(True) - self.slope(False))

    def outside(self, x, orig):
        methods = {
            "capped": None,
            "outside_single": capped(self.fits["single"][1][1]),
            "outside_manning": np.array([0.6, 0.0]),
            "outside_shallow": np.array([0.4, 0.0]),
        }
        out = {k: orig.copy() for k in methods}
        for high, anchor in [
            (False, min(self.training.q)),
            (True, max(self.training.q)),
        ]:
            xx = x - np.log(anchor)
            use = xx > 0 if high else xx < 0
            if not np.any(use):
                continue
            endpoint = self.baseline(np.array([anchor]))[0]
            for key, b in methods.items():
                tail = b if b is not None else capped(self.slope(high))
                out[key][use] = endpoint + xx[use, None] * tail
        return out

    def predict(self, targets):
        t, q = targets.t, targets.q
        assert np.all(q > 0) and len(t) == len(q)
        x = np.log(q)
        current = self.baseline(q)
        estimates = {"production": current, "shoulder": self.shoulders(x, current)}
        estimates.update(self.outside(x, current))
        for key, (knots, b) in self.fits.items():
            estimates[key] = design(x, knots) @ b
        estimates["seasonal"] = estimates["single"] + year_clock(t) @ self.season
        for key, (a, b) in self.depth.items():
            width = estimates["robust"][:, 1] if key == "unit_robust" else current[:, 1]
            height = a + b * (x - width)
            estimates[key] = np.stack([height + width, width], axis=1)
        for k, v in estimates.items():
            assert np.isfinite(v).all() and v.shape == current.shape, k
        return estimates

    def with_known_width(self, q, measured_width):
        # An unavailable oracle. Never passed to either selection or forecasts.
        width = np.log(measured_width)
        return {
            k: np.stack([width + a + b * (np.log(q) - width), width], axis=1)
            for k, (a, b) in self.depth.items()
        }
