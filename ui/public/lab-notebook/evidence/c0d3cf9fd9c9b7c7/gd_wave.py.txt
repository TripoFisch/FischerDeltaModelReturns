"""Ideal waves as a spatial prior for missing current observations."""

import numpy as np

from gd_flow import closures
from gd_project import NAMES, support
from gd_source import BED, FT, X, stages

G = 9.80665
PERIOD = 12 * 3600.0
WAVE = ["simultaneous", "speed", "gravity", "weak", "linear", "strong", "drag"]


def depth(data):
    # Hydraulic depth from the top width of the piecewise linear section.
    levels = stages(data.day, data.grid)
    width = []
    for site in NAMES:
        _, _, lo, poly = BED[site]
        x, y = np.array(poly).T
        z = (y - lo) * 8.0 / 113 + levels[site][:, None]
        a, b = z[:, :-1], z[:, 1:]
        w = np.where(
            np.minimum(a, b) >= 0,
            1,
            np.maximum(0, np.maximum(a, b) / np.maximum(abs(a - b), 1e-14)),
        )
        width.append(np.sum(w * np.diff(x), axis=1) * (40 / 109) * FT)
    w = np.stack(width, axis=1)
    return 2 * data.midpoint / (w[:-1] + w[1:])


def coordinates(data, wave):
    # The coordinate increases downstream. Incoming tidal phase travels
    # upstream. Integrate local phase slowness by the trapezoid rule.
    assert wave in WAVE
    h = depth(data)
    assert h.min() > 0.0
    c = np.sqrt(G * h)
    z = closures()
    omega = 2 * np.pi / PERIOD
    drag = (z["star"] / z["u"]) ** 2
    u = data.inflow / data.midpoint
    friction = 2.0 * drag * u / h
    factor = {"weak": 0.5, "strong": 2.0, "gravity": 0.0}.get(wave, 1.0)
    ratio = np.hypot(1.0, factor * friction / omega)
    phase = np.sqrt((1 + ratio) / 2.0) / c
    decay = np.sqrt((ratio - 1) / 2.0) / c * omega
    if wave == "simultaneous":
        phase[:] = 0.0
    if wave == "speed":
        phase[:] = 1.0
    if wave != "drag":
        decay[:] = 0.0

    def integrated(x):
        w = 0.5 * (x[:, :-1] + x[:, 1:]) * data.lengths
        return np.column_stack((np.zeros(len(w)), np.cumsum(w, axis=1)))

    return integrated(phase), integrated(decay)


def missing(data, wave, omit=None):
    phase, decay = coordinates(data, wave)
    t = 0.5 * (data.grid[1:] + data.grid[:-1])
    # For each target, exclude its observation as well as any global
    # held-out meter. Direct measurements remain inputs only in their
    # own observed window. If none are available, report extrapolation.
    x = np.array([X[s] for s in NAMES])
    background = data.inflow / data.midpoint
    inferred = np.zeros_like(phase)
    count = np.zeros_like(phase, dtype=int)
    pair = np.zeros_like(phase, dtype=bool)
    for target in range(len(x)):
        others = [j for j in range(len(x)) if j != target and j != omit]
        samples = []
        active = []
        for j in others:
            query = t + (phase[:, target] - phase[:, j]) / 3600
            span = t[data.covered[:, j]]
            active.append((query >= span[0]) & (query <= span[-1]))
            value = data.predicted[:, j]
            if wave == "drag":
                residual = np.interp(query, t, value - background[:, j])
                factor = np.exp(
                    np.clip(decay[:, target] - decay[:, j], -np.log(2), np.log(2))
                )
                signal = background[:, target] + residual * factor
            else:
                signal = np.interp(query, t, value)
            samples.append(signal)
        use = np.stack(active, 1)
        obs = np.stack(samples, 1)
        count[:, target] = use.sum(axis=1)
        positions = x[others]
        pair[:, target] = np.any(use & (positions < x[target]), axis=1) & np.any(
            use & (positions > x[target]), axis=1
        )
        # At the ends or outside a bracket, use the nearest in range.
        # If none are in range use endpoint extension only as a broad prior.
        choose = use | (count[:, [target]] == 0)
        left = np.where(choose & (positions < x[target]), positions, -1.0e8)
        right = np.where(choose & (positions > x[target]), positions, 1.0e8)
        i = left.argmax(axis=1)
        j = right.argmin(axis=1)
        i = np.where(left.max(axis=1) < 0, j, i)
        j = np.where(right.min(axis=1) > 1.0e7, i, j)
        weights = (x[target] - positions[i]) / np.where(
            i == j, 1.0, positions[j] - positions[i]
        )
        rows = np.arange(len(i))
        inferred[:, target] = obs[rows, i] + weights * (obs[rows, j] - obs[rows, i])
    return inferred, count, pair


def assess(obs, calc, mask):
    if not mask.any():
        return None
    y = obs[mask]
    x = calc[mask]
    return {
        "n": len(y),
        "bias": (x - y).mean(),
        "mae": abs(x - y).mean(),
        "sign": np.mean(y * x > 0),
        "rmse": np.sqrt(np.mean((x - y) ** 2)),
    }


def meter_tests(day, placement):
    d = support(day, placement=placement)
    # For individual spatial predictions the local meter is always absent
    # from its own interpolation. No projection is used in this diagnostic.
    trials = {k: missing(d, k) for k in WAVE}
    any_common = np.logical_and.reduce([n > 0 for _, n, _ in trials.values()])
    bracket = np.logical_and.reduce([pair for _, _, pair in trials.values()])
    data = {}
    for k, (pred, count, pair) in trials.items():
        by_station = {}
        phase, _ = coordinates(d, k)
        for i, name in enumerate(NAMES):
            row = {}
            for support_key, m in (
                ("all", d.covered),
                ("near", d.covered & any_common),
                ("both", d.covered & bracket),
            ):
                row[support_key] = assess(
                    d.observed[:, i], pred[:, i] / d.fractions[:, i], m[:, i]
                )
            by_station[name] = row
        summary = {}
        for scope in ("all", "near", "both"):
            matches = [s[scope] for s in by_station.values() if s[scope]]
            summary[scope] = {
                m: np.mean([r[m] for r in matches]) for m in ("mae", "sign")
            }
            summary[scope].update(
                stations=len(matches), samples=sum(r["n"] for r in matches)
            )
        data[k] = {
            "summary": summary,
            "by_meter": by_station,
            "lag_min_from_East_Marginal": np.median(
                (phase[:, [-1]] - phase) / 60.0, axis=0
            ).tolist(),
        }
    return data
