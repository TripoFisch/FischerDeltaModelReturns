"""Salinity and parcels through flooded ground (#174): our solver on DWR's
historical inputs for 15 January to 21 March 2024 (as network.py), with the
ground and without it, and on each run's own water, with no tidefile between:

1. EC by our transport block (`fdmr_plugins.transport`, through
   `qual_driver.solver_grid` and `state.from_solver`) with QUAL's own study
   inputs, the ground's cells among the places it goes through (#174);
2. parcels by the browser's network engine (`fdmr_py.NetworkParcels`) on the
   run's own water written as a network reach (`fdmr_plugins.transport.reach`),
   the ground's cells as pools, so a parcel crosses a bank face into the
   ground and back out.

Each run is timed: the solver, its water for the block, the block, and the
parcels. Reported, against the run without the ground:
- each channel's daily mean EC: those that changed most, and where;
- the ground's own EC (its water's mean, each day);
- parcels released in the Mokelumne at Benson's Ferry (DWR's channel at node
  257) at the start of each RELEASES: their fate after `PARCEL_DAYS` days
  (in the water, to sea, exported, diverted), the share on the ground at
  most, and the channels whose share of the parcels changed most.

On the runner or in WSL fdmr-dev (DWR's DSM2 inputs and a dsstool), from
python/:

    python ../tools/validation/flooded_ground/transport.py ../regions/sf-bay-delta \\
        --work /srv/fdmr-data/scratch/flooded-174 --json /tmp/transport_174.json [--runs river river+ground]
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))  # this checkout's code first
sys.path.insert(0, str(HERE))

from fdmr_plugins import tidal_network  # noqa: E402
from fdmr_plugins.dsm2 import driver, operate, qual_driver, study  # noqa: E402
from fdmr_plugins.dsm2.fields import interval_s as step_of  # noqa: E402
from fdmr_plugins.flooded.ground import load as load_ground  # noqa: E402
from fdmr_plugins.flooded.ground import region_pools  # noqa: E402
from fdmr_plugins.transport import reach, state  # noqa: E402
from fdmr_runner import experiment, river_channels  # noqa: E402

import network  # noqa: E402  (this folder's)

DAY = 86_400
RUNS = ("dwr", "ground", "river", "river+ground")
BENSON_NODE = 257  # the Mokelumne below the Cosumnes, at Benson's Ferry
RELEASES = ("2024-02-01", "2024-03-01")  # before the floods, and the largest (UTC midnight)
PARCEL_DAYS = 10
PARCELS = 20_000
DISPERSION = 50.0  # m2/s, the viewer's network dispersion (fdmr_runner.backtrace.DISPERSION)


def peak_mb() -> int:
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


def exports_of(region: Path, names: list[str]) -> np.ndarray:
    import tomllib

    ex = set(tomllib.loads((region / "dsm2.toml").read_text(encoding="utf-8")).get("exports", {}))
    return np.array([n in ex for n in names], dtype=bool)


def dispersion(inputs, net, rivers: list) -> dict:
    """Each channel's dispersion length (ft) by its number, DWR's; a river carried as our solver's channels
    (#175) takes that of DWR's channel at the node it joins."""
    disp = qual_driver.dispersion_of(inputs)
    at = {}
    for r in inputs.rows("CHANNEL"):
        for nd in (int(r["UPNODE"]), int(r["DOWNNODE"])):
            at.setdefault(nd, float(r["DISPERSION"]))
    for cid in net.channel_ids:
        if cid not in disp and isinstance(cid, tuple) and cid[0] == "river":
            node = next(int(rv["node"]) for rv in rivers if rv["reach"] == cid[1])
            disp[cid] = at[node]
    return disp


def daily(values: np.ndarray, times: np.ndarray) -> dict:
    """Each PST day's mean of rows of `values` sampled at `times` (UTC)."""
    day = np.floor((times - 8 * 3600) / DAY).astype(int)
    out = {}
    for d in np.unique(day):
        sel = day == d
        if sel.sum() >= 48:  # most of a day of 15-minute samples
            out[datetime.fromtimestamp(int(d) * DAY, timezone.utc).strftime("%Y-%m-%d")] = values[sel].mean(axis=0)
    return out


def parcels_run(g, water, lay, folder: Path, start: int, channel: int, seed: int) -> dict:
    """Parcels released in `channel`'s middle at `start`, followed for PARCEL_DAYS days: where they are each hour."""
    e = reach.tracer(lay, folder, start, seed, DISPERSION, end=start + (PARCEL_DAYS + 1) * DAY)
    e.set_time(start)
    e.add_release(channel, 0.5, float(start), 1.0, PARCELS)
    share = np.zeros((PARCEL_DAYS * 24, lay.channels + lay.pools))
    ground = []
    for h in range(PARCEL_DAYS * 24):
        e.step_to(float(start + 3600 * (h + 1)))
        where, _ = e.parcels()
        where = np.asarray(where, dtype=int)
        share[h] = np.bincount(where, minlength=lay.channels + lay.pools)[:lay.channels + lay.pools] / PARCELS
        ground.append(float(share[h, lay.channels + g.net.pools:].sum()))
    return {"share": share, "ground": np.array(ground), "in_water": e.mass_in_water()}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--json", type=Path, required=True)
    ap.add_argument("--runs", nargs="*", default=["river", "river+ground"], choices=RUNS)
    ap.add_argument("--flooded-scheme", default="semi-implicit", choices=("semi-implicit", "explicit"))
    a = ap.parse_args(argv)
    s = network.settings(a.region)
    start, end = experiment.midnight(network.START), experiment.midnight(network.END)
    run_dir = a.work / "run"
    a.work.mkdir(parents=True, exist_ok=True)
    study.build(s, run_dir, start, end, [])
    pools_file = region_pools(a.region)
    if pools_file:
        from fdmr_plugins.dsm2 import breach
        from fdmr_runner.delta import tidal_pools

        breach.add_pools(run_dir, s.mains, tidal_pools(pools_file, a.region)[0])
    inputs = driver.read(run_dir / "hydro.inp")
    main_q = run_dir / "qual_ec.inp"
    dt = step_of(inputs.scalar("hydro_time_step"))
    steps = (end - start) // dt
    ground = load_ground(a.region, pools_file, date.fromisoformat(network.START))
    rivers = river_channels.load(a.region)
    flows = qual_driver.flows_of(inputs)
    t_q, c0 = qual_driver.qual_start(main_q)
    out: dict = {"run": [network.START, network.END], "step_s": dt, "flooded_scheme": a.flooded_scheme, "runs": {}}
    kept: dict = {}
    for label in a.runs:
        clock: dict = {}
        t = time.time()
        d = driver.drive(inputs, start, steps, s.tool)
        if "river" in label:
            for r in rivers:
                tidal_network.add_river(d.net_op, d.run_op, r)
        if "ground" in label:
            for name, block in ground:
                tidal_network.add_ground(d.net_op, d.run_op, block, name)
        bnodes = [n for n, _ in d.run_op.stage]
        _, q, e, pts = driver.run(d, points=True, flooded_scheme=a.flooded_scheme)
        clock["solver_s"] = round(time.time() - t)
        print(f"{label}: solver {clock['solver_s']} s, peak {peak_mb()} MB", flush=True)

        t = time.time()
        if [f[0] for f in flows] != d.flow_names:
            raise ValueError("the external flows are not in run.qext's order")
        pools = [p.lower() for p in d.net_op.pool_names]
        qext_pool = [pools.index(str(f[1]).lower()) if f[2] else -1 for f in flows]
        water = state.from_solver(d.net_op, d.run_op, e, pts, operate.pool_sizes(d.net_op, d.specs), qext_pool)
        del pts, e
        d.run_op.qext = None
        d.run_op.stage = [(n, []) for n in bnodes]
        g = qual_driver.solver_grid(d.net_op, d.run_op, dispersion(inputs, d.net_op, rivers), flows,
                                    gates=d.specs["gates"])
        clock["water_s"] = round(time.time() - t)
        print(f"{label}: water {clock['water_s']} s, peak {peak_mb()} MB", flush=True)

        t = time.time()
        times = g.t0 + g.dt * np.arange(steps + 1, dtype=np.int64)
        src = qual_driver.sources(main_q, g, times, s.tool)
        sts = qual_driver.stations_from(main_q, g)
        got: list = []
        basin_ec: list = []

        def tally(r, tr, *_):
            if (r - qual_driver.record_of(g, t_q)) % 3 == 0:
                basin_ec.append([float((c * v).sum() / max(v.sum(), 1.0)) for c, v in zip(tr.cb, tr.vb)])

        rec, st_out, tr, check = qual_driver.run(water, src, g, qual_driver.record_of(g, t_q), steps, sts, c0,
                                                 fields=got, tally=tally)
        clock["transport_s"] = round(time.time() - t)
        print(f"{label}: transport {clock['transport_s']} s, peak {peak_mb()} MB {check}", flush=True)
        t_rec = g.t0 + g.dt * rec
        ch = np.array([f[0] for f in got], dtype=np.float32)

        t = time.time()
        folder = a.work / f"reach_{label.replace('+', '_')}"
        lay = reach.write(g.net, water, folder, g.qext_at, g.qext_pool, exports_of(a.region, g.qext_names))
        benson = next(c for c, u in enumerate(g.net.up) if g.node_ids[u] == BENSON_NODE)  # the channel below it
        par = {day: parcels_run(g, water, lay, folder, experiment.midnight(day), benson, seed=174 + k)
               for k, day in enumerate(RELEASES)}
        clock["parcels_s"] = round(time.time() - t)
        print(f"{label}: parcels {clock['parcels_s']} s, peak {peak_mb()} MB", flush=True)

        rec_out = {"seconds": clock, "peak_mb": peak_mb(), "mass_check": check, "cells": int(g.net.cells),
                   "ground_cells": [b.cells for b in g.net.basins]}
        if g.net.basins:
            be = np.array(basin_ec)
            rec_out["ground_ec_daily"] = {k: [round(float(x), 1) for x in v]
                                          for k, v in daily(be, t_rec[:len(be)]).items()}
        rec_out["parcels"] = {day: {"ground_most": round(float(p["ground"].max()), 4),
                                    "ground_most_at_h": int(p["ground"].argmax()) + 1,
                                    "in_water_end": round(float(p["in_water"]), 4)} for day, p in par.items()}
        out["runs"][label] = rec_out
        kept[label] = (daily(ch, t_rec), par, list(g.channel_ids), lay.channels)
        del water, tr, got, ch

    base = a.runs[0]
    b_ec, b_par, ids, n_ch = kept[base]
    for label in a.runs[1:]:
        ec, par, ids2, _ = kept[label]
        n = min(len(ids), len(ids2))
        days = sorted(set(b_ec) & set(ec))
        diff = np.array([ec[k][:n] - b_ec[k][:n] for k in days])
        rel = diff / np.maximum(np.array([b_ec[k][:n] for k in days]), 1.0)
        worst = np.argsort(-np.abs(rel).max(axis=0))[:15]
        out["runs"][label]["ec_changed_most"] = [
            {"channel": ids[c] if isinstance(ids[c], (int, str)) else str(ids[c]),
             "largest_daily_change_uScm": round(float(diff[np.abs(rel[:, c]).argmax(), c]), 1),
             "largest_daily_change_pct": round(100 * float(rel[np.abs(rel[:, c]).argmax(), c]), 2),
             "on": days[int(np.abs(rel[:, c]).argmax())],
             "mean_without_uScm": round(float(np.mean([b_ec[k][c] for k in days])), 1)} for c in worst]
        out["runs"][label]["parcels_changed_most"] = {}
        for day in RELEASES:
            sa, sb = par[day]["share"][:, :n], b_par[day]["share"][:, :n]
            d_mean = (sa - sb).mean(axis=0)  # the parcels' mean share over the days, with less without
            top = np.argsort(-np.abs(d_mean))[:10]
            out["runs"][label]["parcels_changed_most"][day] = [
                {"channel": ids[c] if isinstance(ids[c], (int, str)) else str(ids[c]),
                 "mean_share_change": round(float(d_mean[c]), 5),
                 "mean_share_without": round(float(sb[:, c].mean()), 5)} for c in top]
    a.json.write_text(json.dumps(out, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)) + "\n",
                      encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("seconds", "peak_mb", "parcels", "mass_check")}
                      for k, v in out["runs"].items()}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
