"""Paired free/assimilated transport forecasts at a run's actual forecast origin.

python tools/validation/assimilation/forecast_origin.py REGION RUN STORE OUTPUT
    [--hydraulics own --solver-days 21]

The run must already contain the intended archived forecast forcing. This
script does not fetch inputs, alter the run or enable production assimilation.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import time

import h5py
import numpy as np

from fdmr_plugins.dsm2 import output, qual_driver
from fdmr_plugins.transport import CELL_LENGTH
from fdmr_plugins.transport.assimilate import Assimilation, snapshot
from fdmr_runner import assimilation as a, delta
from fdmr_store import Value


class Readings:
    def __init__(self, db):
        self.db = db

    def values(self, source, site, parameter, start, end):
        return [Value(*row) for row in self.db.execute(
            "SELECT o.t,o.value,o.qualifier FROM obs o JOIN series s ON s.id=o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? ORDER BY o.t",
            (source, site, parameter, start, end))]


def array_digest(values):
    """Shape and canonical little-endian values, without a whole-water temporary."""
    values = np.asarray(values)
    h = hashlib.sha256(str(values.shape).encode())
    for row in range(0, len(values), 256):
        h.update(np.asarray(values[row:row + 256], dtype="<f8").tobytes())
    return h.hexdigest()


def state_digest(tr):
    fields = {name: array_digest(getattr(tr, name)) for name in
              ("v", "c", "vp", "cp", "cn", "mix_scheme", "mix_dispersion", "mix_junction")}
    for name in ("vb", "cb"):
        fields[name] = [array_digest(x) for x in getattr(tr, name)]
    fields.update({name: getattr(tr, name) for name in ("inn", "out", "added", "substeps", "scheme", "variance")})
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def file_digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def utc_stamp(text):
    """Parse an explicitly zoned, whole-second UTC experiment boundary."""
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None or value.utcoffset().total_seconds() != 0 or value.microsecond:
        raise ValueError("experiment times must be whole-second UTC timestamps")
    return int(value.timestamp())


def own_window(t0, dt, records, days, origin, *, end=None, warmup_days=None):
    """Select exact archived records; never move an issue time into its future."""
    if not math.isfinite(days) or days <= 0:
        raise ValueError("solver days must be positive and finite")
    if (end is None) != (warmup_days is None):
        raise ValueError("an explicit window needs both end and warmup days")
    if end is None:
        last = records - 1
        first = last - int(days * a.DAY) // dt
    else:
        if not math.isfinite(warmup_days) or warmup_days <= 0:
            raise ValueError("warmup days must be positive and finite")
        start = origin - warmup_days * a.DAY
        if any((t - t0) % dt for t in (start, origin, end)):
            raise ValueError("explicit start, origin and end must be exact water records")
        first, last = int((start - t0) // dt), int((end - t0) // dt)
    if first < 1 or last >= records or not t0 + first * dt < origin < t0 + last * dt:
        raise ValueError("own solver window must bracket origin inside the archived run")
    if (origin - t0) % dt:
        raise ValueError("forecast origin must be an exact water record")
    return first, last - first


def observation_coverage(points, values, grid, origin, last, window_h):
    """Coverage at the exact quarter-hour scoring times, including empty stations."""
    times = grid.t0 + grid.dt * np.arange(last + 1, dtype=np.int64)
    quarter = times % a.STEP == 0
    analysis = quarter & (times > origin - window_h * 3600) & (times <= origin)
    future = quarter & (times > origin)
    result = {}
    for j, point in enumerate(points):
        finite = np.isfinite(values[:, j])
        days = []
        for d in range(14):
            sel = future & (times > origin + d * a.DAY) & (times <= origin + (d + 1) * a.DAY)
            days.append({"lead_day": d, "available_samples": int(sel.sum()),
                         "finite_samples": int((sel & finite).sum()), "expected_full_day_samples": 96})
        result[point[0]] = {"analysis_window_samples": int(analysis.sum()),
                            "analysis_window_finite": int((analysis & finite).sum()),
                            "verification_samples": int(future.sum()),
                            "verification_finite": int((future & finite).sum()), "days": days}
    return result


def budget_metadata(*, t0, dt, first, last):
    """Units and exact inventory endpoints; fluxes span (begin, end]."""
    return {"quantity": "EC * water volume", "units": "uS/cm*m3",
            "interval": {"begin_record": int(first), "end_record": int(last),
                         "begin_time": int(t0 + first * dt), "end_time": int(t0 + last * dt),
                         "time_units": "unix_seconds_utc", "record_zero_time": int(t0), "step_s": dt,
                         "flux_interval": "(begin,end]"}}


def budget(check, *, t0, dt, first, last):
    """Retain the complete EC-volume budget; zero throughput has no normalized residual."""
    scale = max(abs(check["mass_start"]), abs(check["mass_end"]), 1.)
    throughput = abs(check["in"]) + abs(check["out"])
    return {**check, **budget_metadata(t0=t0, dt=dt, first=first, last=last),
            "normalized_residual_units": "1", "unaccounted_over_mass": check["unaccounted"] / scale,
            "unaccounted_over_throughput": check["unaccounted"] / throughput if throughput else None}


def paired(water, src, grid, first, last, initial, origin, settings, given, held, analysis_obs, verification):
    """Two transport continuations on identical water; only the analysis differs."""
    issue = qual_driver.record_of(grid, origin)
    if grid.t0 + issue * grid.dt != origin or not first < issue < last:
        raise ValueError("forecast origin must be an exact interior water record")
    if a.STEP % grid.dt or (grid.t0 + first * grid.dt) % a.STEP:
        raise ValueError("paired scoring needs exact UTC quarter-hour samples")
    every, window = a.STEP // grid.dt, int(settings["window_h"] * 3600) // grid.dt
    every = int(every)
    branch = first + ((issue - window - every - first) // every) * every
    if branch < first:
        raise ValueError("insufficient spin-up before analysis window")
    # Defense in depth: observed(through=origin) also excludes actual future timestamps
    # before rounding. This mask protects callers supplying arrays directly.
    analysis_obs = np.array(analysis_obs, copy=True)
    analysis_obs[issue + 1:] = np.nan
    snapshots = {first: snapshot(initial)} if branch == first else {}
    def keep(r, tr, *_):
        if r == branch:
            snapshots[r] = snapshot(tr)
    points = given + held
    initial_hash = state_digest(initial)
    print("Running free transport on the selected archived water", flush=True)
    rec, free, free_final, free_check = qual_driver.run(water, src, grid, first, last, points,
                                                       every=every, tally=keep, start=snapshot(initial))
    saved = snapshots[branch]
    branch_hash = state_digest(saved)
    analysis = Assimilation(grid.net, given, analysis_obs, [issue], window, settings["length_m"],
        settings["error_ratio"], settings["space"], settings["min_share"], np.log(settings["max_factor"]),
        base=settings["base"])
    print("Running the paired analysis branch", flush=True)
    rb, corrected, analysis_final, check = qual_driver.run(water, src, grid, branch, last, points,
        every=every, start=snapshot(saved), assimilate=analysis)
    if state_digest(saved) != branch_hash or state_digest(initial) != initial_hash:
        raise ValueError("advancing a branch changed a saved initial state")
    indices = np.searchsorted(rec, rb)
    if np.any(indices >= len(rec)) or not np.array_equal(rec[indices], rb):
        raise ValueError("free and analysis outputs are not on identical target records")
    before = rb < issue
    if not before.any() or not np.array_equal(free[indices[before]], corrected[before]):
        raise ValueError("paired branches differ before their analysis")
    dates = grid.t0 + rb * grid.dt
    scores = []
    end = int(grid.t0 + last * grid.dt)
    for j, point in enumerate(points):
        rows = a.daily_errors(dates, corrected[:, j], free[indices, j], verification[rb, j], origin, 14,
                              settings["min_share"])
        for row in rows:
            lo, hi = origin + row["lead_day"] * a.DAY, origin + (row["lead_day"] + 1) * a.DAY
            valid = ((dates > lo) & (dates <= hi) & np.isfinite(verification[rb, j])
                     & np.isfinite(corrected[:, j]) & np.isfinite(free[indices, j]))
            scores.append({"gauge": point[0], "group": "given" if j < len(given) else "held_out", **row,
                           "samples": int(valid.sum()), "available_hours": max(0., (min(hi, end) - lo) / 3600),
                           "full_day": end >= hi})
    station_scores = {}
    for name, *_ in held:
        rows = [r for r in scores if r["group"] == "held_out" and r["gauge"] == name]
        if rows:
            station_scores[name] = {"days": len(rows),
                "free_mae": float(np.mean([abs(r["free"] - r["measured"]) for r in rows])),
                "assimilated_mae": float(np.mean([abs(r["assimilated"] - r["measured"]) for r in rows])),
                "full_days": sum(r["full_day"] for r in rows),
                "partial_days": [{"lead_day": r["lead_day"], "available_hours": r["available_hours"]}
                                 for r in rows if not r["full_day"]]}
    by_day = a.summarise([r for r in scores if r["group"] == "held_out"], 14)
    for row in by_day:
        hours = min(24., max(0., (end - origin - row["lead_day"] * a.DAY) / 3600))
        row.update({"available_hours": hours, "full_day": hours == 24.})
    return {"analysis": analysis.log,
        "free_mass_check": budget(free_check, t0=grid.t0, dt=grid.dt, first=first, last=last),
        "analysis_mass_check": budget(check, t0=grid.t0, dt=grid.dt, first=branch, last=last),
        "pairing": {"initial_state_sha256": initial_hash, "branch_state_sha256": branch_hash,
                    "free_final_state_sha256": state_digest(free_final),
                    "analysis_final_state_sha256": state_digest(analysis_final),
                    "branch_record": int(branch), "branch_time": int(grid.t0 + branch * grid.dt),
                    "identical_before_analysis": True, "compared_pre_analysis_samples": int(before.sum()),
                    "analysis_observation_cutoff": origin},
        "prediction_sha256": {"records": array_digest(rb), "free": array_digest(free[indices]),
                              "assimilated": array_digest(corrected)},
        "rows": scores, "held_out_by_day": by_day,
        "held_out_by_station": station_scores}


def own_water(region, run_dir, main, days, origin, *, end=None, warmup_days=None, dsstool=None):
    """Use the production shadow's expansion, operations and conservative restart."""
    from fdmr_plugins.dsm2 import network, operate, shadow_transport
    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
    from fdmr_runner.shadow import expand

    tf = output.tidefile(run_dir)
    with h5py.File(tf, "r") as h:
        flow = h["hydro/data/channel flow"]
        t0 = tidefile_start(flow.attrs["start_time"][0])
        dt, records = int(interval_s(flow.attrs["interval"][0])), flow.shape[0]
    first, steps = own_window(t0, dt, records, days, origin, end=end, warmup_days=warmup_days)
    start = t0 + first * dt
    tool = str(dsstool or delta.DSM2_ROOT / "bin/dsstool")
    timing = {}
    tick = time.monotonic()
    print("Preparing expanded solver and operating rules", flush=True)
    net, hydro = network.read(tf, first, steps)
    net, run, op, specs = operate.prepare(tf, net, hydro, first, tool)
    net, run = copy.deepcopy((net, run))
    del hydro
    rivers, blocks, notes = expand(net, run, op, region, datetime.fromtimestamp(start, timezone.utc).date())
    op.sv = operate.solver(net, run, specs)
    operate.run_up(op, tf, first)
    timing["rules_to_window"] = time.monotonic() - tick
    tick = time.monotonic()
    print("Advancing expanded own hydraulics", flush=True)
    z, q, e, points = operate.simulate(op, run, specs, first, points=True)
    del z, q
    timing["solver"] = time.monotonic() - tick
    tick = time.monotonic()
    print("Warming EC and conservatively transferring to own water", flush=True)
    ready = shadow_transport.prepare(tf, first, net, run, e, points, operate.pool_sizes(net, specs), main, tool,
                                     rivers=rivers, gates=specs["gates"])
    timing["transport_prepare"] = time.monotonic() - tick
    wet = [{"block": name, "cells": int(v.shape[1]),
            "cells_ever_wet": int(np.count_nonzero(np.any(v > 0, axis=0))),
            "maximum_total_water_m3": float(np.max(np.sum(v, axis=1)))}
           for (name, _), v in zip(blocks, ready.water.basin_volume)]
    meta = {"window_start": start, "window_end": start + steps * dt,
            "days": steps * dt / a.DAY, "own_water_warmup_hours": (origin - start) / 3600,
            "seconds": timing, "initialization": notes, "ground_wetness": wet,
            "ground_wetness_source": "Simulated own-water cell volumes, not observed inundation",
            "network": {"nodes": net.nodes, "channels": len(net.channels), "pools": len(net.pools),
                        "carried_rivers": [r["reach"] for r in rivers], "ground": [name for name, _ in blocks],
                        "basin_cells": [b.cells for b in ready.grid.net.basins]},
            "transport": {
                "warmup": budget(ready.checks["warmup"], t0=t0, dt=dt,
                                 first=(qual_driver.qual_start(main)[0] - t0) // dt, last=first),
                "transfer": {**ready.checks["transfer"],
                             **budget_metadata(t0=run.t0, dt=run.dt, first=0, last=0)}}}
    return ready.water, ready.sources, ready.grid, 0, run.steps, ready.initial, meta


def run(region, run_dir, store_path, hydraulics="dsm2", solver_days=21, *, origin=None, end=None,
        warmup_days=None, conditional_observed_boundaries=False, dsstool=None):
    cfg = delta.load(region)
    settings = a.settings(cfg)
    explicit = any(v is not None for v in (origin, end, warmup_days))
    if explicit:
        if origin is None or end is None or warmup_days is None or not conditional_observed_boundaries:
            raise ValueError("explicit windows require origin, end, warmup days and conditional-observed-boundaries")
        if hydraulics != "own" or not 0 < end - origin <= 14 * a.DAY:
            raise ValueError("explicit conditional windows require own hydraulics and at most 14 elapsed days")
    elif conditional_observed_boundaries:
        raise ValueError("conditional-observed-boundaries requires an explicit window")
    else:
        origin = int(datetime.strptime(run_dir.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    tidefile, main = output.tidefile(run_dir), run_dir / "qual_ec.inp"
    if hydraulics == "own":
        water, src, grid, first, last, initial, preparation = own_water(
            region, run_dir, main, solver_days, origin, end=end, warmup_days=warmup_days, dsstool=dsstool)
    elif hydraulics == "dsm2":
        water, grid = tidefile, qual_driver.grid(tidefile, CELL_LENGTH)
        with h5py.File(water, "r") as f:
            last = f["hydro/data/channel flow"].shape[0] - 1
        times = grid.t0 + grid.dt * np.arange(last + 1, dtype=np.int64)
        src = qual_driver.sources(main, grid, times, str(dsstool or delta.DSM2_ROOT / "bin/dsstool"))
        first_t, c0 = qual_driver.qual_start(main)
        first = qual_driver.record_of(grid, first_t)
        _, _, initial, _ = qual_driver.run(water, src, grid, first, first, [], c0)
        preparation = {}
    else:
        raise ValueError(f"unknown hydraulics {hydraulics!r}")
    given, ge, miss = a.points(settings["stations"], grid, main)
    held, he, miss_h = a.points(settings["held_out"], grid, main)
    a.check_apart(given, ge, held, he)
    if explicit and miss_h:
        raise ValueError("a prespecified held-out station cannot be placed: " + "; ".join(miss_h))
    # No migrations and no long read transaction. The caller supplies a frozen scratch snapshot.
    store = Readings(sqlite3.connect(f"{store_path.resolve().as_uri()}?mode=ro", uri=True))
    store.db.execute("PRAGMA query_only=ON")
    try:
        verification = a.observed(store, ge + he, grid, last)
        analysis_obs = a.observed(store, ge, grid, last, through=origin)
    finally:
        store.db.close()
    coverage = observation_coverage(given + held, verification, grid, origin, last, settings["window_h"])
    input_hashes = {"analysis_observations": array_digest(analysis_obs),
                    "verification_observations": array_digest(verification)}
    for kind, arrays in (("concentration", src.conc), ("boundary", src.boundary)):
        for name, values in sorted(arrays.items(), key=lambda item: str(item[0])):
            input_hashes[f"{kind}:{name}"] = array_digest(values)
    water_hashes = {}
    if hydraulics == "own":
        for name in ("flow", "volume", "pool_volume", "opening_flow", "qext"):
            water_hashes[name] = array_digest(getattr(water, name))
        for name in ("basin_volume", "basin_flow"):
            water_hashes[name] = [array_digest(x) for x in getattr(water, name)]
    paired_result = paired(water, src, grid, first, last, initial, origin, settings,
                           given, held, analysis_obs, verification)
    code_root = Path(__file__).resolve().parents[3]
    code_paths = [Path(__file__), *sorted((code_root / "python/fdmr_plugins").rglob("*.py")),
                  code_root / "python/fdmr_runner/shadow.py", code_root / "python/fdmr_runner/assimilation.py",
                  code_root / "python/fdmr_runner/river_channels.py"]
    code_hashes = {str(p.relative_to(code_root)): file_digest(p) for p in code_paths}
    if hydraulics == "own":
        import fdmr_py
        native = Path(fdmr_py.__file__)
        code_hashes.update({str(p): file_digest(p) for p in [native, *sorted(native.parent.glob("*.so"))]})
    region_paths = [region / "dsm2.toml", region / "river_channels.toml", region / "ground.toml",
                    region / "tidal_pools.toml", *sorted((region / "river_channels").glob("*.json")),
                    *sorted((region / "ground").glob("*.json"))]
    return {"schema": 2, "origin": origin, "end": int(grid.t0 + last * grid.dt),
        "experiment_class": ("conditional initialization with observed future boundaries" if explicit
                             else "archived forecast-origin initialization"),
        "explicit_window": explicit, "observation_coverage": coverage,
        "forecast_hours": (grid.t0 + last * grid.dt - origin) / 3600, "hydraulics": hydraulics,
        "hydraulics_description": ("Expanded own Saint-Venant water, operated gates, carried rivers and flooded cells"
                                   if hydraulics == "own" else "DSM2 archived forecast water"),
        "run": str(run_dir), "tidefile_sha256": file_digest(tidefile),
        "observation_store_sha256": file_digest(store_path), "effective_inputs_sha256": input_hashes,
        "own_water_sha256": water_hashes, "code_sha256": code_hashes,
        "region_sha256": {str(p.relative_to(region)): file_digest(p) for p in region_paths if p.is_file()},
        "archived_inputs_sha256": {p.name: file_digest(p) for p in sorted(run_dir.iterdir())
                                   if p.suffix in (".inp", ".dss")},
        "preparation": preparation,
        "settings": {k: v for k, v in settings.items() if k not in ("stations", "held_out")},
        "given": [p[0] for p in given], "held_out": [p[0] for p in held], "not_placed": miss + miss_h,
        "configured_held_out": [e.get("name") or e["site"] for e in settings["held_out"]],
        **paired_result,
        "limitations": [("Observed future hydraulic boundaries: conditional physics, not as-issued forecast skill."
                          if explicit else "Single archived forecast origin; not an independent multi-event calibration."),
            "Pre-origin observations are their latest revisions; historical receipt times are unknown.",
            "Weather and other forcing limitations are inherited from the supplied run.",
            "Flooded cells receive analysis changes through physical exchange; no direct basin OI increment.",
            "An incomplete final lead day remains partial in every row's available_hours and full_day."]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "run_dir", "store", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--hydraulics", choices=("dsm2", "own"), default="dsm2")
    p.add_argument("--solver-days", type=float, default=21)
    p.add_argument("--origin", type=utc_stamp)
    p.add_argument("--end", type=utc_stamp)
    p.add_argument("--warmup-days", type=float)
    p.add_argument("--conditional-observed-boundaries", action="store_true")
    p.add_argument("--dsstool", type=Path)
    args = p.parse_args()
    result = run(args.region, args.run_dir, args.store, args.hydraulics, args.solver_days,
                 origin=args.origin, end=args.end, warmup_days=args.warmup_days,
                 conditional_observed_boundaries=args.conditional_observed_boundaries, dsstool=args.dsstool)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result["held_out_by_day"], indent=2))
