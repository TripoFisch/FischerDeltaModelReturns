"""Forecast the vertical moment locally, conditional on instantaneous observed mean and EC gradient."""

import json
from math import exp, expm1, isfinite, sqrt
from pathlib import Path

import numpy as np

from section import ST, read, save

BETA = 0.00075 / 1500.0
GRAV = 9.81
DRAG = GRAV / 50**2


def load(k):
    with np.load(ST / (k + ".npz")) as z:
        return {name: z[name].copy() for name in z.files}


def energy(w, u, h, dt):
    eq = sqrt(DRAG) * abs(u)
    return w + (eq - w) * (-expm1(-dt * max(w, eq) / h))


def mix(w, h, j, d, g, sign=1):
    n = sqrt(GRAV * BETA * max(0.0, j) / (0.5 * h))
    factor = min(1.0, w / (n * 0.1 * h)) if n > 0 and sign * d * g > 0 else 1.0
    return 8 * w / (15 * h) * factor


def bottom(old, mean, h, g, r, dt):
    a = 1.0 / dt + r
    b = DRAG / h
    d = 0.25 * GRAV * h * BETA * g + old / dt + a * mean
    return 2 * d / max(1e-12, a + sqrt(a * a + 4 * b * abs(d))) - mean


def project(j, mean):
    # Static overturn and well-mixed limit. The available midpoint salt
    # serves as a nonnegativity bound, never as a vertical target.
    out = min(max(0.0, j), 2.0 * mean)
    x = mean + 0.5 * out
    y = mean - 0.5 * out
    assert min(x, y) >= 0
    assert abs(0.5 * (x + y) - mean) <= 1e-12 * max(mean, 1.0)
    return out


def local(u, g, h, c, method, observed=None):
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
            if method == "measured":
                j = observed[i]
            r = mix(w, z, j, d, s)
            d = bottom(d, v, z, s, r, 900.0)
            if method not in ("measured", "neutral"):
                advected = j + 1800.0 * d * s
                rate = {
                    "ordinary": 8 * sqrt(DRAG) * abs(v) / (15 * z),
                    "coupled": r,
                    "persistent": 0.0,
                }[method]
                raw = advected * exp(-900.0 * rate)
                counts["overturns"] += int(raw < 0)
                counts["limited"] += int(raw > 2 * m)
                j = project(raw, m)
        vel[i] = d
        trace[i] = j
    return vel, trace, counts


def conditions(w, flip=1):
    mask = w["keep"]
    u = np.where(mask, w["pair"].mean(1) * flip, np.nan)
    g = w["inst"] * flip
    h = np.full_like(u, float(w["h"]))
    c = 0.5 * (w["west"] + w["east"])
    return u, g, h, c


def score(w, solutions):
    from alternatives import assess

    vel = {k: o[0] for k, o in solutions.items()}
    data = assess(w["clock"], w["pair"], vel)
    data["stats"] = {k: v[2] for k, v in solutions.items()}
    actual = w["pair"]
    u = actual.mean(1)
    half = 0.5 * (actual[:, 0] - actual[:, 1])
    for i, r in enumerate(data["halves"]):
        if not r["n"]:
            continue
        ok = np.isfinite(next(iter(vel.values()))) & (np.arange(len(u)) // 1344 == i)
        target = ok & (abs(half) >= abs(u) + 0.02)
        assert int(target.sum()) == r["opposite"]["observed"]
        r["correct"] = {
            k: int(sum(target & (abs(v) >= abs(u) + 0.02) & (v * half > 0)))
            for k, v in vel.items()
        }
        q = ok & (abs(u) < 0.05)
        r["slack"] = {
            k: float(v[q].mean()) if q.any() else None
            for k, v in dict(vel, observed=half).items()
        }
        profiles = {k: v[1][ok] for k, v in solutions.items() if k != "measured"}
        r["means"] = {k: x.mean() for k, x in profiles.items()}
        obs = w["jump"][ok]
        if not np.isfinite(obs).any():
            continue
        assert np.isfinite(obs).all()
        r["means"]["observed"] = obs.mean()
        r["salt_rms"] = {k: sqrt(np.mean((x - obs) ** 2)) for k, x in profiles.items()}
        r["salt_std"] = {k: x.std() for k, x in dict(profiles, observed=obs).items()}
    return data


def synthetic():
    t = np.arange(360)
    u = 0.75 * np.cos(2 * np.pi * t / 49.68)
    g = 0.8 + 0.4 * np.sin(2 * np.pi * t / 49.68)
    h = 8 + 0.6 * np.sin(t / 50)
    for name in ["neutral", "ordinary", "coupled", "persistent"]:
        x, a, _ = local(u, g, h, t * 0.0 + 5e3, name)
        y, b, _ = local(-u, -g, h, t * 0.0 + 5e3, name)
        np.testing.assert_allclose(x, -y, atol=1e-12)
        np.testing.assert_allclose(a, b, atol=1e-10)
        _, uniform, _ = local(u, g * 0, h, t * 0.0 + 5e3, name)
        assert np.array_equal(uniform, t * 0.0)
        still, z, _ = local(u * 0.0, g * 0, h, t * 0.0, name)
        assert not still.any() and not z.any()
    assert (
        bottom(0.0, 0.0, 5.0, 0.5, 0.0001, 900.0) > 0
        and bottom(0.0, 0.0, 5.0, -0.5, 0.0001, 900.0) < 0
    )
    return {
        "samples": len(t),
        "axis_reversal": True,
        "zero_current": True,
        "homogeneous": True,
        "signed_drive": True,
    }


def main():
    ref = read("overturn")
    sections = json.loads(Path("section.json").read_text())
    report = {"controls": synthetic(), "cases": {}}
    for k, info in sections["profiles"].items():
        if info.get("missing"):
            continue
        w = load(k)
        sol = {
            name: local(*conditions(w), name)
            for name in ["neutral", "ordinary", "coupled", "persistent"]
        }
        if k in ref:
            sol["measured"] = local(*conditions(w), "measured", w["jump"])
        case = score(w, sol)
        if k in ref:
            for b, r in zip(case["halves"], ref[k]["halves"]):
                assert b["n"] == r["n"]
                for name, old in [("neutral", "neutral"), ("measured", "stable")]:
                    assert abs(b["rms"][name] - r["rms"][old]) < 1e-10
        report["cases"][k] = case
    save("column-run", report)


if __name__ == "__main__":
    main()
