"""Signed transfer residuals. Positive means too much water going into the Bay."""

import argparse
from pathlib import Path

import cell_trial as trial
import numpy as np
from bernstein import Bernstein

from audit import (
    Edition,
    aggregate,
    outward,
    require,
    shared_inputs,
    stat,
    subset,
    utc,
    windows,
)


def stats(residual):
    return {"per_mouth": stat(residual), "sum_over_mouths": stat(residual.sum(1))}


def evidence(source, changed):
    ed, _, clocks, _, a, b, t, h, water, _ = shared_inputs(source)
    selected = np.flatnonzero(windows(t, max(clocks.values()))["forecast"])
    times = t[selected]
    target = b[h[selected]]
    control = a[h[selected]]
    old = water[selected]
    proposal = Edition(changed / "versions/ours")
    f, v = proposal.water("bay")
    common, _, where = subset(times, f)
    require(len(times) == 336 and np.array_equal(times, common), "missing common time")
    new = v[where]
    require(np.array_equal(old[:, 2], new[:, 2]), "water level changed")

    def factory(mesh, keys):
        return Bernstein(
            mesh,
            keys,
            "relax",
            ed.geometry["bay"],
            [utc(ts) for ts in times],
            interior=False,
            ports=True,
        )

    mesh, _, budget = trial.mesh_data(
        ed.mesh["bay"],
        ("delta", "coast"),
        old,
        new[:, :2].astype(float) - old[:, :2],
        "hybrid",
        factory,
    )
    require(not mesh.open_actions, "recompute changed open-inlet normal profile")

    def mouths(fields, exact):
        return aggregate(
            -outward(ed.grid, ed.grid.edges["delta"], fields, exact), ed.seg, len(ed.cuts)
        )

    values = {}
    summary = {}
    for name in ("midpoint", "integral"):
        base = mouths(old, name == "integral")
        delivered = mouths(new, name == "integral")
        extra = aggregate(-budget[name][:, mesh.edges["delta"]], ed.seg, len(ed.cuts))
        delta = extra - (target - control)
        original = base - control
        total = base + extra - target
        require(np.max(abs(delta + original - total)) < 1e-8, "sum does not close")
        require(
            (abs(delta) <= 0.01 + 2e-6 * abs(target - control)).all(), "missing incremental flow"
        )
        rows = {
            "reference": original,
            "as_published": delivered - target,
            "profile": total,
            "increment_as_published": (delivered - base) - (target - control),
            "increment_profile": delta,
        }
        summary[name] = {k: stats(v) for k, v in rows.items()}
        values[name] = rows
    channels = []
    for i, name in enumerate(ed.ids):
        record = {
            "id": name,
            "edges": int(np.sum(ed.seg == i)),
            "mean_reference_m3_s": float(control[:, i].mean()),
            "mean_sturgeon_m3_s": float(target[:, i].mean()),
        }
        for key, rows in values.items():
            record[key] = {
                k: {"mean": float(v[:, i].mean()), "rms": float(np.sqrt(np.mean(v[:, i] ** 2)))}
                for k, v in rows.items()
            }
        channels.append(record)
    return {
        "issue": utc(clocks["issue"]),
        "available": utc(clocks["created"]),
        "start": utc(times[0]),
        "end": utc(times[-1]),
        "hours": len(times),
        "units": "m3/s",
        "sign": "Bay mesh received minus matching network supplied",
        "meaning": {
            "reference": "Original Bay versus reference network",
            "as_published": "Private optional FDF1 replay versus Sturgeon network",
            "profile": "Original Bay plus corrected triangle increment versus Sturgeon network",
            "increment_as_published": "Optional FDF1 change less (Sturgeon − reference)",
            "increment_profile": "New triangle increment less (Sturgeon − reference)",
        },
        "summary": summary,
        "channels": channels,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("source", "changed", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    trial.save(a.output, evidence(a.source, a.changed))
