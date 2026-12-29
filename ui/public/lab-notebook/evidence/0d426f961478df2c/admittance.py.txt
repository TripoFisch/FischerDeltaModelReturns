"""Rotate tidal conductance while respecting the original historical slow component."""

import numpy as np
from port import SUP, VAL, digest
from sky import bodies, matrix

from partition import PCT, TARGET, freeze, previous, read


def astronomy(stamps):
    (m1, m2), (s1, s2), _ = bodies(stamps / 60.0)
    return np.column_stack([m1 + 0.46 * s1, m2 + 0.46 * s2])


def response(clock, y):
    basis = astronomy(clock)
    a = matrix(basis.T)
    x = np.column_stack((a, (clock - clock[-1]) / 86400.0))
    valid = np.isfinite(y)
    cf, _, rank, _ = np.linalg.lstsq(x[valid], y[valid], rcond=None)
    assert rank == 6
    b = cf[1:3] - 1j * cf[3:5]
    np.testing.assert_allclose(
        x @ cf, cf[0] + (basis @ b).real + x[:, -1] * cf[-1], atol=1.0e-8
    )
    return b


def location(c, names):
    key = "bay_hybrid_20261228/" + c + "-survey.json"
    path = VAL / key
    assert digest(path) == SUP[key]
    site = read(path)["positions"]["PCT"]
    assert site["name"] == names[5] == PCT
    x = site["nominal"] - site["cases"]["DWR 2026 PCT66"]["x"]
    assert abs(x - 2152.82) < 0.02
    return x


def run(c, t, y, names, base, eligible):
    old = previous("partition", c)
    active = [j for j, ok in enumerate(eligible) if ok]
    target = t[-1] + TARGET
    obs = np.column_stack([response(t[1:], y[1:, j]) for j in active])
    model = np.column_stack([response(target, base[:, j]) for j in active])
    shape = astronomy(target)
    shift = location(c, names)
    delta = np.angle(obs * model.conj())
    # The astronomical basis rotates clockwise. A delay d adds positive phase.
    delay = delta[1] * 12.420601 / (2 * np.pi)
    speeds = np.array([2 * np.pi / 24.841202, 2 * np.pi / 12.420601])[:, None]
    weights = {
        "phase": model * np.exp(1j * delta),
        "amplitude": abs(obs) * np.exp(1j * np.angle(model)),
        "replace": obs,
        "between": 0.5 * (model + obs),
        "clock": model * np.exp(1j * speeds * delay),
        "bounded": model * np.exp(1j * speeds * np.clip(delay, -1.0, 1.0)),
    }
    np.testing.assert_allclose(np.abs(model), np.abs(weights["phase"]), atol=1.0e-10)
    out = {}
    for label, coef in weights.items():
        a = (shape @ (coef - model)).real
        for control in ("fade", "steady"):
            field = old[control].copy()
            field[:, active] = np.maximum(0.0, field[:, active] + a)
            out[control + "_" + label] = field
    ix = active.index(5)
    meta = {
        "shift": shift,
        "observed_hrs": float(delay[ix]),
        "hours": {names[j]: float(delay[p]) for p, j in enumerate(active)},
        "counts": len(active),
    }
    for depth in (5, 10):
        for sign in (-1, 1):
            tag = ("later" if sign > 0 else "earlier") + str(depth)
            offset = shift * sign / np.sqrt(9.81 * depth)
            angle = astronomy(target - offset)
            a = ((angle - shape) @ model[:, ix]).real
            field = old["steady"].copy()
            field[:, 5] = np.maximum(0.0, field[:, 5] + a)
            out[tag] = field
            meta[tag] = {
                "seconds": float(offset),
                "rms_change": float(np.mean(a * a) ** 0.5),
            }
    return out, meta


if __name__ == "__main__":
    freeze("admittance", run)
