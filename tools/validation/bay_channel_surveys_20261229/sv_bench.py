"""An explicit trapezoid and optional separately conveying or inactive floodplain.

Use dimensionless depth H/H0, width W/W0, area A/A0 and discharge Q/Q0.
H0=A0/W0. Both h and the shelf activation level move when fitting
geometry. The analytic Jacobian follows by implicit differentiation at
fixed flow. The shelf is selected at a fixed training discharge.
"""

from dataclasses import dataclass
from functools import cached_property

import numpy as np
from scipy.optimize import least_squares

OPTIONS = ("full", "half", "storage", "shallow", "limited")
PLAIN = ("rectangle", "strip", "radius")
EXP = 5.0 / 3.0


@dataclass(frozen=True)
class Rating:
    method: str
    width: float
    area: float
    flow: float
    threshold: float | None
    theta: np.ndarray

    @cached_property
    def parameters(self):
        return tuple(np.exp(self.theta))

    @property
    def aspect(self):
        return self.area / self.width**2

    @property
    def bench(self):
        return self.threshold is not None

    def base(self, h):
        b, z, c, _ = self.parameters
        a = h * (b + 0.5 * z * h)
        w = b + z * h
        if self.method == "radius":
            edge = np.hypot(z, 2 * self.aspect)
            per = b + edge * h
            q = c * a * (a / per) ** (2.0 / 3.0)
            dq = q * (EXP * w / a - 2.0 / 3.0 * edge / per)
        else:
            term = c * h**EXP
            q = term * (b + z * h / (1 + EXP))
            dq = term * (EXP * b / h + z)
        return q, dq

    def base_jac(self, h):
        b, z, c, _ = self.parameters
        q, _d = self.base(h)
        if self.method == "radius":
            edge = np.hypot(z, 2 * self.aspect)
            per = b + edge * h
            a = h * (b + 0.5 * z * h)
            db = q * (EXP * b * h / a - 2.0 / 3.0 * b / per)
            dz = q * (EXP * 0.5 * z * h * h / a - 2.0 / 3.0 * h * z * z / (edge * per))
        else:
            db = c * b * h**EXP
            dz = q - db
        return np.stack([db, dz, q, np.zeros_like(q)], axis=1)

    def extra(self, y):
        # Exact horizontal-strip integration. In the shallow case extra
        # resistance replaces h^(5/3) by h^(5/2) below one reference depth.
        ratio = {
            "full": 1.0,
            "half": 0.5,
            "storage": 0.0,
            "shallow": 0.5,
            "limited": 0.5,
        }[self.method]
        _b, _z, c, f = self.parameters
        exponent = EXP
        if self.method == "shallow":
            exponent = 2.5
        if self.method == "limited":
            exponent = np.where(y < 1.0, 2.5, EXP)
        q = ratio * c * f * y**exponent
        slope = ratio * c * f * exponent * y ** (exponent - 1.0)
        return q, slope

    @cached_property
    def crest(self):
        if not self.bench:
            return None
        q = np.array([self.threshold / self.flow])
        return self.solve(q, False)[0]

    @cached_property
    def edge_motion(self):
        h = np.array([self.crest])
        return -self.base_jac(h)[0] / self.base(h)[1][0]

    def rating(self, h, over):
        q, d = self.base(h)
        if over:
            inc, slope = self.extra(np.maximum(h - self.crest, 0.0))
            q += inc
            d += slope
        return q, d

    def solve(self, q, over):
        b, _, c, _ = self.parameters
        # The planar bed provides a safe upper bound for all strip
        # variants. Narrow-channel hydraulic radius may need more.
        upper = (q / (b * c)) ** 0.6
        if self.method == "radius":
            for _ in range(128):
                short = self.base(upper)[0] < q
                if not short.any():
                    break
                upper[short] *= 2.0
        lo = np.zeros_like(q)
        hi = upper * 1.00001
        h = hi.copy()
        if over:
            branch = q > self.threshold / self.flow
            lo[branch] = self.crest
            hi[~branch] = np.minimum(hi[~branch], self.crest)
            h = np.minimum(h, hi)
        # Monotone bracket with Newton steps. Failure is explicit.
        for _ in range(65):
            est, slope = self.rating(h, over)
            if np.max(abs(est / q - 1.0)) < 1.0e-11:
                return h
            below = est < q
            lo = np.where(below, h, lo)
            hi = np.where(below, hi, h)
            trial = h - (est - q) / slope
            h = np.where((trial >= lo) & (trial <= hi), trial, 0.5 * (lo + hi))
        raise ArithmeticError("Rating inversion failed")

    def section(self, h, tied=None):
        b, z, _c, f = self.parameters
        w = b + z * h
        a = (b + 0.5 * z * h) * h
        if self.bench:
            wet = h > self.crest if tied is None else tied
            w += wet * f
            a += np.maximum(h - self.crest, 0.0) * f
        return a, w

    def geometry(self, flow, jac=False):
        q = flow / self.flow
        h = self.solve(q, self.bench)
        wet = q > self.threshold / self.flow if self.bench else None
        a, w = self.section(h, wet)
        y = np.log(np.stack([a * self.area, w * self.width], axis=1))
        if not jac:
            return y
        b, z, _c, f = self.parameters
        zero = np.zeros_like(h)
        motion = self.base_jac(h)
        area = np.stack([b * h, 0.5 * z * h * h, zero, zero], axis=1)
        width = np.stack([np.full_like(h, b), z * h, zero, zero], axis=1)
        if self.bench:
            yb = np.maximum(h - self.crest, 0.0)
            addition, grad = self.extra(yb)
            motion[:, 2] += addition
            motion[:, 3] += addition
            motion -= grad[:, None] * self.edge_motion
            area[:, 3] += f * yb
            area -= f * wet[:, None] * self.edge_motion
            width[:, 3] += f * wet
        dh = -motion / self.rating(h, self.bench)[1][:, None]
        dlna = (area + w[:, None] * dh) / a[:, None]
        dlnw = (width + z * dh) / w[:, None]
        return y, np.stack([dlna, dlnw], axis=1)


