"""Attribute salinity increments through paired, conservative transport branches."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sqlite3

import numpy as np


def helper():
    path = Path(__file__).with_name("storm_diagnosis.py")
    spec = importlib.util.spec_from_file_location("storm_diagnosis_transport", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def boundary_distances(grid, boundary_nodes):
    from fdmr_plugins.transport.assimilate import along_channels
    points = []
    for node in boundary_nodes:
        attached = np.flatnonzero((grid.net.up == node) | (grid.net.down == node))
        if not len(attached):
            raise ValueError("prescribed EC boundary is disconnected")
        channel = int(attached[0])
        points.append((channel, 0.0 if grid.net.up[channel] == node else float(grid.net.length[channel])))
    distance = along_channels(grid.net, points)
    return {key: values.min(axis=0) for key, values in distance.items() if key != "points"}


def partition(before, after, distance, near_distance_m):
    """Disjoint actual increments; unchanged volumes, nonnegative branch states."""
    increments = {}
    for region in ("near", "far"):
        for sign in ("positive", "negative"):
            selected = {}
            for field, key in (("c", "cells"), ("cn", "nodes"), ("cp", "pools")):
                delta = getattr(after, field) - getattr(before, field)
                mask = distance[key] <= near_distance_m
                if region == "far":
                    mask = ~mask
                mask &= delta > 0 if sign == "positive" else delta < 0
                selected[field] = np.where(mask, delta, 0.0)
            increments[region + "_" + sign] = selected
    for field in ("c", "cn", "cp"):
        if not np.array_equal(sum(part[field] for part in increments.values()),
                              getattr(after, field) - getattr(before, field)):
            raise ValueError("initial increment partition does not close exactly")
    for field in ("v", "vp"):
        if not np.array_equal(getattr(before, field), getattr(after, field)):
            raise ValueError("analysis changed water")
    for before_c, after_c in zip(before.cb, after.cb):
        if not np.array_equal(before_c, after_c):
            raise ValueError("ground increment needs a separate attribution rule")
    return increments


def perturbed(before, increment, amplitude):
    from fdmr_plugins.transport.assimilate import snapshot
    if not 0 <= amplitude <= 1:
        raise ValueError("only nonnegative convex perturbation amplitudes are allowed")
    state = snapshot(before)
    for field, delta in increment.items():
        value = getattr(before, field) + amplitude * delta
        if not np.isfinite(value).all() or np.any(value < 0):
            raise ValueError("perturbed concentration is invalid")
        setattr(state, field, value)
    state.added += state.mass() - before.mass()
    return state


def propagate(water, src, grid, issue, last, before, after, points, distances, near_distance_m, amplitudes):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import snapshot
    exp = helper().experiment_module()
    increments = partition(before, after, distances, near_distance_m)
    increments = {"full": {field: getattr(after, field) - getattr(before, field)
                           for field in ("c", "cn", "cp")}, **increments}
    before_hash, after_hash = exp.state_digest(before), exp.state_digest(after)
    arrays = {"origin_" + field: getattr(before, field) for field in ("c", "cn", "cp", "v", "vp")}
    arrays.update({"distance_" + key: value for key, value in distances.items()})
    result = {"origin_free_state_sha256": before_hash, "origin_analyzed_state_sha256": after_hash,
              "origin_free_mass": before.mass(), "origin_analyzed_mass": after.mass(), "branches": {}}
    records, free, final, check = qd.run(water, src, grid, issue, last, points, every=900 // grid.dt, start=snapshot(before))
    arrays["records"], arrays["free"] = records, free
    result["free_budget"] = exp.budget(check, t0=grid.t0, dt=grid.dt, first=issue, last=last)
    result["free_final_state_sha256"] = exp.state_digest(final)
    result["free_prediction_sha256"] = exp.array_digest(free)
    for label, increment in increments.items():
        arrays.update({label + "_increment_" + field: delta for field, delta in increment.items()})
        for amplitude in amplitudes:
            name = label + "_" + str(amplitude)
            print("Propagating " + name, flush=True)
            # Preserve the original initialized state's exact floating-point bytes.
            state = snapshot(after) if label == "full" and amplitude == 1 else perturbed(before, increment, amplitude)
            initial_points = [float(state.at(p[1], p[2])) for p in points]
            initial_mass = state.mass()
            rr, predictions, final, budget = qd.run(water, src, grid, issue, last, points,
                every=900 // grid.dt, start=state)
            if not np.array_equal(records, rr):
                raise ValueError("branch sample grid differs")
            arrays[name] = predictions
            paired = {key: budget[key] - check[key] for key in ("mass_start", "mass_end", "in", "out", "unaccounted")}
            result["branches"][name] = {"component": label, "amplitude": amplitude,
                "initial_increment_inventory_uScm_m3": initial_mass - before.mass(),
                "initial_station_ec_uScm": initial_points,
                "prediction_sha256": exp.array_digest(predictions), "final_state_sha256": exp.state_digest(final),
                "budget": exp.budget(budget, t0=grid.t0, dt=grid.dt, first=issue, last=last),
                "paired_budget_difference": paired}
    if exp.state_digest(before) != before_hash or exp.state_digest(after) != after_hash:
        raise ValueError("a replay mutated an origin snapshot")
    result["initial_partition_inventory_residual_uScm_m3"] = (
        sum(result["branches"][name + "_1.0"]["initial_increment_inventory_uScm_m3"]
            for name in increments if name != "full") - (after.mass() - before.mass()))
    return result, arrays


def superposition(arrays, components, amplitudes, points):
    result = {}
    for amplitude in amplitudes:
        full = (arrays["full_" + str(amplitude)] - arrays["free"]) / amplitude
        parts = [(arrays[name + "_" + str(amplitude)] - arrays["free"]) / amplitude for name in components]
        residual = sum(parts) - full
        stations = {}
        for j, point in enumerate(points):
            maximum = float(np.max(np.abs(full[:, j])))
            error = float(np.max(np.abs(residual[:, j])))
            stations[point[0]] = {"maximum_full_response_uScm": maximum,
                "maximum_absolute_residual_uScm": error,
                "rms_residual_uScm": float(np.sqrt(np.mean(residual[:, j] ** 2))),
                "relative_maximum_residual": error / maximum if maximum else None,
                "passes_additive_screen": error <= max(0.1, .01 * maximum)}
        result[str(amplitude)] = stations
    return result


def replay(plan_path, frozen, reference, output):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation, snapshot
    from fdmr_runner import assimilation as a, delta
    diag = helper()
    exp = diag.experiment_module()
    plan = json.loads(plan_path.read_bytes())
    origin, end = exp.utc_stamp(plan["event"]["origin"]), exp.utc_stamp(plan["event"]["end"])
    region, run = frozen / "region", frozen / "run"
    config = a.settings(delta.load(region))
    water, src, grid, first, last, initial, prep = exp.own_water(region, run, run / "qual_ec.inp", 21,
        origin, end=end, warmup_days=plan["event"]["warmup_days"], dsstool=frozen / "runtime/dsstool")
    if sorted(grid.node_ids[n] for n in src.boundary) != plan["boundary_node_ids"]:
        raise ValueError("prescribed coastal EC boundaries changed")
    given, ge, missing = a.points(config["stations"], grid, run / "qual_ec.inp")
    held, he, missing_h = a.points(config["held_out"], grid, run / "qual_ec.inp")
    if missing_h:
        raise ValueError("fixed withheld station is not placed")
    a.check_apart(given, ge, held, he)
    store = exp.Readings(sqlite3.connect((frozen / "gauges.sqlite").as_uri() + "?mode=ro", uri=True))
    try:
        observed = a.observed(store, ge, grid, last, through=origin)
        verification = a.observed(store, ge + he, grid, last)
    finally:
        store.db.close()
    issue = qd.record_of(grid, origin)
    if grid.t0 + issue * grid.dt != origin:
        raise ValueError("origin must be an exact record")
    analysis = Assimilation(grid.net, given, observed, [issue], int(config["window_h"] * 3600 // grid.dt),
        config["length_m"], config["error_ratio"], config["space"], config["min_share"],
        np.log(config["max_factor"]), base=config["base"])
    captured = {}
    def capture(record, state, *_):
        if record == issue:
            captured["before"] = snapshot(state)
    water_hash = {key: exp.array_digest(getattr(water, key)) for key in ("flow", "volume", "pool_volume", "opening_flow", "qext")}
    _, _, after, warmup_budget = qd.run(water, src, grid, first, issue, given + held,
        every=900 // grid.dt, start=snapshot(initial), tally=capture, assimilate=analysis)
    before = captured["before"]
    distances = boundary_distances(grid, list(src.boundary))
    result, arrays = propagate(water, src, grid, issue, last, before, after, given + held,
        distances, plan["near_distance_m"], plan["amplitudes"])
    if water_hash != {key: exp.array_digest(getattr(water, key)) for key in water_hash}:
        raise ValueError("replay mutated water")
    ref_data = json.loads(reference.read_bytes())
    ref_trace = reference.with_suffix(".npz")
    if exp.file_digest(ref_trace) != ref_data["quarter_hour_arrays"]["sha256"]:
        raise ValueError("reference trace changed")
    with np.load(ref_trace, allow_pickle=False) as ref:
        indices = np.searchsorted(ref["free_records"], arrays["records"])
        branch = np.searchsorted(ref["branch_records"], arrays["records"])
        parity = {"free": bool(np.array_equal(arrays["free"], ref["free"][indices])),
                  "initialized": bool(np.array_equal(arrays["full_1.0"], ref["standard"][branch]))}
    result.update({"schema": 1, "plan": plan, "plan_sha256": exp.file_digest(plan_path),
        "reference_sha256": exp.file_digest(reference), "reference_trace_sha256": exp.file_digest(ref_trace),
        "baseline_pointwise_parity": parity, "preparation": prep, "water_sha256": water_hash,
        "analysis": analysis.log, "not_placed": missing, "settings": config,
        "initialization_budget": exp.budget(warmup_budget, t0=grid.t0, dt=grid.dt, first=first, last=issue),
        "observation_coverage": exp.observation_coverage(given + held, verification, grid, origin, last, 25),
        "superposition": superposition(arrays, plan["components"], plan["amplitudes"], given + held),
        "code_sha256": {"diagnose_transport.py": exp.file_digest(Path(__file__)),
            "storm_diagnosis.py": exp.file_digest(Path(diag.__file__)),
            "forecast_origin.py": exp.file_digest(Path(exp.__file__))}})
    arrays["station_names"] = np.array([p[0] for p in given + held])
    arrays["verification"] = verification[arrays["records"]]
    for name, branch in result["branches"].items():
        branch.update(diag.scores(arrays["records"], arrays[name], arrays["free"], verification,
            grid, origin, given + held, len(given), config["min_share"]))
    output.parent.mkdir(parents=True, exist_ok=True)
    trace = output.with_suffix(".npz")
    np.savez_compressed(trace, **arrays)
    result["trace_sha256"] = exp.file_digest(trace)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    if not all(parity.values()):
        raise ValueError("baseline pointwise parity failed; result retained, no attribution allowed")
    print(json.dumps({"baseline_parity": parity, "superposition": {
        amplitude: stations.get("Sacramento R at Port Chicago") for amplitude, stations in result["superposition"].items()}}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "frozen", "reference", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    replay(args.plan, args.frozen, args.reference, args.output)
