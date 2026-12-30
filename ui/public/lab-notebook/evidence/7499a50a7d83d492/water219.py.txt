"""Match end stages to signed interval means and check the archived storage budget."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from circulation import DT, archive
from fdmr_plugins.dsm2.driver import DATUM
from fdmr_plugins.dsm2.operated_quality import clock_of
from replay import DATES, REFERENCE, digest


def water(w, arm, day, out):
    if day not in DATES:
        raise ValueError("Unregistered period")
    record = json.loads(REFERENCE.read_bytes())["inputs"][day]
    path = (w if day == "11-19" else w / day) / "network.pickle"
    if digest(path) != record["water_sha256"]:
        raise ValueError("Unverified water")
    with path.open("rb") as src:
        g, h, _, z = pickle.load(src)
    t = clock_of(g, h)
    j = np.flatnonzero(t > record["issue"])
    assert j.min() > 0 and DATUM == "NAVD88"
    source, sink, clock = archive(arm, day)
    np.testing.assert_array_equal(clock, t[j])
    i = g.channel_ids.index(268)
    assert (g.node_ids[g.net.up[i]], g.node_ids[g.net.down[i]]) == (216, 219)
    q = h.flow[j, i].astype(float)
    np.testing.assert_allclose(-q[:, 0], source[:, 2] - sink[:, 2], atol=1.0e-7)
    ts = np.r_[j[0] - 1, j]
    assert np.all(np.diff(t[ts]) == DT)
    stage = z[i][ts].astype(float)
    vol = h.volume[ts, i].astype(float)
    err = np.diff(vol) - DT * (q[:, 0] - q[:, 1])
    net = float(np.sum(q[:, 0] - q[:, 1]) * DT)
    # Rounding of the archived float32 records is checked separately from dynamics.
    eps = 2.0**-23
    bound = eps * (abs(vol[:-1]) + abs(vol[1:]) + DT * abs(q).sum(axis=1))
    np.savez(out / (day + ".npz"), time=t[ts], stage=stage, volume=vol, q=q)
    data = {
        "start_utc": int(t[ts[0]]),
        "stop_utc": int(t[ts[-1]]),
        "intervals": len(j),
        "water_sha256": record["water_sha256"],
        "stage_m": np.percentile(stage, [0, 50, 100]).tolist(),
        "p95_head_m": float(np.percentile(abs(np.diff(stage, axis=1)), 95)),
        "volume_m3": np.percentile(vol, [0, 50, 100]).tolist(),
        "gross_m3": (DT * abs(q).sum(axis=0)).tolist(),
        "storage_change_m3": float(vol[-1] - vol[0]),
        "net_in_m3": net,
        "net_residual_m3": float(vol[-1] - vol[0] - net),
        "peak_residual_m3": float(max(abs(err))),
        "above_f32_bound": int(np.sum(abs(err) > bound)),
    }
    print(day, data)
    return data


if __name__ == "__main__":
    w, arm, work, out = map(Path, sys.argv[1:5])
    data = {day: water(w, arm, day, work) for day in DATES}
    (out / "archive.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
