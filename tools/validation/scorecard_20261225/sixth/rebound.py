"""Surveyed contact widths and shear-aware mixing in the full coupled Bay benchmark."""

import sys
from unittest.mock import patch

import bay_data
import flushing
import numpy as np
from external import inputs
from strait import profiles
from support import save, stats


def closure(block, dt, region, incident, method, diag, sections):
    a = np.array(block.areas())
    s = np.array(block.salinities())[region]
    z = np.array(block.levels())[region]
    owner, faces, count = incident
    u = np.array(block.velocities())[faces]
    weights = a[owner] / np.maximum(a[owner].sum(1, keepdims=True), 1e-12)
    mean = (weights * u).sum(1)
    energy = (weights * u**2).sum(1)

    def rms(square):
        return np.sqrt(np.bincount(owner, square, minlength=len(count)) / count)[region]

    bulk = rms(mean**2)
    kinetic = rms(energy)
    bed = rms(u[:, 2] ** 2)
    a = a[region]
    h = np.maximum(0.1, z[:, :-1] - z[:, 1:])
    total = (a * s).sum(1)
    g = 0.00076 * 9.81
    height = h.sum(1)
    diag["max_hidden_speed"] = max(
        diag.get("max_hidden_speed", 0), float(np.max(kinetic - bulk))
    )
    for i, j in ((1, 2), (0, 1)):
        speed = bulk
        if method == "energy":
            speed = kinetic
        if method == "bed" and i == 1:
            speed = bed
        jump = g * np.maximum(0, s[:, j] - s[:, i])
        d = 0.5 * (h[:, i] + h[:, j])
        ri = jump * d / (speed**2 + 0.01)
        if i == 0:
            ri = np.maximum(
                ri, g * np.maximum(0, s[:, 2] - s[:, 0]) * height / (speed**2 + 0.01)
            )
        kz = 0.067 * 0.05 * speed * height / (1 + 5 * ri) ** 2
        factor = 1 / h[:, i] + 1 / h[:, j]
        if method == "width":
            contact = np.array(
                [np.interp(z[k, j], sec[0], sec[1]) for k, sec in enumerate(sections)]
            )
            factor = contact * (
                1 / np.maximum(a[:, i], 1e-9) + 1 / np.maximum(a[:, j], 1e-9)
            )
        rate = dt * kz / d * factor
        frac = -np.expm1(-rate)
        dm = (s[:, j] - s[:, i]) * frac / np.maximum(a[:, i] + a[:, j], 1e-12)
        s[:, i] += dm * a[:, j]
        s[:, j] -= dm * a[:, i]
    err = np.abs((a * s).sum(1) - total) / np.maximum(total, 1.0)
    diag["mixing_error"] = max(diag["mixing_error"], float(err.max()))
    assert diag["mixing_error"] < 1.0e-10
    for k in range(len(a)):
        block.set_cell(region.start + k, a[k].tolist(), s[k].tolist())
    flushing.ORIGINAL(block, None, dt, convect=True, region=region)


def run(period, method):
    assert method in ("width", "energy", "bed", "column", "base")
    sections = profiles()
    details = {}
    old = bay_data.score

    def measure(p, data):
        score = old(p, data)
        if p == "flood":
            obs = bay_data.observations(p)
            details["last_day"] = {
                name: stats(obs[-96:, i], data[-96:, i])
                for i, name in enumerate(("upper", "lower"))
            }
        return score

    def stir(block, dt, region, incident, mode, diag):
        assert region == slice(18, 29)
        closure(
            block,
            dt,
            region,
            incident,
            method,
            diag,
            [sections[i]["section"] for i in range(18, 29)],
        )

    with inputs(), patch.object(bay_data, "score", measure):
        if method in ("column", "base"):
            r = flushing.trial(period, method)
        else:
            with patch.object(flushing, "stirring", stir):
                r = flushing.trial(period, "column")
    return {**r, **details}


if __name__ == "__main__":
    for p in sys.argv[2:]:
        r = run(p, sys.argv[1])
        print(
            p,
            [[round(x["rmse"]) for x in r[k].values()] for k in ("all", "last5")],
            round(r.get("last_day", {}).get("lower", {}).get("modeled", 0)),
            flush=True,
        )
        save(f"bay_{sys.argv[1]}_{p}", r)
