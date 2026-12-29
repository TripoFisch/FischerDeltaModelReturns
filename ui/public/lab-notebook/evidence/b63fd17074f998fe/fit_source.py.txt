"""Fit only the earlier water and air. Every fitted coefficient is retained."""

from itertools import combinations

import numpy as np

from forcing_source import DISCHARGE, FEATHER, NAMES, SAC, normal, prior, training

FRACTIONS = {"current": 0.0, "previous": 1.0, "split": 0.5}
POWERS = {"constant": 0.0, "root": 0.5, "inverse": 1.0}


def lag(v):
    x, y = v[:, :-1].flatten(), v[:, 1:].flatten()
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    assert len(x) >= 100
    return float(np.clip(x @ y / (x @ x), 0.0, 1.0)) if x @ x else 0.0


def curve(B, v):
    ok = np.isfinite(v)
    assert ok.sum() > 200
    return np.linalg.lstsq(B[ok], v[ok], rcond=None)[0]


def mass(output, *features):
    """Constrained least squares on the nonnegative unit simplex and faces."""
    y = output.ravel()
    X = np.stack([v.ravel() for v in features], axis=1)
    keep = np.isfinite(X).all(axis=1) & np.isfinite(y)
    X, y = X[keep], y[keep]
    assert len(y) >= 100
    d = len(features)
    points = [np.zeros(d)]
    for count in range(1, d + 1):
        for ids in combinations(range(d), count):
            z = X[:, ids]
            w = np.linalg.lstsq(z, y, rcond=None)[0]
            if w.min() >= 0 and w.sum() <= 1:
                p = np.zeros(d)
                p[list(ids)] = w
                points.append(p)
            w = np.linalg.lstsq(z[:, :-1] - z[:, [-1]], y - z[:, -1], rcond=None)[0]
            w = np.r_[w, 1 - w.sum()]
            if w.min() >= 0:
                p = np.zeros(d)
                p[list(ids)] = w
                points.append(p)
    best = min(points, key=lambda v: np.linalg.norm(X @ v - y))
    assert best.min() >= 0 and best.sum() <= 1 + 1e-9
    return best.tolist()


def contact(q, median, power):
    return np.where(q > 0, (median / np.maximum(q, 1e-9)) ** power, np.nan)


def path(vals, air, power, station, source, flow):
    q = vals[..., flow]
    inlet = vals[..., source]
    scale = float(np.nanmedian(q))
    f = contact(q, scale, power)
    # Bound the exchange fraction so the advected temperature is between
    # inlet and air during each valid calibration day.
    u = f * (air - inlet)
    v = vals[..., station] - inlet
    supported = np.isfinite(u) & np.isfinite(v)
    X, Y = u[supported], v[supported]
    assert len(X) > 200
    k = np.clip((X @ Y) / (X @ X), 0.0, 1 / np.nanmax(f))
    return [scale, k, lag(v - k * u)]


def fit(clock="main"):
    t, data, phases = training(clock)
    B = normal(t)
    weather = phases.mean(-1)
    norm = prior("air-weights.json")["air"]
    anomaly = weather - B @ norm
    C = np.stack([curve(B, v) for v in data.transpose(2, 0, 1)])
    delta = data - B @ C.T
    local = [lag(v) for v in delta.transpose(2, 0, 1)]
    changes = [lag(v) for v in np.diff(data[:, :, 8:], axis=1).transpose(2, 0, 1)]
    temperatures = {}
    for group, flow in ((SAC, 8), (FEATHER, 10)):
        for n, j in enumerate(group):
            v = delta[..., j]
            params = temperatures[NAMES[j]] = {
                "simple": mass(v[:, 1:], v[:, :-1], anomaly[:, 1:])
            }
            if not n:
                continue
            upstream = delta[..., group[n - 1]]
            for k, f in FRACTIONS.items():
                upstream_mixed = f * upstream[:, :-1] + (1 - f) * upstream[:, 1:]
                params[k] = mass(v[:, 1:], v[:, :-1], anomaly[:, 1:], upstream_mixed)
            for k, a in POWERS.items():
                params[k] = path(data, weather, a, j, group[0], flow)
    balances = {}
    for src, dst in DISCHARGE:
        x, y = data[..., src], data[..., dst]
        dx, dy = np.diff(x, axis=1), np.diff(y, axis=1)
        w = mass(dy[:, 1:] - dx[:, 1:], dx[:, :-1] - dx[:, 1:])[0]
        gap = y[:, 1:] - w * x[:, :-1] - (1 - w) * x[:, 1:]
        curve_gap = curve(B[:, 1:], gap)
        residual = gap - B[:, 1:] @ curve_gap
        balances[NAMES[dst]] = {
            "fraction": w,
            "curve": curve_gap.tolist(),
            "lag": lag(residual),
        }
    return {
        "history": list(NAMES),
        "annual": C.tolist(),
        "thermal": temperatures,
        "lag": local,
        "rise": changes,
        "routing": balances,
        "air": norm,
    }
