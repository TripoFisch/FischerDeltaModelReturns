"""Translate the same forecast rain into fast tributary runoff.

Depths in mm/day, dry-weather outflow separate. Each additional mm entering a
reservoir can contribute at most one extra mm of integrated discharge.
"""

import numpy as np
from scipy.optimize import nnls

from gauges_rain import CRE, read
from training import NATURAL


def depth_scale():
    return np.array([86.4 / read("basins")["gauges"][k]["km2"] for k in NATURAL])


def recession(q, e, base):
    """One- and two-day release split. Limit the steady gain after fitting."""
    x = np.stack((np.maximum(q[:-1] - base, 0), e[1:], e[:-1]), 1)
    y = np.maximum(q[1:] - base, 0)
    mask = np.isfinite(x).all(1) & np.isfinite(y)
    a, b, c = nnls(x[mask], y[mask])[0]
    a = min(a, 0.995)
    factor = min(1, (1 - a) / max(1e-12, b + c))
    b, c = b * factor, c * factor
    err = np.mean((y[mask] - x[mask] @ np.array([a, b, c])) ** 2)
    return float(err), np.array([a, b, c])


def saturation(p, qold, median, capacity):
    """A higher antecedent flow allows faster production of excess water."""
    deficit = capacity / (1 + np.maximum(qold, 0) / median)
    return p * p / (p + deficit)


def bucket(p, cap, tau, level):
    """A distributed soil store. Infiltration + excess exactly equals input."""
    level = level * cap
    out = []
    for rain in p:
        if not np.isfinite(rain):
            out.append(np.nan)
            level = 0.5 * cap
            continue
        retained = (cap - level) * (-np.expm1(-rain / cap))
        level = (level + retained) * np.exp(-1 / tau)
        excess = rain - retained
        assert -1e-9 <= excess <= rain and 0 <= level <= cap
        out.append(max(0, excess))
    return np.array(out)


def curve(p, cn):
    remaining = 25400 / cn - 254
    total = 0
    runoff = 0
    out = []
    for rain in p:
        if rain < 0.01:
            total = runoff = 0
            out.append(0)
            continue
        total += rain
        d = max(total - 0.2 * remaining, 0)
        now = d * d / (d + remaining)
        out.append(now - runoff)
        runoff = now
    return np.array(out)


def fit(grid, p):
    q = grid[:, CRE] * depth_scale()
    allparams = []
    for column in range(3):
        river = q[:, column]
        rain = p[:, column]
        base, median = np.quantile(river, [0.10, 0.5])
        _, linear = recession(river, rain, base)
        trials = {}
        for cap in (20, 50, 100, 200):
            wet = saturation(rain, np.r_[median, river[:-1]], median, cap)
            trials[cap] = recession(river, wet, base)
        threshold = min(trials, key=lambda x: trials[x][0])
        stores = {}
        for cap in (40, 100, 180):
            for tau in (3, 10, 30):
                excess = bucket(rain, cap, tau, 0.5)
                stores[cap, tau] = recession(river, excess, base)
        winner = min(stores, key=lambda x: stores[x][0])
        allparams.append(
            {
                "base": base,
                "median": median,
                "linear": linear.tolist(),
                "dynamic": trials[threshold][1].tolist(),
                "threshold": threshold,
                "tank": stores[winner][1].tolist(),
                "cap": winner[0],
                "tau": winner[1],
            }
        )
    return allparams


def river(p, q0, history, historical, params, model):
    method = "linear" if model.startswith("curve") else model
    a, b, c = params[method]
    if method == "tank":
        rank = np.mean(historical <= np.mean(history[-14:]))
        excess = bucket(p, params["cap"], params["tau"], rank)
    elif model.startswith("curve"):
        excess = curve(p, float(model[5:]))
        # Curve-number storm excess is already runoff. Route its entire volume.
        factor = (1 - a) / (b + c)
        b *= factor
        c *= factor
    else:
        excess = p
    assert a >= 0 and b >= 0 and c >= 0 and a + b + c <= 1 + 1e-9
    base = params["base"]
    pred = []
    prior = 0
    q = q0
    for i, h in enumerate(excess):
        if method == "dynamic":
            h = saturation(h, q, params["median"], params["threshold"])
        # The first state update covers the partial issue day (+0 to +20 h).
        q = base + (q - base) * (a ** (20 / 24) if i == 0 else a) + b * h + c * prior
        pred.append(q)
        prior = h
    return np.array(pred[1:])


def physics(forecast, grid, history, last, params):
    k = depth_scale()
    trials = {}
    for name in [
        "linear",
        "dynamic",
        "tank",
        "curve59.2",
        "curve77",
        "curve89.3",
        "centroid",
    ]:
        forcing = forecast[:, int(name == "centroid")]
        model = "linear" if name == "centroid" else name
        pred = np.array(
            [
                river(
                    forcing[:, j],
                    last[i] * k[j],
                    history[:, i] * k[j],
                    grid[:, i] * k[j],
                    params[j],
                    model,
                )
                for j, i in enumerate(CRE)
            ]
        )
        trials[name] = pred.T / k
    return trials
