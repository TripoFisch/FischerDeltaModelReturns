"""#156: our transport block on our own solver's water, with no tidefile
between them, on a finished live run, beside QUAL and the gauges.

1. Our solver runs the whole run from DWR's own inputs (the DSM2 driver,
   fdmr_plugins.dsm2.driver), DWR's gates operated by DWR's rules on its own
   water from HYDRO's start, every step kept.
2. Our transport block carries EC on that water directly
   (fdmr_plugins.transport.state, qual_driver.solver_grid) with QUAL's own
   inputs, from QUAL's start, with each scheme asked for: the block's
   (limited through the junctions) and, for comparison, the block as #124
   built it (limited within each channel only, upwind at its ends).
3. The same block on HYDRO's own tidefile, each scheme, so the flows' source
   and the scheme are seen apart; with --more-cell-lengths, at those cell
   lengths too, so the resolution is seen apart as well.
4. Each against QUAL's station output and the gauges at the cycle's EC
   checks, every 15 minutes from 7 days after the run's start to the
   cycle's time (as transport_124.py's live check), with the experiments'
   5% rule on the mean absolute difference against QUAL's.
5. Each channel's mean EC over the same time against QUAL's own HDF5
   output: how much saltier or fresher ours is, channel by channel. With
   --variance, each channel's variance budget too (Burchard and Rennau
   2008, online as Schlichting et al. 2023): what the scheme's own mixing
   took and what dispersion took, to set beside where ours is saltier.
6. With --shadow-days, the shadow's way (fdmr_runner.shadow, #120, #172):
   HYDRO's water up to the window, our solver's in it, our block's EC
   written as QUAL writes its output (qual_driver.on_shadow, into
   RUN/ours_156/), each channel against QUAL's over the window.

usage (on the runner, from python/):
  python ../tools/validation/transport/ours_156.py RUN_DIR --region ../regions/sf-bay-delta \
      --store /srv/fdmr-data/store/fdmr.sqlite [--more-cell-lengths 100] [--shadow-days 21] --json ours_156.json
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# This checkout's own code first, whatever else the interpreter has installed.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from transport_124 import scores, verdict  # noqa: E402

DSSTOOL = "/srv/fdmr-data/dsm2/bin/dsstool"
DAY = 86_400
STEP = 900


def peak_mb() -> int:
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


def against_qual(qual_h5: Path, t1: int, ours: np.ndarray, first: int, n: int) -> dict:
    """Each channel's mean EC over [first, first + n steps), ours (15-minute
    samples from UTC t1) less QUAL's own output: the spread over the
    channels where QUAL's mean is over 200 uS/cm, absolute and relative."""
    from contextlib import ExitStack

    from fdmr_plugins.dsm2 import fields as dsm2_fields

    with ExitStack() as stack:
        q = dsm2_fields._open_quality(stack, qual_h5, None, None)
        qual = q.ec.get(q.ec.names.index("ec"), first, n, STEP, ours.shape[1])
    j0 = (first - t1) // STEP
    mine = np.full_like(qual, np.nan)
    have = ours[max(j0, 0): j0 + n]
    mine[max(-j0, 0): max(-j0, 0) + have.shape[0]] = have
    mq, mo = np.nanmean(qual, axis=0), np.nanmean(mine, axis=0)
    ok = np.isfinite(mq) & np.isfinite(mo) & (mq > 200.0)
    d, r = (mo - mq)[ok], ((mo - mq) / mq)[ok]

    def pct(x):
        return {f"p{p}": round(float(np.percentile(x, p)), 3) for p in (10, 25, 50, 75, 90)}
    return {"channels": int(ok.sum()), "difference": pct(d), "relative": pct(r),
            "saltier_by_5pc": int((r > 0.05).sum()), "fresher_by_5pc": int((r < -0.05).sum())}


