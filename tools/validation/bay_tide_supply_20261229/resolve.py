"""Regularize only neighboring astronomical lines. Preserve the chosen mean."""

import numpy as np
from engine import ALL, N, design, good, layers
from sky import matrix

from stage import generation, measures, predicted


def solve(x, y, penalty):
    keep = good(y)
    a = x[:N][keep]
    cols = [6, 7, 13, 14]
    pad = np.eye(a.shape[1])[cols] * np.sqrt(penalty * keep.sum())
    b = np.concatenate([y[keep], np.zeros((4, *y.shape[1:]))])
    return np.linalg.lstsq(np.vstack([a, pad]), b, rcond=None)[0]


def shape(u, penalty):
    h = design(ALL)
    b = solve(h, u, penalty)
    w = (h[:, 1:8] + 1j * h[:, 8:]) * (b[1:8] - 1j * b[8:])
    daily = w[:, [2, 3, 6]].sum(1)
    twice = w[:, [0, 1, 5]].sum(1)
    z = w.imag.sum(1)
    v = h @ b
    terms = matrix([daily * twice, twice**2])[:, 1:]
    power = abs(w[0]) ** 2
    ratio = power[5:].sum() / max(1.0e-12, power[:5].sum())
    return np.column_stack([h, terms, v * abs(v), z * abs(z)]), ratio


def run(w, k):
    base = predicted("clocks", k)
    raw, r = shape(w["flow"].mean(1), 0)
    fixed, _ = shape(w["flow"].mean(1), 0.05)
    weight = 0.5 / (1.0 + r)
    out = {}
    for f, y in measures(w).items():
        prev = base[f]
        np.testing.assert_allclose(
            raw[N:] @ solve(raw, y, 0), prev["old_local"], atol=1.0e-7, rtol=1.0e-9
        )
        a = fixed[N:] @ solve(fixed, y, 0.05)
        b = prev["local_stress"]
        out[f] = {
            "lunar": prev["lunar"],
            "damp": a,
            "pair": 0.5 * (a + b),
            "energy": weight * prev["old_local"] + (1 - weight) * b,
        }
    vx = out["velocity"]
    old = base["velocity"]
    shear = 0.5 * (old["state"][:, 0] - old["state"][:, 1])
    shift = (old["both"] - old["state"]).mean(1)
    for tag in ("clocks", "damp", "pair", "energy"):
        u = (old if tag == "clocks" else vx)[tag].mean(1)
        vx[tag + "_phase"] = layers(u, shear)
        vx[tag + "_both"] = layers(u + shift, shear)
        np.testing.assert_allclose(u, vx[tag + "_phase"].mean(1), atol=1e-12)
    return out, {"ratio": r, "weight": weight, "offset": shift.mean()}


if __name__ == "__main__":
    generation("resolve", run)
