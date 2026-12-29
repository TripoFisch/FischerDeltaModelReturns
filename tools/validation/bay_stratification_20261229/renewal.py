"""Test how quickly the moving current replaces a density difference."""

import json
from math import expm1, isfinite, sqrt
from pathlib import Path

import numpy as np

from column_run import (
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
from diffusion import decay, exact
from section import save


def replace(j, v, d, l, r, dx, dt):
    cm = 0.5 * (l + r)
    b, t = cm + 0.5 * j, cm - 0.5 * j
    q1 = -expm1(-dt * abs(v + d) / dx)
    q2 = -expm1(-dt * abs(v - d) / dx)
    fb = q1 * ((l if v + d > 0 else r) - b)
    ft = q2 * ((l if v - d > 0 else r) - t)
    b += fb
    t += ft
    residual = abs(0.5 * (b + t) - cm - 0.5 * (fb + ft)) / max(1.0, cm)
    assert residual < 1e-12 and min(b, t) >= -1.0e-10
    return b - t, abs(0.5 * (fb + ft)), residual


def renew(w, h, kind, dt=300, flip=1):
    u, g, _, c = conditions(w, flip)
    west, east = (w["west"], w["east"]) if flip == 1 else (w["east"], w["west"])
    length = float(w["length"])
    vel = np.full_like(u, np.nan)
    salt = vel.copy()
    d = j = fr = 0.0
    info = {
        "limited": 0,
        "bound": 0,
        "turnover": 0,
        "abs_mean_exchange": 0.0,
        "residual": 0.0,
    }
    for i, (v, s, z, m, l, r) in enumerate(zip(u, g, h, c, west, east)):
        if not isfinite(v + s + z + m + l + r):
            continue
        if not i or not isfinite(vel[i - 1]):
            d = j = 0.0
            fr = sqrt(GRAV) / 50 * abs(v)
        else:
            for _ in range(900 // dt):
                fr = energy(fr, v, z, dt)
                rate = mix(fr, z, j, d, s)
                d = bottom(d, v, z, s, rate, dt)
                k = decay("pp", fr, z, j, d, rate)
                if kind == "replace":
                    j = project(j, m)
                    x, delta, resid = replace(j, v, d, l, r, 0.5 * length, dt)
                    info["abs_mean_exchange"] += delta
                    info["residual"] = max(info["residual"], resid)
                    raw = exact(x, 0.0, k, dt)
                else:
                    sweep = (abs(v + d) + abs(v - d)) / length
                    if kind == "mean":
                        sweep = 2.0 * abs(v) / length
                    elif kind == "full":
                        sweep *= 0.5
                    elif kind in ("open", "bound"):
                        sweep = 0.0
                    elif kind != "half":
                        raise ValueError(kind)
                    raw = exact(j, 2 * d * s, k + sweep, dt)
                    if kind == "bound":
                        info["bound"] += int(raw > abs(l - r))
                        raw = min(abs(l - r), raw)
                info["limited"] += int(raw > 2.0 * m)
                info["turnover"] += int(raw < 0)
                j = project(raw, m)
        vel[i] = d
        salt[i] = j
    return vel, salt, info


def controls():
    for d in [-0.1, 0.0, 0.15]:
        for v in [-0.7, 0.4]:
            x, _, _ = replace(120.0, v, d, 500.0, 500.0, 2500.0, 300)
            assert 0 <= x <= 120.0
            x, _, _ = replace(0.0, v, d, 500.0, 500.0, 2500.0, 300)
            assert x == 0.0
    return True


def run(k):
    w = load(k)
    u, g, h, c = conditions(w)
    variants = {"split": local(u, g, h, c, "coupled")}
    for name in ["open", "bound", "full", "half", "mean", "replace"]:
        for tag, z, dt in [
            ("", h, 300),
            ("_pressure", w["depth"], 300),
            ("_fine", h, 60),
        ]:
            a, b, count = renew(w, z, name, dt)
            if not tag:
                x, y, _ = renew(w, z, name, dt, -1)
                np.testing.assert_allclose(a, -x, atol=1.0e-10)
                np.testing.assert_allclose(b, y, atol=1.0e-7)
            if tag == "_pressure" and k.endswith("CM24"):
                b = b * 26 * 0.3048 / (0.5 * z)
            variants[name + tag] = (a, b, count)
    return score(w, variants)


if __name__ == "__main__":
    sections = json.loads(Path("section.json").read_text())
    report = {"uniform": controls(), "cases": {}}
    for k, r in sections["profiles"].items():
        if not r.get("missing"):
            report["cases"][k] = run(k)
    save("renewal", report)
