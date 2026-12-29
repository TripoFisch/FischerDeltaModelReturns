"""Hydraulic projection without tracer inputs and two-date development transfer."""

import sys

import numpy as np

from gd_flow import BIN, closures
from gd_lock import complete, require, seal
from gd_project import bounds, fields, hydraulic, leaveout, support
from gd_score import compare, compare_cherry
from gd_source import AXES, CLOCK, FT, HERE, X, save, series, values
from gd_transport import inject, run

CASES = {
    "reference": ("raw", {"mode": "interpolate"}),
    "gauge": ("profile", {"mode": "interpolate"}),
    "empirical": ("constant", {"mode": "interpolate"}),
    "depth": ("fit", {"mode": "interpolate"}),
    "contrast": ("factor", {"mode": "interpolate"}),
    "bound": ("bounded", {"mode": "interpolate"}),
    "upper": ("profile", {"mode": "boundary"}),
    "raw": ("raw", {}),
    "profile": ("profile", {}),
    "measured": ("constant", {}),
    "fitted": ("fit", {}),
    "calibrated": ("factor", {}),
    "limited": ("bounded", {}),
    "one": ("fast", {}),
    "volume_tight": ("profile", {"volume": 0.05}),
    "volume_loose": ("profile", {"volume": 0.25}),
    "meter_tight": ("profile", {"noise": 0.125}),
    "meter_loose": ("profile", {"noise": 0.50}),
}
SENSITIVE = [
    "reference",
    "gauge",
    "empirical",
    "depth",
    "contrast",
    "bound",
    "raw",
    "profile",
    "measured",
    "fitted",
    "calibrated",
    "limited",
    "one",
]


def score(day, out):
    t = out.t
    limit = inject(day, t).max() / (BIN * CLOCK[day][-1] * FT**3) * 1e-4
    rows = {}
    for i, s in enumerate(out.sites):
        obs = values(day, s, "dye", t)
        primary = out.measurements[0, :, i]
        current = out.outflux[:, i]
        end = CLOCK[day][1]
        if day == "sep" and s in ("F", "S", "M"):
            end = min(end, series(day, s, "dye")[0][-1])
        row = compare(day, s, t, obs, primary, limit, end)
        row.update(
            positive=current.clip(min=0).sum(),
            negative=-current.clip(max=0).sum(),
            crossing_net=current.sum(),
            remaining_upstream=out.passage[-1, i],
        )
        if s == "C":
            row["windows"] = compare_cherry(day, t, obs, primary, current, limit)
        rows[s] = row
    chosen = [z for s, z in rows.items() if day != "sep" or s != "M"]
    q = rows["C"]
    peaks = q.get("expected", {}).get("peaks", [])
    hits = sum(
        any(win["start_h"] <= v < win["end_h"] for v in peaks)
        and win["direction"] * win["net_flux"] >= 0.01
        for win in q["windows"]
    )
    result = {
        "w1_min": np.mean([r["w1_min"] for r in chosen]),
        "peak_min": np.mean([r["peak_miss_min"] for r in chosen]),
        "cherry": q["w1_min"],
        "hits": hits,
        "extras": len(peaks) - hits,
        "absent": sum(r["no_signal"] for r in chosen),
    }
    return result, rows


def evaluate(day, name, dx=30.0, shift=0.0):
    placement, op = CASES[name]
    mode = op.get("mode", "joint")
    d = support(day, dx, placement, shift)
    V, Q = hydraulic(d, **op)
    check = bounds(d, V, Q, mode)
    held = leaveout(d, op)
    check.update(
        held_mae=np.mean([i["mae"] for i in held.values()]),
        held_sign=np.mean([i["sign"] for i in held.values()]),
        held_volume_max=max(i["max_change"] for i in held.values()),
    )
    doc = {"geometry": check, "held": held, "dx": dx, "shift": shift}
    a, q = fields(d, V, Q, mode)
    check["area_min"] = a.min()
    if check["max_volume"] > 0.5 or a.min() <= 0.0 or check["speed_max"] > 1.5:
        doc["skip"] = "Volume, positivity or velocity check"
        return doc
    u = q / a
    if np.abs(u).max() > 1.5:
        doc["skip"] = "Interior velocity check"
        return doc
    probes = {s: X[s] for s in AXES[day] if s != "R"}
    dose = inject(day, 0.5 * (d.grid[1:] + d.grid[:-1]))
    out = run(d.grid, dx, a, u, dose, probes, closures()["K"]["river"])
    summary, rows = score(day, out)
    return doc | {"conservation": out.summary, "scores": summary, "sites": rows}


def execute(day):
    require("follow")
    records = {}
    tasks = [(name, name, 30.0, 0.0) for name in CASES]
    tasks.extend((name + "_fine", name, 15.0, 0.0) for name in SENSITIVE)
    for name in ("profile", "fitted", "calibrated", "limited"):
        tasks.extend(
            (name + "_" + tag, name, 30.0, delta)
            for tag, delta in (("left", -0.03), ("right", 0.03))
        )
    for label, name, dx, shift in tasks:
        doc = evaluate(day, name, dx, shift)
        records[label] = doc
        q = doc["geometry"]
        z = doc.get("scores", {})
        print(
            day,
            label,
            *[round(q[k], 3) for k in ("held_mae", "held_sign", "max_volume")],
            *[round(z.get(k, -1), 1) for k in ("w1_min", "peak_min", "cherry", "hits")],
            flush=True,
        )
    save(day + "-projection", records)


def main(action):
    complete()
    if action == "lock":
        assert not any((HERE / (d + "-projection.json")).exists() for d in CLOCK)
        seal(
            "follow",
            [
                "evaluated.json",
                "gd_project.py",
                "gd_balance.py",
                "scope.md",
                "continuity-plan.md",
                "point-transfer-plan.md",
                "river-grid-plan.md",
            ],
        )
        return
    require("follow")
    if action == "run":
        for day in CLOCK:
            execute(day)
    elif action == "done":
        seal("checked", ["follow.json", "aug-projection.json", "sep-projection.json"])
    elif action == "verify":
        require("checked")
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main(sys.argv[1])
