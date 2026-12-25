"""Check flood flushing in the same full C100 network. Station values are score-only."""

import math
import sys
from unittest.mock import patch

import fdmr_py
import numpy as np
import vertical
from bay_data import DATES, control
from support import save

ORIGINAL = vertical.transfer


def inventory(v, x, area, bed, prev, now, y, tau, share, dt):
    # The capacitor exchanges equal volumes, with no net water flux.
    # A changing denominator between calls would create or destroy stored salt.
    # Use the reference volume for its inventory, and stage change for tidal exchange.
    u = area * max(-bed, 0.35)
    if min(u, v) <= 0:
        return x, y
    volume = share * (area * abs(now - prev) / 2 + u * dt / tau)
    reduced = u * v / (u + v)
    salt = (x - y) * (-math.expm1(-volume / reduced)) * reduced
    return x - salt / v, y + salt / u


def stirring(block, dt, region, incident, mode, diag):
    # Bed production and stabilising buoyancy are evaluated on the same column.
    # Move salt, with equal and opposite changes at each internal interface.
    a = np.asarray(block.areas())
    s = np.asarray(block.salinities())
    levels = np.asarray(block.levels())
    u = np.asarray(block.velocities())
    owner, faces, count = incident
    normal = (a[owner] * u[faces]).sum(1) / np.maximum(1e-12, a[owner].sum(1))
    speed = np.sqrt(np.bincount(owner, normal**2, minlength=len(a)) / count)[region]
    h = np.maximum(0.10, levels[region, :-1] - levels[region, 1:])
    a = a[region]
    s = s[region]
    before = (a * s).sum(1)
    height = h.sum(1)
    g = 0.00076 * 9.81
    work = 0.2 * 0.05**2 * speed**3 * dt
    for i, j in ((1, 2), (0, 1)):
        d = 0.5 * (h[:, i] + h[:, j])
        jump = g * np.maximum(0, s[:, j] - s[:, i])
        ri = jump * d / (speed**2 + 0.01)
        if mode == "column" and i == 0:
            ri = np.maximum(
                ri, g * np.maximum(0, s[:, 2] - s[:, 0]) * height / (speed**2 + 0.01)
            )
        kz = 0.067 * 0.05 * speed * height / (1 + 5 * ri) ** 2
        rate = dt * kz / d * (1 / h[:, i] + 1 / h[:, j])
        frac = -np.expm1(-rate)
        if mode in ("power", "surface"):
            # Work per unit horizontal area per unit mass density to homogenise a pair.
            cost = jump * h[:, i] * h[:, j] / 2
            if mode == "power" or i == 0:
                frac = np.minimum(frac, work / np.maximum(cost, 1.0e-15))
            work = np.maximum(0, work - frac * cost)
        dm = (s[:, j] - s[:, i]) * frac / np.maximum(a[:, i] + a[:, j], 1e-12)
        s[:, i] += dm * a[:, j]
        s[:, j] -= dm * a[:, i]
    after = (a * s).sum(1)
    diag["mixing_error"] = max(
        diag["mixing_error"],
        float(np.max(np.abs(after - before) / np.maximum(before, 1))),
    )
    assert diag["mixing_error"] < 1.0e-10
    for k in range(len(a)):
        block.set_cell(region.start + k, a[k].tolist(), s[k].tolist())
    ORIGINAL(block, None, dt, convect=True, region=region)


def trial(p, mode):
    if mode == "base":
        return control(p)
    assert mode in ("inventory", "power", "surface", "column", "bed")
    diag = {"mixing_error": 0.0, "exchanges": 0, "max_salt_error": 0.0}

    def exchange(v, x, area, bed, prev, now, y, tau, share, dt):
        a, b = inventory(v, x, area, bed, prev, now, y, tau, share, dt)
        m = area * max(-bed, 0.35)
        err = abs(v * (a - x) + m * (b - y)) / max(1.0, v * x + m * y)
        diag["exchanges"] += 1
        diag["max_salt_error"] = max(diag["max_salt_error"], err)
        return a, b

    def mixing(block, target, dt, **kw):
        if target is not None or mode in ("inventory", "bed"):
            return ORIGINAL(block, target, dt, **kw)
        stirring(block, dt, kw["region"], kw["incident"], mode, diag)

    with (
        patch.object(vertical, "transfer", mixing),
        patch.object(fdmr_py, "step_shoal_capacitor", exchange),
    ):
        out = control(p, "bed" if mode == "bed" else "consistent")
    assert diag["exchanges"] == 5 * 18 * 96
    assert (
        diag["max_salt_error"] < 1.0e-10
        and max(out["max_remap_relative_error"]) < 1.0e-10
    )
    return dict(out, diagnostics=diag)


if __name__ == "__main__":
    mode = sys.argv[1]
    for p in sys.argv[2:] or DATES:
        r = trial(p, mode)
        print(
            mode,
            p,
            [[round(x["rmse"]) for x in r[w].values()] for w in ("all", "last5")],
            flush=True,
        )
        save("bay_" + mode + "_" + p, r)
