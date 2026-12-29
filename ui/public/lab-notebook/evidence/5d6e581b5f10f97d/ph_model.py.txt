"""Isolate the travel law from a shared winter flow-balance relationship.

Each rate occupies one hour. Internal storage units are m³/s times hours.
No parameter is estimated from the target flow or downstream discharge.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from fdmr_plugins.river_routing import channel, model

from ph_sources import FIELD, GEOM, SITES, pars

BASE = "registered/lag"
N = 12
VARIANTS = (
    "lag",
    "clock",
    "manning",
    "tangent",
    "cascade",
    "wide",
    "front",
    "front24",
    "parallel",
    "bank",
)


@lru_cache
def formulas(j, key):
    p = pars()
    pos = p["chainage"][key]
    length = pos[j + 1] - pos[j]
    hist = p["historical"]["routes"][SITES[j + 1]]
    lag = 24 * hist["days"] * length / hist["length_m"]
    q = hist["ordinary"]
    shape = [channel.ChannelShape(**p["surveys"][v]["shape"]) for v in FIELD[j : j + 2]]
    points = [model.GaugeRecord(i * length, s, [q]) for i, s in enumerate(shape)]
    clock = model.travel_times(length, points)[1] / 3600
    # Integrate the same interpolated shape by 64 midpoint slices.
    grid = np.arange(5001, dtype=float)
    area = np.zeros(len(grid))
    for u in (np.arange(64) + 0.5) / 64:
        section = channel.between(*shape, u)
        area[1:] += section.area(grid[1:]) / 64
    area *= length / 3600
    slope = (np.interp(q + 1, grid, area) - np.interp(q - 1, grid, area)) / 2
    wide = (grid / q) ** 0.6 * q * lag / 0.6
    # Derivative at ordinary flow matches the historical pulse velocity.
    front = area * lag / slope
    assert np.all(np.diff(area) > 0) and np.all(np.diff(front) > 0)
    return {
        "lag": lag,
        "clock": clock,
        "manning": clock * model.WAVE_TO_WATER / (5 / 3),
        "tangent": slope,
        "area": area,
        "wide": wide,
        "front": front,
        "cascade": grid * lag,
        "length_m": length,
    }


def fixed(x, tau):
    n = int(tau)
    f = tau - n
    assert x.shape[1] > n >= 1
    extended = np.pad(x, ((0, 0), (n + 1, 0)), mode="edge")
    y = (1 - f) * extended[:, 1:-n] + f * extended[:, : -n - 1]
    start = x[:, 0] * tau
    end = x[:, -n:].sum(axis=1) + f * x[:, -n - 1]
    return y, start, end


def cells(x, mass, n):
    # Uniform stored-volume cells, one-way Riemann flux. Enforce a
    # Courant limit on every interval of this monotone piecewise curve.
    grid = np.arange(len(mass), dtype=float)
    assert np.isfinite(x).all() and 0 <= x.min() and x.max() < grid[-1]
    m = mass / n
    sub = int(np.ceil(1.25 / np.min(np.diff(m))))
    assert 0 < sub <= 128
    a = np.repeat(np.interp(x[:, 0], grid, m)[:, None], n, axis=1)
    start = a.sum(axis=1)
    out = np.zeros_like(x)
    for t, z in enumerate(x.T):
        for _ in range(sub):
            q = np.interp(a, m, grid)
            out[:, t] += q[:, -1] / sub
            a[:, 1:] += (q[:, :-1] - q[:, 1:]) / sub
            a[:, 0] += (z - q[:, 0]) / sub
    assert a.min() >= -1.0e-6 and a.max() < m[-1]
    return out, start, a.sum(axis=1)


def split(x, law, limit, mode):
    over = np.maximum(0.0, x - limit)
    core, a, b = cells(x - over, law["cascade"], N)
    if mode == "parallel":
        low, u, v = cells(over, 2 * law["cascade"], N)
        return core + low, a + u, b + v
    # The high path reaches a bank store after the same channel delay.
    # It drains into spare downstream capacity on a 24-hour timescale.
    high, u, v = cells(over, law["cascade"], N)
    stored = np.zeros(len(x))
    release = np.zeros_like(x)
    for t, q in enumerate(high.T):
        stored += q
        released = np.minimum(
            stored * (-np.expm1(-1 / 24)), np.maximum(0.0, limit - core[:, t])
        )
        release[:, t] = released
        stored -= released
    return core + release, a + u, b + v + stored


def translate(x, j, spec):
    key, mode = spec.split("/")
    c = formulas(j, key)
    lateral = pars()["winter"][SITES[j + 1]]
    if mode in ("lag", "clock", "manning", "tangent"):
        y, a, b = fixed(x, c[mode])
    elif mode in ("parallel", "bank"):
        y, a, b = split(x, c, lateral["knot"], mode)
    elif mode == "weights":
        weights = pars()["historical"]["routes"][SITES[j + 1]]["fitted_weights"]
        assert abs(sum(weights) - 1) < 1e-9 and key == "registered"
        y = weights[0] * x
        a = np.zeros(len(x))
        b = a.copy()
        for k, w in enumerate(weights[1:], 1):
            t, u, v = fixed(x, k * 24)
            y += w * t
            a += w * u
            b += w * v
    else:
        y, a, b = cells(
            x,
            c["front" if mode == "front24" else mode],
            2 * N if mode == "front24" else N,
        )
    residual = a + x.sum(axis=1) - b - y.sum(axis=1)
    assert np.max(abs(residual)) < 1e-5
    base = np.maximum(0.0, lateral["gain"] * y + lateral["start"])
    export = lateral["slope"] * np.maximum(y - lateral["knot"], 0)
    out = base - export
    assert out.min() >= 0 and np.isfinite(out).all()
    gained = (base - y).sum(axis=1)
    check = a + x.sum(axis=1) + gained - out.sum(axis=1) - export.sum(axis=1) - b
    assert np.max(abs(check)) < 1e-5
    q = {
        "volume_in": x.sum(axis=1),
        "initial": a,
        "final": b,
        "signed_side": gained,
        "export": export.sum(axis=1),
        "delivered": out.sum(axis=1),
        "residual": check,
    }
    return out, {k: (3600 * r).tolist() for k, r in q.items()}


def options():
    for key in GEOM:
        for variant in VARIANTS:
            yield key + "/" + variant
    yield "registered/weights"


def paths(x, spec, start=None):
    # Forecast cascade uses observed Colusa only through startup, then
    # the routed Bend curve from the first nominal forecast hour.
    z, az = translate(x[:, :, 0], 0, spec)
    w, aw = translate(x[:, :, 1], 1, spec)
    local = np.stack([z, w], axis=2)
    meta = {"Colusa": az, "Wilkins": aw}
    if start is None:
        return local, meta
    u = x[:, :, 1].copy()
    u[:, start:] = z[:, start:]
    k, ak = translate(u, 1, spec)
    meta["cascade"] = ak
    return (local, np.stack([z, k], axis=2), meta)
