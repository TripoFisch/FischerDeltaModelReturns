"""The DSM2 driver (#126) checked on a finished live run: our solver run from
DWR's own inputs, with no tidefile read, against the same solver run from
HYDRO's tidefile, against HYDRO, and against the gauges.

1. **Inputs.** The driver reads the run's hydro.inp (fdmr_plugins.dsm2.driver).
   Every table it keeps is compared, row by row, with the tables HYDRO echoed
   into its tidefile, and its virtual cross-sections with HYDRO's.
2. **Network and forcing.** The driver's network, forcing and start against
   `network.read`'s from the tidefile over the whole run.
3. **Two runs of our solver** over the whole run, DWR's gates operated by
   DWR's rules on our own water from HYDRO's start: (a) tables and forcing
   from the tidefile (`network.read`, `operate.prepare`), the way the shadow
   runs; (b) from DWR's inputs through the driver. Each is compared with
   HYDRO at every channel end (fdmr_runner.shadow.overall) and with the
   other.
4. **The cycle's station checks** (dsm2.toml's flow, net-flow and, with
   --qual, EC checks), HYDRO and both runs each against the gauges over the
   cycle's own windows (from 7 days after the run's start to the cycle's
   time; net flows over the last 14 days), with the cycle's measures (mean,
   instantaneous and tidal mean absolute differences; daily net flows) and
   bias, RMSE, correlation and Kling-Gupta efficiency (ref:gupta2009).
   With --qual, DWR's QUAL runs on a tidefile from the driver's run, as the
   shadow does.

usage (on the runner, from python/):
  python ../tools/validation/solver/driver_126.py RUN_DIR --region ../regions/sf-bay-delta \
      --store /srv/fdmr-data/store/fdmr.sqlite [--qual] --json out.json
"""

from __future__ import annotations

import argparse
import sys
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import h5py
import numpy as np

# This checkout's own code first, whatever else the interpreter has installed.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))

from fdmr_plugins.dsm2 import driver, network, operate, output
from fdmr_plugins.dsm2.network import CFS
from fdmr_plugins.measures import pairs, standard

DSSTOOL = "/srv/fdmr-data/dsm2/bin/dsstool"
DAY = 86_400
STEP = 900  # s: the cycle's check grid


def scores(model, measured) -> dict:
    """The standard measures (fdmr_plugins.measures, #103: bias, RMSE,
    correlation, Kling-Gupta efficiency, ref:gupta2009, and the rest) of a
    model series against the measured, and the mean absolute difference the
    cycle and the experiments page publish."""
    s = standard(measured, model)
    o, m = pairs(measured, model)
    s["mae"] = round(float(np.abs(m - o).mean()), 3) if o.size else None
    return s


def _s(b) -> str:
    return b.decode().strip() if isinstance(b, bytes) else str(b).strip()


def table_check(inputs: driver.Inputs, tf: Path) -> dict:
    """Each table the driver keeps against HYDRO's echo of it: rows, and
    fields that differ (numbers to 1e-6 relative)."""
    out = {}
    with h5py.File(tf, "r") as f:
        for key in driver.TABLES:
            name = key.lower()
            if name not in f["hydro/input"] or key in ("ENVVAR", "SCALAR"):
                continue
            t = f["hydro/input"][name][:]
            ours = inputs.rows(key)
            bad = 0
            for a, b in zip(t, ours):
                for c in t.dtype.names:
                    x, y = a[c], b.get(c.upper(), "")
                    if isinstance(x, bytes):
                        bad += _s(x) != str(y).strip()
                    else:
                        try:
                            bad += abs(float(x) - float(y)) > 1e-6 * max(1.0, abs(float(x)))
                        except ValueError:
                            bad += 1
            out[key] = {"hydro": len(t), "driver": len(ours), "fields_differing": int(bad)}
        vx = f["hydro/geometry/virtual_xsect"][:]
    _, _, virt, _ = driver.grid(inputs)
    worst = {"width": 0.0, "area": 0.0, "wet_p": 0.0, "min_elev": 0.0}
    missing = 0
    by = {}
    for r in vx:
        by.setdefault(int(r["chan_no"]), []).append(r)
    for k, v in enumerate(virt):
        for r in by.get(k + 1, []):
            e = float(r["elevation"])
            if int(r["num_virt_sec"]) != len(v.width) or e not in v.levels:
                missing += 1
                continue
            s, j = int(r["vsecno"]) - 1, v.levels.index(e)
            for name, ours in (("width", v.width[s][j]), ("area", v.area[s][j]), ("wet_p", v.wet_p[s][j]),
                               ("min_elev", v.min_elev[s])):
                worst[name] = max(worst[name], abs(float(r[name]) - ours))
    out["virtual_xsect"] = {"rows": len(vx), "not_matched": missing, "largest_difference_ft": worst}
    return out


