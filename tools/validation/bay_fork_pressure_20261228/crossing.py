"""Separate imposed slough draw from passing momentum, then track a tide."""

import json
import sys
from pathlib import Path

import numpy as np
from head import BRANCH, reads
from patch_flow import Patch, forcing


def across(patch):
    # Split the main river about its central axis just upstream of the turn.
    g = patch.geo
    xy = np.column_stack([g[a][g["active"]] for a in ("X", "Y")])
    upstream = g["direction"][0]
    across = np.array([-upstream[1], upstream[0]])
    across *= np.sign(across @ g["direction"][2])
    x = xy @ upstream
    lateral = xy @ across
    section = (x > 85) & (x < 125) & (abs(lateral) < 120)
    mid = np.median(lateral[section])
    sides = [section & ((lateral - mid) * a > 15) for a in (1, -1)]
    assert min(m.sum() for m in sides) > 3
    return sides


def run(s, dx, closed):
    out = []
    for p in (0.5, 0.005, 0.1, 0.9):
        info = forcing(s, p)
        obj = Patch(s, dx, info["level"], 1.0 if dx == 4 else 2.0, True)
        probes = obj.probe() + across(obj)
        record = []
        for step in range(int(6000 / obj.dt)):
            now = step * obj.dt
            factor = 0.5 - 0.5 * np.cos(np.pi * min(now / 900.0, 1.0))
            obj.advance(
                info["approach"] * factor, 0 if closed else info["branch"] * factor
            )
            if now >= 4800:
                val = obj.values(probes) * 1000
                record.append([val[1] - val[0], val[2] - val[0], val[5] - val[6]])
        data = np.array(record)
        out.append(
            {
                "quantile": p,
                "dx": dx,
                "closed": closed,
                "mean_mm": np.mean(data, 0).tolist(),
                "std_mm": np.std(data, 0).tolist(),
                "storage_m3": obj.storage,
                "worst": obj.worst,
            }
        )
        print(s, dx, closed, p, np.round(data.mean(0), 3))
    Path(f"{s}-{dx}-{int(closed)}-cross.json").write_text(
        json.dumps(out, allow_nan=False)
    )


def evolve(s, dx):
    info = forcing(s, 0.005)
    _, _, f = reads()
    i, _, h = [list(f["ids"]).index(k) for k in BRANCH[s]]
    origin = info["time"]
    times = np.arange(origin - 4 * 3600, origin + 3600 + 1, 2)
    qa = np.interp(times, f["t"], f["q"][:, i, 1])
    qb = np.interp(times, f["t"], f["q"][:, h, 0])
    series = {}
    for mode in ("full", "drag"):
        obj = Patch(s, dx, info["level"], 2.0, mode == "full")
        probes = obj.probe() + across(obj)
        record = []
        for k, t in enumerate(times):
            factor = 0.5 - 0.5 * np.cos(np.pi * min(2 * k / 900.0, 1.0))
            obj.advance(qa[k] * factor, qb[k] * factor)
            if t >= origin - 3 * 3600 and t % 300 == 0:
                val = obj.values(probes) * 1000
                record.append(
                    [
                        int(t),
                        qa[k],
                        qb[k],
                        val[1] - val[0],
                        val[2] - val[0],
                        val[5] - val[6],
                    ]
                )
        series[mode] = record
        series[mode + "_volume_drift"] = obj.storage
        series[mode + "_residual_m"] = obj.worst
    Path(f"{s}-{dx}-tide.json").write_text(json.dumps(series, allow_nan=False))
    print(s, dx, "steps", len(record))


if __name__ == "__main__":
    case = sys.argv[1]
    dx = int(sys.argv[2])
    for mode in sys.argv[3:]:
        if mode == "tide":
            evolve(case, dx)
        else:
            run(case, dx, mode == "closed")
