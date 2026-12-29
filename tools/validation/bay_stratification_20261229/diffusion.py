"""Prognostic scalar diffusivities with the same momentum and forcing."""

import json
from math import expm1, isfinite
from pathlib import Path

import numpy as np

from column_run import (
    BETA,
    GRAV,
    bottom,
    conditions,
    energy,
    load,
    local,
    mix,
    project,
    score,
)
from section import save


def decay(law, w, h, j, d, r):
    # The 1981 viscosity amplitude is oceanic. The local arm exchanges
    # only the neutral amplitude for a friction-velocity estimate.
    if law == "neutral":
        return r
    n2 = 2 * GRAV * BETA * j / h
    ri = n2 / max((4 * d / h) ** 2, 1e-14)
    phi = 1.0 / (1.0 + 5.0 * ri)
    if law in ("pp", "local"):
        nu0 = 0.01 if law == "pp" else h * w / 15
        diffusivity = (nu0 * phi**2 + 0.0001) * phi + 0.00001
    elif law == "floor":
        diffusivity = 0.00001
    elif law == "work":
        diffusivity = min(r * h * h / 8, 0.2 * w**3 / h / max(n2, 1.0e-14))
    else:
        raise ValueError(law)
    return 8.0 * diffusivity / h**2


def exact(initial, flux, loss, dt):
    if loss == 0:
        return initial + dt * flux
    return initial + (flux - loss * initial) * (-expm1(-loss * dt)) / loss


def simulate(u, g, h, c, law, dt=900, sign=1):
    assert 900 % dt == 0
    y = np.full_like(u, np.nan)
    salt = y.copy()
    stats = {"steps": 0, "overturns": 0, "capped": 0, "moving": 0, "median_rate": 0}
    rates = []
    d = j = w = 0.0
    for i, (v, s, z, mean) in enumerate(zip(u, g, h, c)):
        if not isfinite(v + s + z + mean):
            continue
        if not i or not isfinite(y[i - 1]):
            w = GRAV**0.5 / 50 * abs(v)
            d = j = 0.0
        else:
            for _ in range(900 // dt):
                w = energy(w, v, z, dt)
                r = mix(w, z, j, d, s, sign)
                d = bottom(d, v, z, s, r, dt)
                k = decay(law, w, z, j, d, r)
                rates.append(k)
                raw = exact(j, 2 * d * s, k, dt)
                stats["overturns"] += int(raw < 0)
                stats["capped"] += int(raw > 2.0 * mean)
                stats["moving"] += int(r < 8 * w / (15 * z))
                stats["steps"] += 1
                j = project(raw, mean)
        y[i] = d
        salt[i] = j
    stats["median_rate"] = float(np.median(rates))
    return y, salt, stats


def controls():
    u = np.sin(np.arange(250) * 2 * np.pi / 49.68)
    g = 0.7 + 0.2 * u
    h = 8.0 + u
    c = u * 0 + 6000
    for law in ("neutral", "pp", "local", "work", "floor"):
        a, b, _ = simulate(u, g, h, c, law, 60)
        x, y, _ = simulate(-u, -g, h, c, law, 60)
        np.testing.assert_allclose(a, -x, atol=1.0e-11)
        np.testing.assert_allclose(b, y, atol=1.0e-10)
        _, zero, _ = simulate(u, 0 * g, h, c, law)
        assert not zero.any()
    x = 350.0
    for _ in range(15):
        x = exact(x, 0.08, 0.0007, 60)
    assert abs(x - exact(350.0, 0.08, 0.0007, 900)) < 1e-10
    return {"uniform": True, "axis": True, "exact_constant": True}


def run(k):
    w = load(k)
    args = conditions(w)
    sols = {"split": local(*args, "coupled")}
    for name in ("neutral", "pp", "local", "work", "floor"):
        for dt in [900, 300, 60]:
            sols[name + str(dt)] = simulate(*args, name, dt)
    sols["opposite"] = simulate(*args, "pp", 300, -1)
    if k.endswith("CM24"):
        u, g, _, c = args
        h = w["depth"]
        for name in ["pp", "neutral", "work"]:
            v, s, count = simulate(u, g, h, c, name, 300)
            sols[name + "_pressure"] = (v, s * 26 * 0.3048 / (0.5 * h), count)
    return score(w, sols)


if __name__ == "__main__":
    sections = json.loads(Path("section.json").read_text())
    result = {"controls": controls(), "cases": {}}
    for k, r in sections["profiles"].items():
        if not r.get("missing"):
            result["cases"][k] = run(k)
    save("diffusion", result)