def shadow_way(a, tf: Path, main_q: Path, qual_h5: Path, schemes: list, cell: dict) -> dict:
    """The shadow's run over the run's last `a.shadow_days` days and our block's
    EC on it by `qual_driver.on_shadow`, each scheme, against QUAL's own."""
    import h5py

    from fdmr_plugins.dsm2 import network, operate, qual_driver
    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

    with h5py.File(tf, "r") as h:
        dset = h["hydro/data/channel flow"]
        t0, dt, records = tidefile_start(dset.attrs["start_time"][0]), int(interval_s(dset.attrs["interval"][0])), dset.shape[0]
    steps = int(a.shadow_days * DAY) // dt
    first = records - 1 - steps
    out: dict = {"days": a.shadow_days, "start": t0 + first * dt, "seconds": {}}
    t = time.time()
    net, hydro = network.read(tf, first, steps)
    net_op, run_op, op, specs = operate.prepare(tf, net, hydro, first, a.dsstool)
    op.sv = operate.solver(net_op, run_op, specs)
    operate.run_up(op, tf, first)
    _, _, e, pts = operate.simulate(op, run_op, specs, first, points=True)
    out["seconds"]["solver"] = round(time.time() - t)
    for scheme in schemes:
        t = time.time()
        f = a.run / "ours_156" / f"ec_{scheme}.h5"
        check = qual_driver.on_shadow(tf, first, net_op, run_op, e, pts, operate.pool_sizes(net_op, specs), main_q, f,
                                      a.dsstool, scheme=scheme, **cell)
        out["seconds"][scheme] = round(time.time() - t)
        with h5py.File(f, "r") as h:
            ours = h["output/channel avg concentration"][:, 0, :]
        w0 = t0 + first * dt + STEP
        out[scheme] = {"mass_check": check, "against_qual": against_qual(qual_h5, check["start"], ours, w0,
                                                                         int(steps * dt // STEP) - 1)}
        print(scheme, json.dumps(out[scheme]), f"peak {peak_mb()} MB", flush=True)
    out["peak_mb"] = peak_mb()
    return out


def main() -> None:
    from fdmr_plugins.dsm2 import driver, operate, output, qual_driver
    from fdmr_plugins.transport import state
    from fdmr_runner import delta

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    ap.add_argument("--region", type=Path, required=True)
    ap.add_argument("--store", type=Path)
    ap.add_argument("--dsstool", default=DSSTOOL)
    ap.add_argument("--cell-length", type=float, default=None, help="m: the block's target cell length (its own by default)")
    ap.add_argument("--schemes", default="tvd-van-leer,tvd-van-leer-inner")
    ap.add_argument("--more-cell-lengths", type=float, nargs="*", default=[],
                    help="m: the block on HYDRO's flows at these cell lengths too, each scheme")
    ap.add_argument("--variance", action="store_true",
                    help="keep the block's variance budget: the scheme's mixing and dispersion's, channel by channel")
    ap.add_argument("--shadow-days", type=float, default=0.0,
                    help="also the shadow's way over the run's last days (qual_driver.on_shadow); writes RUN/ours_156/")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    schemes = [x.strip() for x in a.schemes.split(",") if x.strip()]
    cell = {"cell_length": a.cell_length} if a.cell_length else {}
    res: dict = {"run": a.run.name, "seconds": {}, "schemes": schemes}
    secs = res["seconds"]
    cfg = delta.load(a.region) or {}
    checks = cfg.get("ec_checks", [])
    tf = output.tidefile(a.run)
    main_q = a.run / "qual_ec.inp"
    t_q, c0 = qual_driver.qual_start(main_q)

    # 1. Our solver from DWR's inputs, every step kept.
    t = time.time()
    import h5py

    with h5py.File(tf, "r") as f:
        steps = f["hydro/data/channel flow"].shape[0] - 1
    g_h = qual_driver.grid(tf, **cell)
    inputs = driver.read(a.run / "hydro.inp")
    d = driver.drive(inputs, g_h.t0, steps, a.dsstool)
    d.run = None
    d.op.sv = operate.solver(d.net_op, d.run_op, d.specs)
    bnodes = [n for n, _ in d.run_op.stage]  # the stage boundaries' nodes, before their series go
    d.run_op.inflow = d.run_op.params = d.run_op.stage = []  # handed to the binding
    d.op.rules = operate.make_rules(d.op, operate.OurWater(d.op, d.op.sv))
    _, _, e, pts = operate.simulate(d.op, d.run_op, d.specs, 0, points=True)
    secs["solver"] = round(time.time() - t)
    print(f"solver: {secs['solver']} s, peak {peak_mb()} MB", flush=True)

    # 2. Its water for the block, the points let go.
    t = time.time()
    flows = qual_driver.flows_of(inputs)
    if [f[0] for f in flows] != d.flow_names:
        raise ValueError("the external flows are not in run.qext's order")
    pools = [p.lower() for p in d.net_op.pool_names]
    qext_pool = [pools.index(str(q[1]).lower()) if q[2] else -1 for q in flows]
    water = state.from_solver(d.net_op, d.run_op, e, pts, operate.pool_sizes(d.net_op, d.specs), qext_pool)
    del pts, e
    d.run_op.qext = None
    d.run_op.stage = [(n, []) for n in bnodes]
    g_o = qual_driver.solver_grid(d.net_op, d.run_op, qual_driver.dispersion_of(inputs), flows, gates=d.specs["gates"], **cell)
    secs["state"] = round(time.time() - t)
    res["water"] = {"records": water.records, "cells": int(g_o.net.cells), "nodes": int(g_o.net.nodes),
                    "hydro_grid_nodes": int(g_h.net.nodes)}
    print(json.dumps(res["water"]), f"peak {peak_mb()} MB", flush=True)

    # 3. The block on each water, each scheme.
    names = [c["output"] for c in checks]
    results, channel_fields = {}, {}
    waters = [("ours", water, g_o), ("hydro_flows", tf, g_h)]
    # HYDRO's flows again at other cell lengths: the scheme and the resolution seen apart (#156).
    waters += [(f"hydro_flows_{c:g}m", tf, qual_driver.grid(tf, c)) for c in a.more_cell_lengths]
    for label, water_of, g in waters:
        times = g.t0 + g.dt * np.arange(steps + 1, dtype=np.int64)
        src = qual_driver.sources(main_q, g, times, a.dsstool)
        sts = qual_driver.stations_from(main_q, g, names)
        for scheme in schemes:
            t = time.time()
            got: list = []
            rec, out, tr, check = qual_driver.run(water_of, src, g, qual_driver.record_of(g, t_q), steps, sts, c0,
                                                  scheme=scheme, fields=got, variance=a.variance)
            key = f"{label}_{scheme}"
            secs[key] = round(time.time() - t)
            results[key] = (g.t0 + rec * g.dt, out, [s[0] for s in sts], check)
            channel_fields[key] = (int(g.t0 + rec[0] * g.dt), np.array([f[0] for f in got], dtype=np.float32))
            if a.variance:  # each channel's: what the scheme and dispersion took, by DWR's number
                per = tr.channel_mixing()
                res.setdefault("variance", {})[key] = {
                    str(c): [round(float(x), 1), round(float(y), 1)]
                    for c, x, y in zip(g.channel_ids, per["scheme"], per["dispersion"])}
            del tr
            print(key, f"{secs[key]} s", {k: v for k, v in check.items()}, f"peak {peak_mb()} MB", flush=True)
    del water

    # 4. Against QUAL and the gauges, as the cycle checks EC.
    now = int(datetime.strptime(a.run.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    start = g_h.t0 + 7 * DAY
    first, n = start + STEP, int((now // STEP * STEP - start) // STEP)
    grid_t = first + STEP * np.arange(n)
    store = None
    if a.store:
        from fdmr_store import Store

        store = Store(a.store)
    tool = a.dsstool
    rows = []
    for c in checks:
        row = {"name": c["name"], "output": c["output"]}
        try:
            meas = (np.array([np.nan if v is None else v for v in delta.grid(store, c, first, n)])
                    if store else np.full(n, np.nan))
            q = np.array([np.nan if v is None else v for v in
                          output.station_series(a.run, tool, cfg["output_a"], "ec", c["output"], first, n)])
            row["qual"] = scores(q, meas)
            for key, (tt, out, nm, _) in results.items():
                j = nm.index(c["output"].upper())
                m = np.interp(grid_t, tt, out[:, j], left=np.nan, right=np.nan)
                row[key] = scores(m, meas)
                row[f"{key}_vs_qual"] = scores(m, q)
                row[f"{key}_verdict"] = verdict(row["qual"], row[key])
        except Exception as ex:  # one check's failure does not stop the rest
            row["error"] = str(ex)[:300]
        rows.append(row)
        print(json.dumps(row), flush=True)
    if store:
        store.close()
    res["checks"] = rows

    # 5. Every channel against QUAL's own output (its HDF5, 15-minute channel means) over the
    # checks' window: each channel's mean, ours less QUAL's, where QUAL's is over 200 uS/cm.
    qual_h5 = output.output_dir(a.run) / output.QUAL_EC_H5
    res["channels_against_qual"] = {key: against_qual(qual_h5, t1, ch, first, n) for key, (t1, ch) in channel_fields.items()}
    print(json.dumps(res["channels_against_qual"]), flush=True)
    del channel_fields

    # 6. The shadow's way (#120, #172): HYDRO's water to the window, our solver's in it, our block's
    # EC written as QUAL writes it (qual_driver.on_shadow), against QUAL's own over the window.
    if a.shadow_days:
        res["shadow"] = shadow_way(a, tf, main_q, qual_h5, schemes, cell)
        print(json.dumps(res["shadow"]), flush=True)
    res["mass_checks"] = {k: r[3] for k, r in results.items()}
    res["peak_mb"] = peak_mb()
    if a.json:
        a.json.write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(secs), f"peak {peak_mb()} MB")


if __name__ == "__main__":
    main()
