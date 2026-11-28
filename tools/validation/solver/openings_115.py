"""#115 on our own solver: a flooded island's openings with DWR's symmetric
coefficients, against the same openings taking the velocity head of the
channel flow that runs into them (fdmr_math::saint_venant::Facing). Both run
over a kept HYDRO run's window, from HYDRO's state and forcing, and are set
against the experiment's measured daily net flows, and HYDRO's own.

usage: openings_115.py RUN_DIR EXPERIMENT START DAYS GEOMETRY_JSON POOL_WATER_JSON [--json OUT]
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import tomllib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_plugins.dsm2 import network, output
from fdmr_plugins.fvcom.correct import tidal_mean

REGION = Path(__file__).resolve().parents[3] / "regions" / "sf-bay-delta"


def station_channels(run_dir: Path, exp: dict) -> dict:
    """Each net-flow station's DSM2 channel: given, or from HYDRO's output table."""
    echo = next((run_dir / "output").glob("hydro_echo*.inp")).read_text(errors="replace")
    table = {}
    m = re.search(r"^OUTPUT_CHANNEL\s*$(.*?)^END", echo, re.M | re.S)
    for line in (m.group(1).splitlines() if m else []):
        f = line.split()
        if len(f) >= 4 and f[3].lower() == "flow":
            table[f[0].upper()] = int(f[1])
    out = {}
    for st in exp["station"]:
        if st.get("quantity") != "net_flow":
            continue
        ch = st.get("channel") or table.get(st.get("output", st["name"]).upper())
        if ch:
            out[st["name"]] = (int(ch), st.get("place", st["name"]))
    return out


def daily_net(q: np.ndarray, t0: int, dt: float) -> dict:
    """Godin-filtered flow's daily means (PST days), by date."""
    f = tidal_mean(q, 3600.0 / dt, edges="missing")
    days = defaultdict(list)
    for i, v in enumerate(f):
        if np.isfinite(v):
            days[datetime.fromtimestamp(t0 + (i + 1) * dt - 8 * 3600, timezone.utc).strftime("%Y-%m-%d")].append(v)
    per_day = 0.75 * 86_400 / dt
    return {d: float(np.mean(v)) for d, v in days.items() if len(v) >= per_day}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("experiment")
    ap.add_argument("start")
    ap.add_argument("days", type=float)
    ap.add_argument("geometry", type=Path)
    ap.add_argument("pool_water", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--flooded", help="reservoirs to run as 2D flooded blocks, comma separated (instead of facing openings)")
    ap.add_argument("--dx", type=float, default=100.0, help="the 2D blocks' cell size, m")
    ap.add_argument("--bathymetry", type=Path, help="a folder of measured beds, NAME.json each (bathymetry.py)")
    a = ap.parse_args()
    exp = next(e for e in tomllib.loads((REGION / "experiments.toml").read_text())["experiment"] if e["name"] == a.experiment)
    tf = output.tidefile(a.run_dir)
    import h5py

    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

    with h5py.File(tf) as h:
        d = h["hydro/data/channel flow"]
        t0, dt = tidefile_start(d.attrs["start_time"][0]), interval_s(d.attrs["interval"][0])
    start = int(datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc).timestamp()) + 8 * 3600
    first = (start - t0) // dt
    steps = int(a.days * 86_400 // dt)
    net, run = network.read(tf, first, steps)
    stations = station_channels(a.run_dir, exp)
    ids = {c: k for k, c in enumerate(net.channel_ids)}
    measured = defaultdict(dict)
    with open(REGION / "experiments" / a.experiment / "measured.csv") as fh:
        for r in csv.DictReader(fh):
            if r["quantity"] == "net_flow" and r["value"]:
                measured[r["station"]][r["date"]] = float(r["value"])
    _, q_base, _ = network.simulate(net, run)
    geo = json.loads(a.geometry.read_text())
    pw = json.loads(a.pool_water.read_text())["pools"]
    if a.flooded:
        for name in a.flooded.split(","):
            bed = a.bathymetry / f"{name}.json" if a.bathymetry else None
            bathy = json.loads(bed.read_text()) if bed and bed.exists() else None
            for line in network.use_flooded(net, run, name, geo, pw, a.dx, bathy):
                print("  ", line)
        facing = []
        label = "ours, 2D"
    else:
        facing = network.add_facing(net, geo, pw)
        print(f"facing channels set: {len(facing)}")
        label = "ours, facing"
    import time

    t_ = time.time()
    _, q_face, _ = network.simulate(net, run)
    print(f"second run: {time.time() - t_:.0f} s")
    t_run = run.t0
    res = {}
    print(f"{'station':32s} {'days':>4s} {'measured':>9s} {'HYDRO':>8s} {'ours, DWR':>10s} {label:>13s}")
    for name, (ch, place) in stations.items():
        k = ids.get(ch)
        if k is None:
            continue
        series = {"HYDRO": run.truth_flow[:, k].mean(axis=1), "base": q_base[:, k].mean(axis=1), "facing": q_face[:, k].mean(axis=1)}
        nets = {s: daily_net(v, t_run, dt) for s, v in series.items()}
        days = sorted(set(measured.get(name, {})) & set(nets["base"]))
        if not days:
            continue
        row = {"days": len(days), "measured": np.mean([measured[name][d] for d in days])}
        row.update({s: np.mean([nets[s][d] for d in days]) for s in series})
        res[name] = {**{k_: round(float(v), 1) for k_, v in row.items() if k_ != "days"}, "days": len(days), "channel": ch}
        print(f"{place[:32]:32s} {len(days):4d} {row['measured']:9.1f} {row['HYDRO']:8.1f} {row['base']:10.1f} {row['facing']:13.1f}")
    if a.json:
        a.json.write_text(json.dumps({"facing": facing, "stations": res}, indent=1))


if __name__ == "__main__":
    main()
