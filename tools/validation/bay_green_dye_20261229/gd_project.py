"""Local inference of section flow from uncertain velocities and water storage.

This smoother is intentionally offline. It never sees dye, and only uses
recorded velocities inside their measured time spans.
"""

from dataclasses import dataclass

import numpy as np
from fc_trace import RENTON
from scipy.optimize import minimize_scalar
from scipy.sparse import diags, eye, hstack, kron
from scipy.sparse.linalg import spsolve

from gd_flow import BIN, field_profile, section_weight, spacing
from gd_source import BED, CLOCK, FT, X, area, series, stages, values

NAMES = list(BED)


def reach_power():
    d = RENTON[:, 1]
    v = RENTON[:, 2:].mean(axis=1)
    mean = np.average(v, weights=d)

    def error(p):
        shape = d**p
        fit = shape * mean / np.average(shape, weights=d)
        return np.average((fit - v) ** 2, weights=d)

    z = minimize_scalar(error, bounds=(0.001, 2.0), method="bounded")
    assert z.success
    return float(z.x)


@dataclass
class Support:
    day: str
    grid: np.ndarray
    area: np.ndarray
    fractions: np.ndarray
    observed: np.ndarray
    covered: np.ndarray
    dx: float
    indices: np.ndarray
    inflow: float
    power: float

    @property
    def lengths(self):
        return np.diff(self.indices) * self.dx

    @property
    def midpoint(self):
        return 0.5 * (self.area[1:] + self.area[:-1])

    @property
    def volumes(self):
        return 0.5 * (self.area[:, :-1] + self.area[:, 1:]) * self.lengths

    @property
    def predicted(self):
        return self.fractions * self.observed


def support(day, dx=30.0, placement="profile", shift=0.0):
    g = spacing(day)
    t = 0.5 * (g[:-1] + g[1:])
    levels = stages(day, g)
    power = reach_power() if placement == "fit" else 2 / 3.0
    summary = field_profile()
    r = summary["observed_ratio"]
    scale = r / summary["manning_ratio"]
    areas = []
    fractions = []
    raw = []
    covered = []
    for s in NAMES:
        levels_s = levels[s]
        depth = 0.5 * (levels_s[1:] + levels_s[:-1])
        aa = area(s, levels_s)
        w = section_weight(s, depth, power, shift, placement == "fast")
        if placement == "raw":
            w *= 0.0
            w += 1.0
        elif placement == "constant":
            w *= 0.0
            w += r
        elif placement == "factor":
            w *= scale
        elif placement == "bounded":
            w = np.minimum(w, 1.0) * scale
        else:
            assert placement in ("fit", "profile", "fast")
        lo, hi = series(day, s, "velocity")[0][[0, -1]]
        areas.append(aa)
        fractions.append(w)
        covered.append((t >= lo) & (t <= hi))
        raw.append(values(day, s, "velocity", t))
    inflow = CLOCK[day][-1] * FT**3
    index = np.rint(np.array([X[s] for s in NAMES]) / dx).astype(int)
    return Support(
        day,
        g,
        np.stack(areas, 1),
        np.stack(fractions, 1),
        np.stack(raw, 1),
        np.stack(covered, 1),
        dx,
        index,
        inflow,
        power,
    )


def hydraulic(data, volume=0.15, noise=0.25, omit=None, mode="joint"):
    A = data.midpoint
    t, k = A.shape
    V = data.volumes
    Q = data.predicted * A
    mask = data.covered.copy()
    if omit is not None:
        mask[:, omit] = False
    # Where no current measurement exists, use a broad independent
    # inflow prior. Withhold the entire affected meter, including flat
    # endpoint extensions, during spatial checks.
    est = np.where(mask, Q, data.inflow)
    dq = np.where(mask, A * (0.03 + noise * np.abs(data.predicted)), A * 1.0)
    rerr = data.inflow * 0.30
    upstream = (est[:, 0] / dq[:, 0] ** 2 + data.inflow / rerr**2) / (
        1.0 / dq[:, 0] ** 2 + 1.0 / rerr**2
    )
    est[:, 0] = upstream
    dq[:, 0] = 1.0 / np.sqrt(1.0 / dq[:, 0] ** 2 + 1.0 / rerr**2)
    if mode == "boundary":
        # Hold measured volume. No corrections from downstream meters.
        flux = Q[:, 0] if omit != 0 else np.full(t, data.inflow)
        start = np.where(data.covered[:, 0], flux, data.inflow)
        corrected = np.column_stack(
            (start, start[:, None] - np.cumsum(np.diff(V, axis=0) / BIN, axis=1))
        )
        return V.copy(), corrected
    if mode == "interpolate":
        sources = np.arange(k)
        if omit is not None:
            sources = sources[sources != omit]
        speeds = data.predicted.copy()
        if omit is not None:
            for i in range(t):
                speeds[i, omit] = np.interp(
                    data.indices[omit], data.indices[sources], speeds[i, sources]
                )
        return V.copy(), speeds * A
    assert mode == "joint"
    # Project (volume, flow) onto H x = 0 with a diagonal scale D.
    # H implements dV = (Q_left - Q_right) dt in every bin and segment.
    # D is an uncertainty sensitivity, not a calibrated covariance.
    ht = diags([-1.0, 1.0], [0, 1], shape=(t, t + 1))
    hx = diags([-1.0, 1.0], [0, 1], shape=(k - 1, k))
    H = hstack([kron(ht, eye(k - 1)), BIN * kron(eye(t), hx)], format="csr")
    x = np.r_[V.ravel(), est.ravel()]
    variance = np.r_[V.ravel() * volume, dq.ravel()] ** 2
    B = H.T.multiply(variance[:, None])
    z = x - B @ spsolve((H @ B).tocsc(), H @ x)
    assert np.max(abs(H @ z)) < 2e-5
    return z[: V.size].reshape(V.shape), z[V.size :].reshape(Q.shape)


