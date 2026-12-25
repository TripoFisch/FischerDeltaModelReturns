"""Compare ebb mixing on the surveyed Benicia sill and bridge cross sections."""

import sys
from unittest.mock import patch

import bay_data
import benicia
import flush
import flushing
import numpy as np
import rebound
import strait
from support import save, utc
from traces import pack

from periods import NEW, OLD, source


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

    variance = (weights * (u - mean[:, None]) ** 2).sum(1)
    ebb = (np.bincount(owner, mean, minlength=len(count)) / count)[region] < 0
    bulk = rms(mean**2)
    kinetic = rms(energy)
    shear = rms(energy + variance)
    flags = method.split("-")
    a = a[region]
    h = np.maximum(0.1, z[:, :-1] - z[:, 1:])
    total = (a * s).sum(1)
    g = 0.00076 * 9.81
    height = h.sum(1)
    diag["max_hidden_speed"] = max(
        diag.get("max_hidden_speed", 0), float(np.max(kinetic - bulk))
    )
    for i, j in ((1, 2), (0, 1)):
        # Use only contemporaneous velocities. Strong ebb can carry a
        # fresher top layer out over a still landward bottom current.
        speed = shear
        if i == 0:
            if "counterflow" in flags or "straining" in flags:

                def signed(layer):
                    return (
                        np.bincount(owner, u[:, layer], minlength=len(count)) / count
                    )[region]

                if "counterflow" in flags:
                    permit = (signed(0) < 0) & (signed(2) > 0)
                else:
                    permit = ebb & (signed(0) < signed(1))
                speed = np.where(permit, 0.0, shear)
            if "reduced" in flags:
                speed = np.where(ebb, shear / np.sqrt(2), shear)
            if "strain" in flags:
                speed = np.where(ebb, bulk, shear)
            if "surface" in flags:
                speed = np.where(ebb, 0.0, shear)
            if "tidal" in flags:
                outward = np.bincount(
                    owner, np.minimum(mean, 0.0) ** 2, minlength=len(count)
                )
                denom = np.maximum(
                    1e-9, np.bincount(owner, mean**2, minlength=len(count))
                )
                speed = shear * np.sqrt(np.maximum(0.0, 1 - outward / denom)[region])
            if "shield" in flags:
                speed = bulk
            if "column" in flags:
                speed = kinetic
        if i == 1 and "bed" in flags:
            speed = rms(u[:, 2] ** 2 + variance)
        if "interface" in flags:
            speed = rms(energy + (u[:, i] - u[:, j]) ** 2 / 4)
        if "work" in flags:
            speed = (
                np.bincount(
                    owner, (weights * np.abs(u) ** 3).sum(1), minlength=len(count)
                )
                / count
            )[region] ** (1 / 3)
        jump = g * np.maximum(0, s[:, j] - s[:, i])
        d = 0.5 * (h[:, i] + h[:, j])
        ri = jump * d / (speed**2 + 0.01)
        if i == 0:
            ri = np.maximum(
                ri, g * np.maximum(0, s[:, 2] - s[:, 0]) * height / (speed**2 + 0.01)
            )
        kz = 0.067 * 0.05 * speed * height / (1 + 5 * ri) ** 2
        factor = 1 / h[:, i] + 1 / h[:, j]
        if "width" in flags:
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


def spaced(line):
    # Survey stations are irregular, 1.45 to 2.24 km apart. Align the new
    # normals with the 2 km control volumes. Keep the pier fixed at cell 23.
    lengths = np.linalg.norm(np.diff(line, axis=0) * strait.SCALE, axis=1)
    at = np.r_[0.0, np.cumsum(lengths)]
    at -= at[6]
    x = np.arange(-6, 7) * 2000.0
    assert at[0] < x[1] and at[-1] > x[-2]
    result = np.column_stack([np.interp(x, at, v) for v in line.T])
    # Extrapolate only the two auxiliary points used to orient the end normals.
    result[0] = line[0] + (line[1] - line[0]) * (x[0] - at[0]) / lengths[0]
    result[-1] = line[-1] + (line[-1] - line[-2]) * (x[-1] - at[-1]) / lengths[-1]
    return result


def run(p, method):
    if method == "base":
        with source("bay", p):
            return rebound.run(p, "base")
    flags = method.split("-")
    trial = (
        "energy" if method == "energy" else "drag" if "bend" in flags else "straight"
    )
    if "smooth" in flags:
        trial = "smooth"
    if "mapped" in flags:
        trial = "geometry"
    if method == "previous":
        trial = "straight_counter"
    configure = benicia.Trial.configure
    sample = bay_data.score
    base = benicia.inputs()
    corridor = base.build_corridor_with_carquinez_trench

    def geometry(trench):
        cells, faces, beds, widths, shoals = corridor(trench)
        if trench and any(k in flags for k in ("reach", "broad", "span", "axis")):
            delta = np.diff(strait.LINE, axis=0) * strait.SCALE
            stations = (
                np.cumsum(np.linalg.norm(delta, axis=1))
                - np.linalg.norm(delta, axis=1) / 2
            )
            for j, l in enumerate(stations):
                # Heading of the measured channel averaged over the path
                # near each face. Keep the outer corridor's original bearing.
                sigma = 2000 * (2 if "reach" in flags else 3 if "broad" in flags else 4)
                weights = np.exp(-0.5 * ((stations - l) / sigma) ** 2)
                if "axis" in flags:
                    weights[:] = 1.0
                x, y = (delta * weights[:, None]).sum(0)
                face = faces[18 + j]
                faces[18 + j] = (
                    *face[:3],
                    float(np.degrees(np.arctan2(x, y))),
                    *face[4:],
                )
        return cells, faces, beds, widths, shoals

    if set(flags) & {"reach", "broad", "span", "axis"}:
        trial = "drag"
    trace = {}

    def capture(p, m):
        if p in NEW["bay"] or p == "feb26":
            y = bay_data.observations(p)
            for i, name in enumerate(("upper", "lower")):
                trace[name] = pack(y[384:, i], m[384:, i])
            trace.update(first=utc(bay_data.clock(p)[384]), interval=900)
        return sample(p, m)

    def mix(block, dt, region, incident, mode, diag, sections):
        closure(block, dt, region, incident, method, diag, sections)

    def setup(self, b):
        configure(self, b)
        if "brake" in flags:
            b.set_ri_braked_exchange(True)

    original = rebound.closure if method in ("energy", "previous") else mix
    line = spaced(strait.LINE) if "survey" in flags else strait.LINE
    with (
        source("bay", p),
        patch.object(strait, "LINE", line),
        patch.object(base, "build_corridor_with_carquinez_trench", geometry),
        patch.object(bay_data, "score", capture),
        patch.object(benicia.Trial, "configure", setup),
        patch.object(rebound, "closure", original),
    ):
        r = flush.run(p, trial)
    if trace:
        r["trace"] = trace
    return dict(r, trial=method)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in sys.argv[2:] or OLD["bay"]:
        r = run(p, method)
        print(
            method,
            p,
            [round(x["rmse"]) for x in r["all"].values()],
            [round(x["rmse"]) for x in r["last5"].values()],
            flush=True,
        )
        save(f"bay_{method}_{p}", r)
