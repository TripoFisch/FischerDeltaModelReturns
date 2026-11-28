"""Our own solver (#118) against DWR's HYDRO on the same Delta, the same days,
the same forcing: read a finished HYDRO run (fdmr_plugins.dsm2.network), run
fdmr_math::saint_venant from HYDRO's state at the window's start, and compare
every channel end's level and flow, the net flow at the gauged channels, and
each pool's level.

usage: match_dsm2.py RUN_DIR START_DATE DAYS [--json OUT]
       (RUN_DIR holds output/<modifier>.h5, HYDRO's tidefile)
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_plugins.dsm2 import network, output
from fdmr_plugins.fvcom.correct import tidal_mean

# The gauged channels of dsm2.toml's net_checks, with their gauges' names.
GAUGED = {430: "Sacramento R at Rio Vista", 83: "San Joaquin R at Jersey Point", 310: "Threemile Slough",
          274: "Dutch Slough", 106: "Old R at Bacon Island", 144: "Middle R", 90: "Old R near Byron",
          213: "Grant Line Canal", 422: "Sacramento R below Walnut Grove", 423: "Sacramento R below Georgiana Sl"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("start")
    ap.add_argument("days", type=float)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    tf = output.tidefile(a.run_dir)
    import h5py

    with h5py.File(tf) as h:
        d = h["hydro/data/channel flow"]
        from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

        t0, dt = tidefile_start(d.attrs["start_time"][0]), interval_s(d.attrs["interval"][0])
    start = int(datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc).timestamp()) + 8 * 3600
    first = (start - t0) // dt
    steps = int(a.days * 86_400 // dt)
    net, run = network.read(tf, first, steps)
    print(f"network: {net.nodes} nodes, {len(net.channels)} channels, {len(net.pools)} pools, {len(net.links)} gates replayed; "
          f"{sum(len(c[4]) for c in net.channels)} points; {steps} steps of {dt} s", flush=True)
    t = time.time()
    z, q, e = network.simulate(net, run, every=1)
    secs = time.time() - t
    print(f"ran {a.days:g} days in {secs:.1f} s", flush=True)

    tq, tz = run.truth_flow, run.truth_stage  # (steps, channels, 2)
    # Our node levels at each channel end.
    ends = np.array([[c[0], c[1]] for c in net.channels])
    oz = z[:, ends]  # (steps, channels, 2)
    dz = oz - tz
    rms_z = np.sqrt(np.nanmean(dz**2, axis=0))  # (channels, 2)
    dq = q - tq
    rms_q = np.sqrt(np.nanmean(dq**2, axis=0))
    spread = np.nanstd(tq, axis=0)
    rel = rms_q / np.maximum(spread, 1.0)
    per_hour = 3600.0 / dt
    res = {"days": a.days, "start": a.start, "seconds": round(secs, 1),
           "level_rms_m": {"median": float(np.median(rms_z)), "p90": float(np.percentile(rms_z, 90)), "max": float(rms_z.max())},
           "flow_rms_over_tidal_spread": {"median": float(np.median(rel)), "p90": float(np.percentile(rel, 90)), "max": float(rel.max())},
           "gauged": {}, "pools": {}}
    print(f"level, RMS difference over every channel end: median {res['level_rms_m']['median']*100:.1f} cm, "
          f"90th pct {res['level_rms_m']['p90']*100:.1f} cm, max {res['level_rms_m']['max']*100:.1f} cm")
    print(f"flow, RMS difference over the tidal spread: median {res['flow_rms_over_tidal_spread']['median']*100:.1f}%, "
          f"90th pct {res['flow_rms_over_tidal_spread']['p90']*100:.1f}%, max {res['flow_rms_over_tidal_spread']['max']*100:.0f}%")
    worst = np.argsort(rel.max(axis=1))[::-1][:8]
    print("worst channels (flow):", ", ".join(f"{net.channel_ids[k]} ({rel[k].max()*100:.0f}%)" for k in worst))
    worst_z = np.argsort(rms_z.max(axis=1))[::-1][:8]
    print("worst channels (level):", ", ".join(f"{net.channel_ids[k]} ({rms_z[k].max()*100:.1f} cm)" for k in worst_z))
    ids = {c: k for k, c in enumerate(net.channel_ids)}
    for c, name in GAUGED.items():
        k = ids[c]
        ours = np.nanmean(tidal_mean(q[:, k].mean(axis=1), per_hour, edges="missing"))
        theirs = np.nanmean(tidal_mean(tq[:, k].mean(axis=1), per_hour, edges="missing"))
        res["gauged"][name] = {"channel": c, "net_ours": round(float(ours), 1), "net_hydro": round(float(theirs), 1),
                               "tidal_rel_rms": round(float(rel[k].mean()), 3)}
        print(f"  {name:34s} ch {c:4d}: net {ours:8.1f} against HYDRO {theirs:8.1f} m3/s; tidal flow RMS {rel[k].mean()*100:5.1f}% of its spread")
    off = 0
    for p, (name, pool) in enumerate(zip(net.pool_names, net.pools)):
        ours = e[:, off]
        off += 1 + len(pool[1]) + 1  # its unknowns, then the water it holds
        diff = np.sqrt(np.mean((ours - run.truth_pool[:, p]) ** 2))
        res["pools"][name] = round(float(diff), 3)
        print(f"  pool {name:16s} level RMS difference {diff*100:.1f} cm (range {np.ptp(run.truth_pool[:, p])*100:.0f} cm)")
    if a.json:
        a.json.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
