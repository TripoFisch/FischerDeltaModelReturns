"""Use only current or older concentration changes to test advective sharpening."""

import json
from math import exp, isfinite, sqrt
from pathlib import Path

import numpy as np

from column_run import (
    DRAG,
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


def estimate(tide, c, base, width):
    # Fractional intervals are excluded. RMS displacement has a slack floor.
    du = 450 * (tide[1:] + tide[:-1])
    dc = np.diff(c)
    mask = np.isfinite(dc + du)

    def rolling(v):
        return np.r_[
            0, np.convolve(np.where(mask, v, 0.0), np.ones(width), "full")[: len(v)]
        ]

    n = rolling(np.ones(len(du)))
    xx = rolling(du**2)
    xy = rolling(du * dc)
    use = (n >= width * 0.5) & (xx >= n * (0.05 * 900) ** 2)
    out = np.divide(xy, xx, out=base.copy(), where=use)
    return out, use


def advance(u, g, h, c, q):
    vel = np.full(len(u), np.nan)
    trace = vel.copy()
    j = d = w = 0.0
    counts = {"starts": 0, "overturns": 0, "limited": 0}
    for i, (v, s, z, m) in enumerate(zip(u, g, h, c)):
        if not isfinite(v + s + z + m):
            continue
        if not i or not isfinite(vel[i - 1]):
            j = d = 0.0
            w = sqrt(DRAG) * abs(v)
            counts["starts"] += 1
        else:
            w = energy(w, v, z, 900.0)
            r = mix(w, z, j, d, s)
            d = bottom(d, v, z, s, r, 900.0)
            advected = j + 1800.0 * d * q[i]
            raw = advected * exp(-900.0 * r)
            counts["overturns"] += int(raw < 0)
            counts["limited"] += int(raw > 2 * m)
            j = project(raw, m)
        vel[i] = d
        trace[i] = j
    return vel, trace, counts


def translated():
    u = 0.7 * np.sin(np.arange(672) * np.pi / 24.84)
    c = 8000.0 + np.r_[0, np.cumsum(450 * (u[1:] + u[:-1]))] * 0.6
    for n in [4, 12]:
        p, active = estimate(u, c, u * 0, n)
        q, _ = estimate(-u, c, u * 0, n)
        assert active.sum() > 620
        np.testing.assert_allclose(p[active], 0.6, rtol=0, atol=1e-12)
        np.testing.assert_allclose(p, -q, atol=1e-12)
        assert not estimate(u, c * 0, u * 0, n)[0].any()
    return True


def evaluate(w):
    u, g, h, c = conditions(w)
    out = {"coupled": local(u, g, h, c, "coupled")}
    keep = w["keep"]
    diagnostics = {}
    for name, n in [("hour", 4), ("quarter", 12)]:
        q, used = estimate(u, w["low"], g, n)
        # Use measured interval information for scalar only, both or guarded.
        p = np.where((q * g < 0) & (abs(g) < abs(q)), g, q)
        for arm, x, y in [("scalar", g, q), ("both", q, q), ("guard", p, p)]:
            f = name + "_" + arm
            out[f] = advance(u, x, h, c, y)
            rev = advance(-u, -x, h, c, -y)
            np.testing.assert_allclose(out[f][0], -rev[0], atol=1e-10)
            np.testing.assert_allclose(out[f][1], rev[1], atol=1e-8)
        diagnostics[name] = {
            "active": int(sum(keep & used)),
            "disagree": int(sum(keep & (q * g < 0))),
            "estimated_abs": np.quantile(abs(q[keep]), [0.5, 0.95, 1]).tolist(),
            "base_abs": np.quantile(abs(g[keep]), [0.5, 0.95, 1]).tolist(),
        }
    result = score(w, out)
    result["diagnostics"] = diagnostics
    return result


if __name__ == "__main__":
    sections = json.loads(Path("section.json").read_text())
    data = {"translation": translated(), "cases": {}}
    for k, r in sections["profiles"].items():
        if not r.get("missing"):
            data["cases"][k] = evaluate(load(k))
    save("front", data)
