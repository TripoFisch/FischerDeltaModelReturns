"""Unit pressure modes over channel 268. Integrate resistance and kinetic energy separately."""

import json
import sys
import time
from pathlib import Path

import numpy as np
from aperture import domain, solve
from scipy.spatial import cKDTree

ROUGH = 0.0338
LEVELS = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5)


def column(wet, mask, head, edge, flux, total):
    """Scalar inertia from the energy carried by all orthogonal half-cell velocities."""
    d = wet[mask]
    lengths = np.sum(5.0 / (10.0 * d[edge]), axis=1)
    m = np.dot(lengths, (flux / total) ** 2) / 9.81
    return {
        "inertia": float(m),
        "volume_m3": float(d.sum() * 100.0),
        "surface_m2": int(100 * len(d)),
        "pressure_share": float(head[mask].mean()),
    }


def trial(data, cap, mark, level):
    mapped = mark != "terrain"
    key = "mapped_" if mapped else "terrain_"
    path = data[
        key
        + (
            "anchor_deep"
            if mark == "anchor"
            else "meeting_short"
            if mark == "short"
            else "meeting_deep"
        )
    ]
    bed = data["bed"]
    bank = (bed > -200) & (data["mapped"] if mapped else True)
    valid = bank & (bed < (0.0 if mark == "fixed" else level))
    wet = np.where(valid, level - bed, 0.0)
    shape = domain(wet, path, cap, 20)
    if shape is None:
        return {"connected": False}, None
    record, head, edges, current = solve(wet, *shape, ROUGH)
    record["connected"] = True
    if not record["valid"]:
        return record, None
    region = shape[0]
    record.update(column(wet, region, head, edges, current, record["conductance"]))
    record["entrance_head_fraction"] = float(1.0 - head[tuple(data["D"])])
    dist = cKDTree(path).query(np.argwhere(region))[1]
    at = np.argmin(np.linalg.norm(path - data["D"], axis=1))
    # Pressure work apportioned by the midpoint's projection on the preferred route.
    losses = current * (head[region][edges[:, 0]] - head[region][edges[:, 1]])
    record["entrance_work_fraction"] = float(
        losses[dist[edges].mean(axis=1) <= at].sum() / losses.sum()
    )
    return record, head


def job(work, cap):
    if cap not in (40, 100, 200, 400):
        raise ValueError(cap)
    cases = {"mapped": LEVELS if cap <= 200 else (0.0,), "terrain": (0.0,)}
    if cap == 100:
        cases.update(anchor=(0.0,), short=(0.0,), fixed=LEVELS)
    if cap == 400:
        cases.pop("terrain")
    with np.load(work / "ground.npz") as d:
        data = dict(d)
    summary = {}
    for mark, levels in cases.items():
        rows = summary[mark] = {}
        for stage in levels:
            start = time.monotonic()
            r, h = trial(data, cap, mark, stage)
            rows[str(stage)] = r
            if h is not None:
                print(
                    mark,
                    cap,
                    stage,
                    "C",
                    round(r["conductance"], 4),
                    "M",
                    round(r["inertia"], 5),
                    "A",
                    r["surface_m2"],
                    "DA",
                    round(r["entrance_head_fraction"], 4),
                    "work",
                    round(r["entrance_work_fraction"], 4),
                    "cells",
                    r["cells"],
                    "seconds",
                    round(time.monotonic() - start, 2),
                    flush=True,
                )
                if cap == 100 and mark == "mapped":
                    np.save(work / f"potential-{stage}.npy", h)
            else:
                print(mark, cap, stage, "excluded", r, flush=True)
            (work / f"grid-{cap}.json").write_text(
                json.dumps(summary, indent=2, allow_nan=False) + "\n"
            )


if __name__ == "__main__":
    job(Path(sys.argv[1]), int(sys.argv[2]))
