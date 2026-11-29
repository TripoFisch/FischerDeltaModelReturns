"""#41 on our own solver: does a finer grid in space and time bring back the
tide-driven net flow round Franks Tract?

Sridharan et al. (2018, appendix C, ref:sridharan2018dsm2) find DSM2's points
too far apart for the waves made between junctions, so it needs a large time
weighting (0.6) to stay steady, and so resolves weakly nonlinear effects,
such as tidal residual flows, poorly. They suggest about 200 m and 20 s. Our
solver runs on HYDRO's own points, step and weighting, and misses the same
way HYDRO does. This runs a kept HYDRO run's window, from HYDRO's state and
forcing, once per setting (`network.refine`), and sets each gauge's daily
net flow against the measured and HYDRO's.

usage: resolution_41.py RUN_DIR EXPERIMENT START DAYS --try NAME:max_dx=200,substeps=15,theta=0.55 ... [--json OUT]
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import tomllib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openings_115 import REGION, daily_net, station_channels  # noqa: E402

from fdmr_plugins.dsm2 import network, output  # noqa: E402


def setting(text: str) -> tuple[str, dict]:
    name, _, rest = text.partition(":")
    kw = {}
    for part in filter(None, rest.split(",")):
        k, v = part.split("=")
        kw[k] = int(v) if k == "substeps" else float(v)
    return name, kw


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("experiment")
    ap.add_argument("start")
    ap.add_argument("days", type=float)
    ap.add_argument("--try", dest="tries", action="append", default=[], help="NAME:max_dx=M,substeps=K,theta=T")
    ap.add_argument("--json", type=Path)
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
    with open(REGION / "experiments" / a.experiment / "measured.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["quantity"] == "net_flow" and r["value"]:
                measured[r["station"]][r["date"]] = float(r["value"])
    series = {"HYDRO": run.truth_flow}
    notes = {}
    for text in a.tries:
        name, kw = setting(text)
        n2, r2 = network.refine(net, run, **kw)
        pts = sum(len(c[4]) for c in n2.channels)
        t_ = time.time()
        try:
            _, q, _ = network.simulate(n2, r2, every=kw.get("substeps", 1))
        except ValueError as e:
            print(f"{name}: failed, {e}", flush=True)
            notes[name] = {"failed": str(e)}
            continue
        notes[name] = {**kw, "points": pts, "dt": r2.dt, "seconds": round(time.time() - t_)}
        print(f"{name}: {pts} points, dt {r2.dt:g} s, theta {r2.theta}, {notes[name]['seconds']} s", flush=True)
        series[name] = q
    names = list(series)
    print(f"\n{'station':32s} {'days':>4s} {'measured':>9s} " + " ".join(f"{n:>10s}" for n in names))
    res = {}
    for st, (ch, place) in stations.items():
        k = ids.get(ch)
        if k is None:
            continue
        nets = {n: daily_net(s[:, k].mean(axis=1), run.t0, dt) for n, s in series.items()}
        days = sorted(set(measured.get(st, {})) & set(nets["HYDRO"]))
        if not days:
            continue
        row = {"measured": float(np.mean([measured[st][x] for x in days]))}
        row.update({n: float(np.mean([nets[n].get(x, np.nan) for x in days])) for n in names})
        res[st] = {"place": place, "channel": ch, "days": len(days), **{k_: round(v, 1) for k_, v in row.items()}}
        print(f"{place[:32]:32s} {len(days):4d} {row['measured']:9.1f} " + " ".join(f"{row[n]:10.1f}" for n in names))
    if a.json:
        a.json.write_text(json.dumps({"settings": notes, "stations": res}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