def network_check(net_t, run_t, d: driver.Driven) -> dict:
    """The driver's network, forcing and start against network.read's."""
    ext_t, ext_d = net_t.node_ids, d.net.node_ids
    bad, worst = 0, 0.0
    for k, (a, b) in enumerate(zip(net_t.channels, d.net.channels)):
        # Its points' sections, then its reaches' middles' (#143).
        secs_a = a[4] + (net_t.midpoints[k] if net_t.midpoints else [])
        secs_b = b[4] + (d.net.midpoints[k] if d.net.midpoints else [])
        same = ((ext_t[a[0]], ext_t[a[1]]) == (ext_d[b[0]], ext_d[b[1]]) and abs(a[2] - b[2]) < 1e-9 and a[3] == b[3]
                and len(a[4]) == len(b[4]) and len(secs_a) == len(secs_b)
                and all(len(x[0]) == len(y[0]) for x, y in zip(secs_a, secs_b)))
        if not same:
            bad += 1
            continue
        for sa, sb in zip(secs_a, secs_b):
            worst = max(worst, max(float(np.max(np.abs(np.array(x) - np.array(y)))) for x, y in zip(sa, sb)))
    pools_same = net_t.pool_names == d.net.pool_names and all(
        np.allclose(a[0][0], b[0][0]) and np.allclose(a[0][1], b[0][1]) and a[2] == b[2]
        and [(ext_t[o[0]], round(o[1], 9), round(o[2], 9), o[3]) for o in a[1]]
        == [(ext_d[o[0]], round(o[1], 9), round(o[2], 9), o[3]) for o in b[1]]
        for a, b in zip(net_t.pools, d.net.pools))

    def by_node(ids, series):
        out = {}
        for nd, s in series:
            out[ids[nd]] = out.get(ids[nd], 0) + np.asarray(s)
        return out

    ft, fd = by_node(ext_t, run_t.inflow), by_node(ext_d, d.run.inflow)
    rule_nodes = {ext_d[nd] for nd in d.op.controlled.values()}
    diffs = {k: float(np.max(np.abs(ft[k] - fd[k]))) for k in ft if k in fd}
    st = {ext_t[nd]: np.asarray(s) for nd, s in run_t.stage}
    sd = {ext_d[nd]: np.asarray(s) for nd, s in d.run.stage}
    zt = np.array(run_t.initial[0])
    it = {k: i for i, k in enumerate(ext_t)}
    zd = np.array(d.run.initial[0])
    return {
        "channels": len(d.net.channels), "channels_differing": bad, "largest_section_difference_m": worst,
        "pools_same": bool(pools_same), "gates_same": net_t.gate_names == d.net.gate_names,
        "flow_nodes": [len(ft), len(fd)],
        "largest_inflow_difference_m3s_outside_rule_set_nodes": max((v for k, v in diffs.items() if k not in rule_nodes), default=0.0),
        "inflow_difference_at_rule_set_nodes_m3s": {str(k): round(diffs.get(k, float("nan")), 3) for k in sorted(rule_nodes)},
        "stage_boundary_largest_difference_m": {str(k): float(np.max(np.abs(st[k] - sd[k]))) for k in st if k in sd},
        "start_level_largest_difference_m": float(max(abs(zd[i] - zt[it[k]]) for i, k in enumerate(ext_d) if k in it)),
    }