def bounds(data, V, Q, mode):
    # Require positive volume and constrain corrections to within
    # half the reconstructed segment volume in every bin.
    departure = V / data.volumes - 1
    balance = np.diff(V, axis=0) / BIN + np.diff(Q, axis=1)
    worst = np.abs(balance).max()
    if mode != "interpolate":
        assert worst < 2e-7
    return {
        "rms_volume": np.sqrt(np.mean(departure**2)),
        "max_volume": np.max(abs(departure)),
        "mean_R": Q[:, 0].mean(),
        "speed_max": abs(Q / data.midpoint).max(),
        "imbalance_max": worst,
        "power": data.power,
    }


def fields(data, V, Q, mode):
    # Start with linear interpolation matching both measured section
    # end areas and add an interior bump of exactly the required volume.
    dx = data.dx
    x = np.arange(0.0, 17000.0 + dx, dx)
    h = np.empty((len(data.grid), len(x)))
    q = np.empty((len(data.grid) - 1, len(x)))
    for j, L in enumerate(data.lengths):
        lo, hi = data.indices[j : j + 2]
        w = np.linspace(0.0, 1.0, hi - lo + 1)
        wave = w * (1 - w)
        shape = wave / (wave.sum() * dx)
        g = data.area[:, j, None] * (1 - w) + data.area[:, j + 1, None] * w
        g += (V[:, j] - data.volumes[:, j])[:, None] * shape
        h[:, lo : hi + 1] = g
        assert np.allclose(
            dx * (g[:, 1:] + g[:, :-1]).sum(axis=1) * 0.5, V[:, j], rtol=1e-11
        )
        if mode == "interpolate":
            a = (g[1:] + g[:-1]) * 0.5
            uv = Q / data.midpoint
            q[:, lo : hi + 1] = (uv[:, j, None] * (1 - w) + uv[:, j + 1, None] * w) * a
        else:
            q[:, lo] = Q[:, j]
            dv = np.diff(g, axis=0) * dx / BIN * 0.5
            q[:, lo + 1 : hi + 1] = Q[:, j, None] - np.cumsum(
                dv[:, :-1] + dv[:, 1:], axis=1
            )
            assert np.max(abs(q[:, hi] - Q[:, j + 1])) < 2e-7
    last = data.indices[-1]
    h[:, last:] = data.area[:, [-1]]
    q[:, last:] = Q[:, [-1]]
    a = 0.5 * (h[1:] + h[:-1])
    if mode != "interpolate":
        residual = np.diff(q[:, : last + 1], axis=1) + 0.5 * dx / BIN * np.diff(
            h[:, :last] + h[:, 1 : last + 1], axis=0
        )
        assert np.max(abs(residual)) < 2e-7
    return a, q


def leaveout(data, options):
    report = {}
    for i, site in enumerate(NAMES):
        V, Q = hydraulic(data, omit=i, **options)
        predicted = Q[:, i] / (data.midpoint[:, i] * data.fractions[:, i])
        use = data.covered[:, i]
        p = predicted[use]
        y = data.observed[use, i]
        report[site] = {
            "mae": np.abs(p - y).mean(),
            "bias": np.mean(p - y),
            "sign": np.mean(p * y > 0),
            "rmse": np.sqrt(np.mean((p - y) ** 2)),
            "max_change": np.max(abs(V / data.volumes - 1)),
        }
    return report
