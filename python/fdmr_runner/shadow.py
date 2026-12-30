"""Our own solver beside HYDRO, the DSM2 driver's shadow (#120, #180).

    python -m fdmr_runner.shadow REGION_DIR RUNS_DIR PUBLISHED_DIR [--versions DIR] [--store FILE]

HYDRO stays the default published model while the reach's `flows` (region.toml,
fdmr_runner.drivers.flows; #126, #180) is "external". This is the DSM2
driver's shadow (fdmr_runner.drivers.SHADOWS): a driver of another external
model adds its own there, and the cycle runs it the same way. With
dsm2.toml's `[shadow] days` set, after a live cycle's DSM2 run has been
published (fdmr_runner.delta, into PUBLISHED_DIR, its run folder in
RUNS_DIR):

1. Our solver (fdmr_math::saint_venant) runs the run's last `days` days, the
   forecast included, from HYDRO's state at the window's start, with DWR's
   gates operated by DWR's own operating rules on its own water
   (fdmr_plugins.dsm2.operate; the rules are first run up to the window on
   HYDRO's water, as they carry state).
2. Our transport block warms on HYDRO before the window, transfers its
   state by identity to the solver's expanded grid, and carries EC on our
   own water, including the region's carried rivers and flooded ground.
3. Ours is compared with HYDRO at the cycle's flow, EC and net-flow checks
   and at every common channel end. Transport mass checks and initialization
   assumptions are recorded in shadow.json.
4. With `[shadow] version` and `--versions DIR`, publish our own water and
   EC directly, including flooded-cell geometry, over the intersection of
   the solver window and reference publication. No QUAL run or tidefile is
   used to publish this version, and no pre-window HYDRO fields are spliced in.

fdmr_runner.cycle runs this as a step of its own after the reach's
run is published, so the published run waits on nothing here. A failure is
caught: shadow.json then says what failed, the step is recorded as failed in
the cycle's steps (and so in its problems), and the cycle carries on. A
hindcast (a run made as of a past time, folder `-asof`) is not shadowed.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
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


def checks(cfg: dict, hydro_tf: Path, hydro_run: Path, result, points,
           first: int, steps: int, tool: str) -> list[dict]:
    """Compare common stations at matching times; channel flows are step means,
    named flow outputs are instantaneous computational-point interpolations."""
    import h5py
    from fdmr_plugins.dsm2 import output
    from fdmr_plugins.dsm2.network import FT, _s

    g, water = result.grid, result.water
    win = slice(first + 1, first + 1 + steps)

    def flow(c):
        if "channel" in c:
            old = output.tidefile_channel_flow(hydro_tf, c["channel"])
            own = water.flow[1:, g.channel_ids.index(c["channel"]), :].mean(axis=1)
        else:
            old = output.tidefile_output_flow(hydro_tf, c["output"])
            with h5py.File(hydro_tf, "r") as h:
                row = next(r for r in h["hydro/input/output_channel"][:]
                           if _s(r["name"]).upper() == c["output"].upper() and _s(r["variable"]).lower() == "flow")
            k = g.channel_ids.index(int(row["chan_no"]))
            where = _s(row["distance"]).lower()
            distance = g.lengths_ft[k] if where == "length" else float(where)
            q = points.q[k][1:]
            x = np.linspace(0, g.lengths_ft[k] * FT, q.shape[1])
            j = min(max(int(np.searchsorted(x, distance * FT, side="right")) - 1, 0), len(x) - 2)
            w = np.clip((distance * FT - x[j]) / (x[j + 1] - x[j]), 0, 1)
            own = (1 - w) * q[:, j] + w * q[:, j + 1]
        if old is None:
            raise ValueError(f"{c.get('channel', c.get('output'))} is not in {hydro_tf.name}")
        return compare(old.values[win], own, 3600 / water.dt)

    rows = []
    todo = [(c, "flow") for c in cfg.get("checks", [])] + [(c, "net") for c in cfg.get("net_checks", [])]
    todo += [(c, "ec") for c in cfg.get("ec_checks", [])]
    for c, kind in todo:
        row = {"kind": kind, "name": c["name"], "at": f"channel {c['channel']}" if "channel" in c else c["output"],
               "unit": "uS/cm" if kind == "ec" else "m3/s"}
        try:
            if kind == "ec":
                k = [s[0].upper() for s in result.stations].index(c["output"].upper())
                keep = np.asarray(result.times) % EC_STEP == 0
                ts = result.times[keep]
                if len(ts) < 2 or not np.all(np.diff(ts) == EC_STEP):
                    raise ValueError("EC checks need evenly sampled 15-minute transport output")
                values = output.station_series(hydro_run, tool, cfg["output_a"], "ec", c["output"],
                                               int(ts[0]), len(ts))
                old = np.array([np.nan if x is None else x for x in values])
                row.update(compare(old, result.station_ec[keep, k]))
            else:
                row.update(flow(c))
        except Exception as e:
            row["error"] = str(e)[:300]
        rows.append(row)
    return rows


def expand(net, run, op, region_dir: Path, on, *, native_inflow: str | None = None) -> tuple:
    """Add region water before constructing the solver; move operated flows too."""
    from fdmr_plugins import tidal_network
    from fdmr_plugins.flooded import ground
    from . import river_channels

    rivers, blocks = river_channels.load(region_dir), ground.load(region_dir, on=on)
    notes = []
    if native_inflow:
        rivers = [river for river in rivers if river["reach"] != native_inflow]
        notes.append(f"{native_inflow}: kept the original DSM2 boundary inflow after a dry carried channel")
    for river in rivers:
        old = net.node_ids.index(river["node"])
        notes.extend(tidal_network.add_river(net, run, river))
        head = net.node_ids.index(("river", river["reach"]))
        op.controlled = {name: head if node == old else node for name, node in op.controlled.items()}
    for name, block in blocks:
        notes.extend(tidal_network.add_ground(net, run, block, name))
    op.sections = net.channels
    return rivers, blocks, notes


def peak_mb() -> int:
    """The most memory this process has held (Linux: ru_maxrss, in
    kilobytes). QUAL's own is not counted apart: a program started from a
    process is charged at first with that process's memory, so its peak
    would read as this one's (the cycle's step records the step's whole,
    fdmr_runner.stepstat)."""
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)


class DryCarriedRiver(ValueError):
    def __init__(self, reach: str, error: str):
        self.reach = reach
        super().__init__(error)


def _dry_river(error, ids, allowed):
    match = re.fullmatch(r"step \d+: channel (\d+) ran dry at point \d+", str(error))
    if match and (channel := int(match[1])) < len(ids):
        key = ids[channel]
        if isinstance(key, tuple) and len(key) >= 2 and key[0] == "river" and key[1] in allowed:
            return key[1]
    return None


def salt_inputs(store, stations, issue: int, captured: int) -> dict:
    """Freeze only readings measured by issue and available before the solve."""
    from fdmr_plugins.transport.salt_restart import WINDOW, lag_seconds

    readings = {}
    for st in stations:
        lag = lag_seconds(st)
        end = issue - lag
        available = min(issue, captured) if lag else captured
        for meter in [st, *st.get("confirm", [])]:
            site = meter["site"]
            if site in readings:
                raise ValueError("duplicate conductivity input")
            rows = store.snapshot_values(meter["source"], site, "specific_conductance",
                                         end - WINDOW + 1, min(end, captured) + 1, available)
            readings[site] = [(t, v) for t, v, _, _ in rows]
    return dict(issue=issue, captured_at=captured, stations=stations, readings=readings)


def run(cfg: dict, run_dir: Path, days: float, then=None, *, region_dir: Path | None = None,
        native_inflow: str | None = None, salt_start=None, quality_issue=None) -> dict:
    """Solve water and EC on the expanded grid. Optional `then(result, net,
    rivers, ground)` publishes it; publication failure preserves diagnostics."""
    import h5py

    from fdmr_plugins.dsm2 import network, operate, output, shadow_transport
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
    # prepare shares lists with the reference network: expansion must not change
    # its channel order/count used for the common-domain comparison.
    net_op, run_op = copy.deepcopy((net_op, run_op))
    rivers, blocks, notes = expand(net_op, run_op, op, region_dir, datetime.fromtimestamp(start, timezone.utc).date(),
                                  native_inflow=native_inflow) \
        if region_dir is not None else ([], [], [])
    op.sections = net_op.channels
    res["initialization"] = notes
    op.sv = operate.solver(net_op, run_op, specs)
    operate.run_up(op, tf, first)
    secs["rules_to_window"] = round(time.time() - t)
    res["network"] = {"nodes": net_op.nodes, "channels": len(net_op.channels), "pools": len(net_op.pools),
                      "flooded": len(net_op.flooded),
                      "gates": len(specs["gates"]) + len(specs["pool_gates"]), "rules": len(op.rules.rules)}

    t = time.time()
    try:
        z, q, e, pts = operate.simulate(op, run_op, specs, first, points=True)
    except ValueError as exc:
        failed = _dry_river(exc, net_op.channel_ids, cfg.get("shadow", {}).get("retry_native_inflow", []))
        if failed and not native_inflow:
            raise DryCarriedRiver(failed, str(exc)) from exc
        raise
    secs["solver"] = round(time.time() - t)
    ends = np.array([[c[0], c[1]] for c in net.channels])
    res["overall"] = overall(net.channel_ids, z[:, ends], hydro.truth_stage, q[:, :len(net.channels)], hydro.truth_flow)
    del z, q

    t = time.time()
    if len(cfg.get("mains", [])) < 2:
        raise ValueError("our transport needs the run's QUAL input main for its source concentrations")
    result = shadow_transport.solve(tf, first, net_op, run_op, e, pts, operate.pool_sizes(net_op, specs),
                                    run_dir / cfg["mains"][1], tool, rivers=rivers, gates=specs["gates"], step=EC_STEP,
                                    salt_start=salt_start)
    secs["transport"] = round(time.time() - t)
    res["transport"] = result.checks
    del e
    t = time.time()
    res["checks"] = checks(cfg, tf, run_dir, result, pts, first, steps, tool)
    secs["compare"] = round(time.time() - t)
    if quality_issue is not None:
        from fdmr_plugins.dsm2 import operated_quality

        t = time.time()
        try:
            result.quality = operated_quality.calculate(cfg, run_dir / operated_quality.INPUT, quality_issue,
                                                        result, net_op.channels, pts.z)
        except (KeyError, OSError, TypeError, ValueError, FloatingPointError) as error:
            result.checks["operated_quality"] = {"unavailable": str(error)[:180]}
        secs["operated_quality"] = round(time.time() - t)
    del pts
    if then is not None:
        t = time.time()
        try:
            res["published"] = str(then(result, net_op, rivers, blocks))
        except Exception as e:
            traceback.print_exc()
            res["publish_error"] = f"{type(e).__name__}: {e}"[:500]
        secs["publish"] = round(time.time() - t)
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
    ap.add_argument("--store", type=Path, help="current observations for the configured conductivity restart")
    ap.add_argument("--versions", type=Path, help="publish ours as the model version dsm2.toml's [shadow] `version` "
                    "names, into <this folder>/<version> (#172)")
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
    version = cfg["shadow"].get("version") if a.versions else None
    if version:
        result["version"] = version

    def as_version(transport, net, rivers, ground) -> Path:
        from .solver_publish import publish

        options = {"native_inflow": result["native_inflow"]} if "native_inflow" in result else {}
        return publish(cfg, a.region, a.runs / name, pub, transport, net, rivers, ground, a.versions / version, **options)

    try:
        callback = as_version if version else None
        run_options = {"region_dir": a.region}
        if version and cfg["shadow"].get("transport_quality"):
            run_options["quality_issue"] = int(datetime.fromisoformat(reach["now"]).timestamp())
        if stations := cfg["shadow"].get("salt_start"):
            from contextlib import closing
            from fdmr_store import Store

            if not a.store or not a.store.is_file():
                raise ValueError("a configured salt restart needs the observation store")
            issue = int(datetime.fromisoformat(reach["now"]).timestamp())
            with closing(Store(a.store)) as store:
                run_options["salt_start"] = salt_inputs(store, stations, issue, int(time.time()))
            if split := cfg["shadow"].get("salt_split"):
                run_options["salt_start"]["split"] = split
            if approach := cfg["shadow"].get("salt_approach"):
                run_options["salt_start"]["approach"] = approach
        try:
            result.update(run(cfg, a.runs / name, days, callback, **run_options))
        except DryCarriedRiver as exc:
            result.update(native_inflow=exc.reach, expanded_run_error=str(exc))
            print(f"shadow: {exc}. Restarting with the original boundary for {exc.reach}", flush=True)
        if "native_inflow" in result:
            # Restart from the original input, gates and inventory for the full
            # window. Never reuse the failed state or splice two solutions.
            result.update(run(cfg, a.runs / name, days, callback, native_inflow=result["native_inflow"], **run_options))
        result["ok"] = True
    except Exception as e:  # recorded, never raised: the cycle publishes as it would without the shadow
        traceback.print_exc()
        result["error"] = f"{type(e).__name__}: {e}"[:500]
    result.setdefault("seconds", {})["total"] = round(time.time() - t)
    result["peak_mb"] = peak_mb()
    write(out, result)
    print(f"shadow {'done' if result['ok'] else 'FAILED'} in {result['seconds']['total']} s, "
          f"peak {result['peak_mb']} MB: {out}", flush=True)
    return 0 if result["ok"] and "publish_error" not in result else 1


if __name__ == "__main__":
    sys.exit(main())
