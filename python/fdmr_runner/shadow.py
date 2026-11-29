"""Our own solver beside HYDRO in every live Delta cycle: the shadow (#120).

    python -m fdmr_runner.shadow REGION_DIR RUNS_DIR PUBLISHED_DIR

HYDRO stays the published model; switching it off is #126 (2.0). With
dsm2.toml's `[shadow] days` set, after a live cycle's DSM2 run has been
published (fdmr_runner.delta, into PUBLISHED_DIR, its run folder in
RUNS_DIR):

1. Our solver (fdmr_math::saint_venant) runs the run's last `days` days, the
   forecast included, from HYDRO's state at the window's start, with DWR's
   gates operated by DWR's own operating rules on its own water
   (fdmr_plugins.dsm2.operate; the rules are first run up to the window on
   HYDRO's water, as they carry state).
2. A tidefile is written with HYDRO's records before the window and ours in
   it (fdmr_plugins.dsm2.tidefile, keep_before), and DWR's QUAL (salinity,
   the run's own setup) runs on it in a folder of its own, `shadow/` in the
   run's folder, which goes when the run's folder is pruned.
3. Ours is compared with HYDRO's at every check the cycle makes (dsm2.toml's
   flow, EC and net-flow checks) and at every channel end, and the result
   is written to `shadow.json` in the published folder (docs/format.md).
   The cycle publishes it with the reach; check.html lays it out.

Both models are read the same way, from their own tidefiles (flows) and
QUAL's output (EC), so a difference is the models', not the reading's.

runner/schedule/cycle.sh runs this as a step of its own after the Delta's
run is published, so the published run waits on nothing here. A failure is
caught: shadow.json then says what failed, the step is recorded as failed in
the cycle's steps (and so in its problems), and the cycle carries on. A
hindcast (a run made as of a past time, folder `-asof`) is not shadowed.
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import delta

DAY = 86_400
EC_STEP = 900  # s: DWR's study writes its stations' EC every 15 minutes (output.STATION_INTERVAL)


def utc(t: int) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def _r(x: float) -> float | None:
    return round(float(x), 2) if np.isfinite(x) else None


def compare(hydro: np.ndarray, ours: np.ndarray, per_hour: float | None = None) -> dict:
    """Ours against HYDRO's over the same times: each one's mean, and the
    mean and RMS of ours less HYDRO's; with `per_hour` (a flow), also each
    one's net flow, the mean of its Godin-filtered series (ref:godin1972,
    the same filter as the cycle's net checks) where the filter's full
    window fits, and their difference. Times either lacks are left out."""
    hydro, ours = np.asarray(hydro, dtype=float), np.asarray(ours, dtype=float)
    both = np.isfinite(hydro) & np.isfinite(ours)
    if not both.any():
        return {"values": 0}
    d = ours[both] - hydro[both]
    out = {"values": int(both.sum()), "hydro_mean": _r(hydro[both].mean()), "ours_mean": _r(ours[both].mean()),
           "mean_difference": _r(d.mean()), "rms_difference": _r(np.sqrt(np.mean(d * d)))}
    if per_hour:
        from fdmr_plugins.fvcom.correct import tidal_mean

        hn = tidal_mean(np.where(both, hydro, np.nan), per_hour, edges="missing")
        on = tidal_mean(np.where(both, ours, np.nan), per_hour, edges="missing")
        net = np.isfinite(hn) & np.isfinite(on)
        if net.any():
            out.update({"hydro_net": _r(hn[net].mean()), "ours_net": _r(on[net].mean()),
                        "net_difference": _r((on[net] - hn[net]).mean())})
    return out


def overall(channel_ids: list, level_ours: np.ndarray, level_hydro: np.ndarray,
            flow_ours: np.ndarray, flow_hydro: np.ndarray) -> dict:
    """Every channel end over the window, (steps, channels, 2) each: the RMS
    difference of the level (m) and of the flow, the flow's as a share of
    HYDRO's tidal spread there (its standard deviation, at least 1 m3/s), as
    tools/validation/solver/match_dsm2.py measures them; each as its median,
    90th percentile and largest over the channel ends, with the channel
    (DWR's number) of the largest."""
    rms_z = np.sqrt(np.mean((level_ours - level_hydro) ** 2, axis=0))
    rms_q = np.sqrt(np.mean((flow_ours - flow_hydro) ** 2, axis=0))
    rel = rms_q / np.maximum(np.std(flow_hydro, axis=0), 1.0)

    def spread(x: np.ndarray) -> dict:
        return {"median": round(float(np.median(x)), 4), "p90": round(float(np.percentile(x, 90)), 4),
                "max": round(float(x.max()), 4), "max_channel": int(channel_ids[int(np.argmax(x.max(axis=1)))])}

    return {"channel_ends": 2 * len(channel_ids), "level_rms_m": spread(rms_z), "flow_rms_over_tidal_spread": spread(rel)}


def checks(cfg: dict, hydro_tf: Path, ours_tf: Path, hydro_run: Path, ours_qual: Path | None,
           first: int, steps: int, start: int, dt: int, tool: str) -> list[dict]:
    """Every check the cycle makes (delta.check, delta.net_check), ours
    against HYDRO's over the window from `start` (UTC, the tidefiles'
    record `first`) for `steps` records of `dt` s: flows (m3/s) from each
    tidefile's records after the window's start; EC (uS/cm) from each QUAL
    run's station output, every 15 minutes over the same time. One check's
    failure is recorded with it, and the rest go on."""
    from fdmr_plugins.dsm2 import output

    win = slice(first + 1, first + 1 + steps)

    def flow(tf: Path, c: dict) -> np.ndarray:
        s = output.tidefile_channel_flow(tf, c["channel"]) if "channel" in c else output.tidefile_output_flow(tf, c["output"])
        if s is None:
            raise ValueError(f"{c.get('channel', c.get('output'))} is not in {tf.name}")
        return s.values[win]

    def ec(run: Path, c: dict) -> np.ndarray:
        v = output.station_series(run, tool, cfg["output_a"], "ec", c["output"], start + EC_STEP, steps * dt // EC_STEP)
        return np.array([np.nan if x is None else x for x in v])

    todo = [(c, "flow") for c in cfg.get("checks", [])] + [(c, "net") for c in cfg.get("net_checks", [])]
    todo += [(c, "ec") for c in cfg.get("ec_checks", [])] if ours_qual is not None else []
    rows = []
    for c, kind in todo:
        row = {"kind": kind, "name": c["name"], "at": f"channel {c['channel']}" if "channel" in c else c["output"],
               "unit": "uS/cm" if kind == "ec" else "m3/s"}
        try:
            if kind == "ec":
                row.update(compare(ec(hydro_run, c), ec(ours_qual, c)))
            else:
                row.update(compare(flow(hydro_tf, c), flow(ours_tf, c), 3600 / dt))
        except Exception as e:  # one check's failure does not stop the rest
            row["error"] = str(e)[:300]
        rows.append(row)
    return rows


def peak_mb() -> int:
    """The most memory this process has held (Linux: ru_maxrss, in
    kilobytes). QUAL's own is not counted apart: a program started from a
    process is charged at first with that process's memory, so its peak
    would read as this one's (the cycle's step records the step's whole,
    fdmr_runner.stepstat)."""
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)


def run(cfg: dict, run_dir: Path, days: float) -> dict:
    """The shadow over a finished run's last `days` days (the module's
    steps 1 to 3, less writing shadow.json). Raises on failure."""
    import h5py

    from fdmr_plugins.dsm2 import network, operate, output, study, tidefile
    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

    tf = output.tidefile(run_dir)
    with h5py.File(tf, "r") as h:
        d = h["hydro/data/channel flow"]
        t0, dt, records = tidefile_start(d.attrs["start_time"][0]), int(interval_s(d.attrs["interval"][0])), d.shape[0]
    steps = int(days * DAY) // dt
    first = records - 1 - steps
    if first < 1:
        raise ValueError(f"the run ({(records - 1) * dt / DAY:g} days) is not longer than the shadow's {days:g} days")
    start = t0 + first * dt
    secs: dict = {}
    res: dict = {"window": {"start": utc(start), "end": utc(start + steps * dt), "days": days, "step_s": dt}, "seconds": secs}
    tool = str(delta.DSM2_ROOT / "bin" / "dsstool")

    t = time.time()
    net, hydro = network.read(tf, first, steps)
    net_op, run_op, op, specs = operate.prepare(tf, net, hydro, first, tool)
    op.sv = operate.solver(net_op, run_op, specs)
    operate.run_up(op, tf, first)
    secs["rules_to_window"] = round(time.time() - t)
    res["network"] = {"nodes": net.nodes, "channels": len(net.channels), "pools": len(net.pools),
                      "gates": len(specs["gates"]) + len(specs["pool_gates"]), "rules": len(op.rules.rules)}

    t = time.time()
    z, q, e, pts = operate.simulate(op, run_op, specs, first, points=True)
    secs["solver"] = round(time.time() - t)
    ends = np.array([[c[0], c[1]] for c in net.channels])
    res["overall"] = overall(net.channel_ids, z[:, ends], hydro.truth_stage, q, hydro.truth_flow)
    del z, q

    t = time.time()
    folder = run_dir / "shadow"
    ours = folder / "ours.h5"
    rec = tidefile.from_solver(tf, net_op, run_op, e, pts, operate.pool_sizes(net_op, specs))
    del pts, e
    tidefile.write(tf, ours, first, rec, f"HYDRO ({tf.name}) to {utc(start)}, then fdmr_math::saint_venant with DWR's "
                   "gates operated by its rules (fdmr_runner.shadow, #120)", keep_before=True)
    del rec
    secs["tidefile"] = round(time.time() - t)

    qual_dir = None
    if len(cfg.get("mains", [])) > 1:  # the run's salinity QUAL, on our tidefile
        t = time.time()
        main = cfg["mains"][1]
        qual_dir = folder / "qual"
        study.qual_copy(run_dir, qual_dir, main, [("runtime", "length", str(ours))], delta.temp_dir() / "shadow")
        study.run(str(delta.DSM2_ROOT / "bin" / "qual"), main, qual_dir)
        secs["qual"] = round(time.time() - t)

    t = time.time()
    res["checks"] = checks(cfg, tf, ours, run_dir, qual_dir, first, steps, start, dt, tool)
    secs["compare"] = round(time.time() - t)
    ours.unlink()  # 1.5 GB that nothing else reads; QUAL's output stays with the run's folder
    return res


def write(path: Path, result: dict) -> None:
    """shadow.json, whole or not at all: a reader never sees half of it."""
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        json.dump(result, f, separators=(",", ":"), allow_nan=False)
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("runs", type=Path, help="the Delta's run folders (fdmr_runner.delta's WORK_DIR)")
    ap.add_argument("published", type=Path, help="the published run to shadow: its folder, or the `latest` link")
    a = ap.parse_args(argv)
    cfg = delta.load(a.region) or {}
    days = cfg.get("shadow", {}).get("days")
    if not days:
        print("no [shadow] days in dsm2.toml: no shadow")
        return 0
    pub = a.published.resolve()
    out = pub / "shadow.json"
    if out.exists():  # already shadowed: a cycle whose own DSM2 run failed, leaving the last one latest
        print(f"{pub.name} is already shadowed")
        return 0
    reach = json.loads((pub / "reach.json").read_text(encoding="utf-8"))
    name = reach["flow_source"].removeprefix("dsm2 run ")
    if name.endswith("-asof"):
        print(f"{name} is a hindcast: no shadow")
        return 0
    from fdmr_plugins.dsm2 import ours

    if ours.made_by(a.runs / name) == "ours":  # our solver made the published flows (#126): no HYDRO to shadow
        print(f"{name}'s flows are our own solver's: no shadow")
        return 0
    t = time.time()
    result: dict = {"reach": reach["id"], "run": name, "days": days, "ok": False}
    try:
        result.update(run(cfg, a.runs / name, days))
        result["ok"] = True
    except Exception as e:  # recorded, never raised: the cycle publishes as it would without the shadow
        traceback.print_exc()
        result["error"] = f"{type(e).__name__}: {e}"[:500]
    result.setdefault("seconds", {})["total"] = round(time.time() - t)
    result["peak_mb"] = peak_mb()
    write(out, result)
    print(f"shadow {'done' if result['ok'] else 'FAILED'} in {result['seconds']['total']} s, "
          f"peak {result['peak_mb']} MB: {out}", flush=True)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