def fit(t, kind, threshold=None):
    q0 = np.median(t.q)
    a0 = np.median(t.area)
    w0 = np.median(t.width)
    active = [0, 2] if kind == "rectangle" else [0, 1, 2]
    start = np.array([0.85, 0.25, 1.0, 0.4])
    if threshold is not None:
        active.append(3)
    low = np.log(np.array([0.005, 1.0e-7, 0.00001, 1.0e-6])[active])
    high = np.log(np.array([5.0, 4.0, 1.0e4, 15.0])[active])

    def state(x):
        theta = np.full(4, -np.inf)
        theta[active] = x
        return Rating(kind, w0, a0, q0, threshold, theta)

    previous = {}

    def at(x):
        if "x" not in previous or not np.array_equal(x, previous["x"]):
            val, jac = state(x).geometry(t.q, True)
            previous.update(
                x=x.copy(), res=(val - t.y).ravel(), jac=jac.reshape(-1, 4)[:, active]
            )
        return previous

    sol = least_squares(
        lambda x: at(x)["res"],
        np.log(start[active]),
        jac=lambda x: at(x)["jac"],
        bounds=(low, high),
        ftol=1.0e-9,
        xtol=1.0e-9,
        gtol=1.0e-9,
        max_nfev=80,
    )
    return state(sol.x), 2.0 * sol.cost, sol.success


def breakpoints(q):
    unique = np.sort(np.unique(q))
    cuts = []
    for fraction in (0.5, 0.65, 0.8):
        if len(unique) < 2:
            break
        k = int(
            np.clip(
                np.searchsorted(unique, np.quantile(q, fraction)), 1, len(unique) - 1
            )
        )
        split = np.sqrt(unique[k - 1] * unique[k])
        if not (np.quantile(q, 0.35) <= split <= np.quantile(q, 0.85)):
            continue
        if min(np.sum(q < split), np.sum(q > split)) >= 5 and split not in cuts:
            cuts.append(split)
    return cuts


def bench_models(t):
    models = {}
    notes = {}
    for kind in PLAIN:
        rating, score, ok = fit(t, kind)
        if not ok:
            raise ArithmeticError("Main fit failed")
        models[kind] = rating
        notes[kind] = {"sse": score, "state": rating.parameters}
    splits = breakpoints(t.q)
    for kind in OPTIONS:
        trials = []
        best = None
        n = 2 * len(t.q)
        for split in splits:
            candidate, sse, ok = fit(t, kind, split)
            gain = n * np.log(
                max(notes["strip"]["sse"], 1.0e-12) / max(sse, 1.0e-12)
            ) - 3.0 * np.log(n)
            trials.append(
                {"flow": split, "sse": sse, "gain": gain, "converged": bool(ok)}
            )
            if ok and gain > 10.0 and (best is None or sse < best[0]):
                best = (sse, candidate)
        models[kind] = best[1] if best is not None else models["strip"]
        model = models[kind]
        notes[kind] = {
            "trials": trials,
            "threshold": model.threshold,
            "state": model.parameters,
            "level_m": model.crest * model.area / model.width if model.bench else None,
        }
    return models, notes