class Stations:
    """Our water at DWR's output stations, recorded each step (instantaneous,
    as HYDRO's 'inst flow' at its computational points), cfs."""

    def __init__(self, rows: list[tuple[str, int, float]], steps: int) -> None:
        self.rows = rows
        self.q = np.full((steps, len(rows)), np.nan)

    def __call__(self, i: int, water) -> None:
        for j, (_, ch, dist) in enumerate(self.rows):
            self.q[i, j] = water.chan_flow(ch, dist)


def output_stations(tf: Path, names: list[str]) -> list[tuple[str, int, float]]:
    with h5py.File(tf, "r") as f:
        oc = f["hydro/input/output_channel"][:]
        chans = {int(r["chan_no"]): float(r["length"]) for r in f["hydro/input/channel"][:]}
    out = []
    for r in oc:
        name = _s(r["name"])
        if name.upper() in {n.upper() for n in names} and _s(r["variable"]).lower() == "flow":
            where = _s(r["distance"]).lower()
            ch = int(r["chan_no"])
            out.append((name.upper(), ch, chans[ch] if where == "length" else float(where)))
    return out


def tidal(x: np.ndarray) -> np.ndarray:
    """A 25-hour running mean on the 15-minute grid (the cycle's tidal MAE), NaN where any value is missing."""
    w = 100
    c = np.convolve(np.nan_to_num(x), np.ones(w), "valid") / w
    bad = np.convolve(~np.isfinite(x), np.ones(w), "valid") > 0
    out = np.full(len(x), np.nan)
    out[w // 2: w // 2 + len(c)] = np.where(bad, np.nan, c)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    ap.add_argument("--region", type=Path)
    ap.add_argument("--store", type=Path)
    ap.add_argument("--dsstool", default=DSSTOOL)
    ap.add_argument("--qual", action="store_true", help="run DWR's QUAL on the driver's flows too, for the EC checks")
    ap.add_argument("--keep", action="store_true", help="write and keep the tidefile from the driver's run (driver_126/ours.h5), with or without --qual, "
                    "for tools/validation/transport/transport_124.py --tidefile")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    res: dict = {"run": a.run.name, "seconds": {}}
    secs = res["seconds"]
    tf = output.tidefile(a.run)
    with h5py.File(tf, "r") as f:
        records = f["hydro/data/channel flow"].shape[0]
    steps = records - 1

    t = time.time()
    inputs = driver.read(a.run / "hydro.inp")
    res["tables"] = table_check(inputs, tf)
    secs["tables"] = round(time.time() - t)
    print(json.dumps(res["tables"]), flush=True)

    t = time.time()
    net_t, hydro = network.read(tf, 0, steps)
    d = driver.drive(inputs, hydro.t0, steps, a.dsstool)
    secs["drive"] = round(time.time() - t)
    res["network"] = network_check(net_t, hydro, d)
    res["driver_notes"] = d.notes
    print(json.dumps(res["network"]), flush=True)

    cfg = {}
    if a.region:
        from fdmr_runner import delta

        cfg = delta.load(a.region) or {}
    out_names = [c["output"] for c in cfg.get("checks", []) if "output" in c]
    rows = output_stations(tf, out_names)

    # Memory: the whole run's forcing is held as lists, by each network; each
    # is let go once it has been used, and the results kept as 32-bit floats.
    ends_t = np.array([[c[0], c[1]] for c in net_t.channels])
    ends_d = np.array([[c[0], c[1]] for c in d.net.channels])
    d.run = None  # checked above; the operated run (d.run_op) is what runs

    # (a) the shadow's way: tables and forcing from HYDRO's tidefile.
    t = time.time()
    net_a, run_a, op_a, specs_a = operate.prepare(tf, net_t, hydro, 0, a.dsstool)
    hydro.inflow = hydro.params = hydro.stage = []
    hydro.qext = None
    op_a.sv = operate.solver(net_a, run_a, specs_a)
    run_a.inflow = run_a.params = run_a.stage = []  # handed to the binding
    operate.run_up(op_a, tf, 0)
    st_a = Stations(rows, steps)
    z_a, q_a, _ = operate.simulate(op_a, run_a, specs_a, 0, watch=st_a)
    z_a, q_a = z_a[:, ends_t].astype(np.float32), q_a.astype(np.float32)
    secs["solver_from_tidefile"] = round(time.time() - t)
    del op_a, net_a, run_a
    print(f"from the tidefile: {secs['solver_from_tidefile']} s", flush=True)

    # (b) the driver's: DWR's inputs only.
    t = time.time()
    st_b = Stations(rows, steps)
    d.op.sv = operate.solver(d.net_op, d.run_op, d.specs)
    d.run_op.inflow = d.run_op.params = d.run_op.stage = []  # handed to the binding (a tidefile reads run_op.qext)
    d.op.rules = operate.make_rules(d.op, operate.OurWater(d.op, d.op.sv))
    got = operate.simulate(d.op, d.run_op, d.specs, 0, watch=st_b, points=a.qual or a.keep)
    z_b, q_b, e_b = got[:3]
    z_b, q_b = z_b[:, ends_d].astype(np.float32), q_b.astype(np.float32)
    secs["solver_from_driver"] = round(time.time() - t)
    print(f"from the driver: {secs['solver_from_driver']} s", flush=True)

    from fdmr_runner import shadow

    res["against_hydro"] = {
        "from_tidefile": shadow.overall(net_t.channel_ids, z_a, hydro.truth_stage, q_a, hydro.truth_flow),
        "from_driver": shadow.overall(net_t.channel_ids, z_b, hydro.truth_stage, q_b, hydro.truth_flow),
    }
    res["driver_against_tidefile_run"] = shadow.overall(net_t.channel_ids, z_b, z_a, q_b, q_a)
    print(json.dumps(res["against_hydro"]), json.dumps(res["driver_against_tidefile_run"]), flush=True)

    # The station checks, each model on the cycle's 15-minute grid.
    t0, dt = hydro.t0, int(hydro.dt)
    now = int(datetime.strptime(a.run.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    first = t0 + 7 * DAY + STEP
    n = (now // STEP * STEP - (t0 + 7 * DAY)) // STEP
    k = (first + STEP * np.arange(n) - t0) // dt  # records on the grid

    def model_series(c: dict) -> dict:
        if "channel" in c:
            j = net_t.channel_ids.index(c["channel"])
            hy = output.tidefile_channel_flow(tf, c["channel"]).values
            return {"hydro": hy[k], "from_tidefile": q_a[k - 1, j].mean(axis=1), "from_driver": q_b[k - 1, j].mean(axis=1)}
        j = [r[0] for r in rows].index(c["output"].upper())
        hy = output.tidefile_output_flow(tf, c["output"]).values
        return {"hydro": hy[k], "from_tidefile": st_a.q[k - 1, j] * CFS, "from_driver": st_b.q[k - 1, j] * CFS}

    checks = []
    store = None
    if a.store:
        from fdmr_runner import delta
        from fdmr_store import Store

        store = Store(a.store)
    for c in cfg.get("checks", []):
        row = {"name": c["name"], "kind": "flow"}
        try:
            ms = model_series(c)
            meas = np.array([np.nan if v is None else v for v in delta.grid(store, c, first, n)]) if store else None
            for key, m in ms.items():
                row[key] = scores(m, meas) if meas is not None else {"mean": round(float(np.nanmean(m)), 2)}
                if meas is not None:
                    tm, to = tidal(m), tidal(meas)
                    ok = np.isfinite(tm) & np.isfinite(to)
                    row[key]["tidal_mae"] = round(float(np.abs(tm[ok] - to[ok]).mean()), 3) if ok.any() else None
        except Exception as e:  # one check's failure does not stop the rest
            row["error"] = str(e)[:300]
        checks.append(row)
        print(json.dumps(row), flush=True)

    # Net flows: daily means of Godin-filtered flow over the last 14 days, as delta.net_check.
    from fdmr_plugins.fvcom.correct import tidal_mean

    today = (now - 8 * 3600) // DAY * DAY + 8 * 3600
    for c in cfg.get("net_checks", []):
        row = {"name": c["name"], "kind": "net", "channel": c["channel"]}
        try:
            j = net_t.channel_ids.index(c["channel"])
            series = {"hydro": output.tidefile_channel_flow(tf, c["channel"]).values[1:],
                      "from_tidefile": q_a[:, j].mean(axis=1), "from_driver": q_b[:, j].mean(axis=1)}
            tq = t0 + dt * np.arange(1, steps + 1)
            per_hour = 3600 // dt
            daily = {}
            for key, s in series.items():
                qf = tidal_mean(np.asarray(s, dtype=float), float(per_hour), edges="missing")
                vals = []
                for day in range(today - 14 * DAY, today, DAY):
                    sel = (tq >= day) & (tq < day + DAY) & np.isfinite(qf)
                    vals.append(float(qf[sel].mean()) if sel.sum() >= per_hour * 18 else np.nan)
                daily[key] = np.array(vals)
            if store:
                meas = []
                for day in range(today - 14 * DAY, today, DAY):
                    vs = store.values(c["source"], c["site"], c["parameter"], day, day + DAY - 1, present=True)
                    if c.get("duration") == "D":
                        meas.append(vs[0].value if vs else np.nan)
                    else:
                        meas.append(float(np.mean([v.value for v in vs])) if len({v.t // 3600 for v in vs}) >= 18 else np.nan)
                for key, v in daily.items():
                    row[key] = scores(v, np.array(meas))
            else:
                for key, v in daily.items():
                    row[key] = {"mean": round(float(np.nanmean(v)), 2)}
        except Exception as e:
            row["error"] = str(e)[:300]
        checks.append(row)
        print(json.dumps(row), flush=True)

    ours = a.run / "driver_126" / "ours.h5"
    if a.qual or a.keep:  # the driver's flows as a tidefile, for QUAL and for transport_124.py --tidefile
        from fdmr_plugins.dsm2 import tidefile

        t = time.time()
        pts = got[3]
        rec = tidefile.from_solver(tf, d.net_op, d.run_op, e_b, pts, operate.pool_sizes(d.net_op, d.specs))
        del pts, got
        tidefile.write(tf, ours, 0, rec, "fdmr_math::saint_venant from DWR's inputs through the DSM2 driver (#126)")
        del rec
        secs["tidefile"] = round(time.time() - t)
    if a.qual and len(cfg.get("mains", [])) > 1:
        from fdmr_plugins.dsm2 import study
        from fdmr_runner import delta

        t = time.time()
        folder = ours.parent
        main = cfg["mains"][1]
        qual_dir = folder / "qual"
        study.qual_copy(a.run, qual_dir, main, [("runtime", "length", str(ours))], delta.temp_dir() / "driver_126")
        study.run(str(delta.DSM2_ROOT / "bin" / "qual"), main, qual_dir)
        secs["qual"] = round(time.time() - t)
        for c in cfg.get("ec_checks", []):
            row = {"name": c["name"], "kind": "ec"}
            try:
                meas = np.array([np.nan if v is None else v for v in delta.grid(store, c, first, n)]) if store else None
                for key, run_dir in (("hydro", a.run), ("from_driver", qual_dir)):
                    m = np.array([np.nan if v is None else v for v in
                                  output.station_series(run_dir, a.dsstool, cfg["output_a"], "ec", c["output"], first, n)])
                    row[key] = scores(m, meas) if meas is not None else {"mean": round(float(np.nanmean(m)), 2)}
            except Exception as e:
                row["error"] = str(e)[:300]
            checks.append(row)
            print(json.dumps(row), flush=True)
    if ours.exists() and not a.keep:
        ours.unlink()
    res["checks"] = checks
    res["window"] = {"start_utc": t0, "steps": steps, "step_s": dt, "checks_from": first, "checks_values": int(n),
                     "net_days_to": today}
    if a.json:
        a.json.write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(secs))


if __name__ == "__main__":
    main()
