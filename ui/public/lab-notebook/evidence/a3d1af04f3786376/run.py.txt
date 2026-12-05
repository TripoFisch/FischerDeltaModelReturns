"""Frozen salinity source/state sensitivities; no fitting or production changes."""
from __future__ import annotations
import argparse
import copy
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[2]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def save(path, value):
    pending = path.with_suffix(path.suffix + ".tmp")
    pending.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    pending.replace(path)


def stamp(text):
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None or value.utcoffset().total_seconds() or value.microsecond:
        raise ValueError("whole-second UTC required")
    return int(value.timestamp())


def files(args):
    selected = {Path(__file__), args.plan}
    for package in ("fdmr_plugins", "fdmr_runner", "fdmr_adapters", "fdmr_store"):
        selected.update((CODE / "python" / package).rglob("*.py"))
    selected.update((CODE / "tools/validation/assimilation").glob("*.py"))
    selected.update(p for p in args.frozen.rglob("*") if p.is_file() and
                    (p.suffix.lower() in (".inp", ".dss", ".h5", ".toml", ".json", ".sqlite") or p.name == "dsstool"))
    for event in json.loads(args.plan.read_text())["events"]:
        selected.update(args.consistent / (event["name"] + ext) for ext in (".json", ".npz"))
    selected.update(args.exchange / name for name in ("declaration.json", "prescribed/complete.json", "prescribed/arrays.npz"))
    selected.add(Path(importlib.util.find_spec("fdmr_py").origin))
    return {str(p.resolve()): sha(p) for p in sorted(selected)}


def unchanged(manifest):
    for path, expected in manifest.items():
        if sha(path) != expected:
            raise ValueError(f"source/code/native hash changed: {path}")


def scaled_state(state, factor):
    """Experimental origin inventory addition; preserve volumes and old state."""
    from fdmr_plugins.transport.assimilate import snapshot
    if not np.isfinite(factor) or factor <= 0:
        raise ValueError("state factor must be finite and positive")
    if getattr(state, "_land_restart", None) is not None:
        raise ValueError("this experiment permits prescribed land only")
    result = snapshot(state)
    before = result.mass()
    for name in ("c", "cn", "cp"):
        setattr(result, name, getattr(result, name) * factor)
    result.cb = [value * factor for value in result.cb]
    addition = result.mass() - before
    result.added += addition
    return result, addition


def scaled_boundary(source, node, factor):
    if node not in source.boundary or not np.isfinite(factor) or factor <= 0:
        raise ValueError("valid stage boundary and positive finite factor required")
    result = copy.deepcopy(source)
    result.boundary[node] = source.boundary[node] * factor
    return result


def point_flows(flow, grid, points):
    result = []
    for _, channel, distance in points:
        if channel == "pool":
            raise ValueError("flow regime needs a channel station")
        fraction = distance / (grid.lengths_ft[channel] * .3048)
        result.append(flow[:, channel, 0] * (1-fraction) + flow[:, channel, 1] * fraction)
    return np.column_stack(result)


def event_run(args, declaration, event):
    from fdmr_plugins.dsm2 import driver, output, qual_driver as qd
    from fdmr_plugins.transport.assimilate import snapshot
    from fdmr_runner import assimilation as a, delta
    exp = module(CODE / "tools/validation/assimilation/forecast_origin.py", "attribution_forecast_origin")
    plan = declaration["plan"]
    signature = digest(declaration)
    receipt = args.out / (event["name"] + ".json")
    trace_path = receipt.with_suffix(".npz")
    if receipt.exists():
        prior = json.loads(receipt.read_text())
        if prior["signature"] != signature or sha(trace_path) != prior["trace_sha256"]:
            raise ValueError("existing event artifact belongs to different inputs or is corrupt")
        print(f"Reusing exactly hashed event {event['name']}", flush=True)
        return
    start_cpu, start_wall = time.process_time(), time.monotonic()
    reference_path = args.consistent / (event["name"] + ".json")
    reference = json.loads(reference_path.read_text())
    if sha(reference_path.with_suffix(".npz")) != reference["trace_sha256"]:
        raise ValueError("reference trace does not match prior receipt")
    ref = np.load(reference_path.with_suffix(".npz"))
    origin, end = stamp(event["origin"]), stamp(event["end"])
    main = args.frozen / "run/qual_ec.inp"
    config = a.settings(delta.load(args.frozen / "region"))
    tide = output.tidefile(args.frozen / "run")
    base = qd.grid(tide)
    boundary = [r for r in driver.read(main).rows("NODE_CONCENTRATION") if
                r["NAME"] == plan["perturbation"]["boundary_name"] and r["VARIABLE"].lower() == "ec"]
    if len(boundary) != 1 or int(boundary[0]["NODE_NO"]) != plan["perturbation"]["boundary_node"] or plan["perturbation"]["boundary_path_contains"] not in boundary[0]["PATH"]:
        raise ValueError("declared stage-boundary identifier changed")
    water, src, grid, first, last, initial, prep = exp.own_water(args.frozen / "region", args.frozen / "run", main,
        21, origin, end=end, warmup_days=7, dsstool=args.frozen / "runtime/dsstool")
    hashes = {key: exp.array_digest(getattr(water, key)) for key in reference["own_water_sha256"]}
    if hashes != reference["own_water_sha256"]:
        raise ValueError("previous own-water hashes do not reproduce")
    given, ge, missing = a.points(config["stations"], grid, main)
    held, he, missing_h = a.points(config["held_out"], grid, main)
    if missing_h or [p[0] for p in held] != plan["stations"]:
        raise ValueError("fixed held station support changed")
    names = np.array([p[0] for p in given + held])
    if not np.array_equal(names, ref["station_names"]):
        raise ValueError("reference station order changed")
    a.check_apart(given, ge, held, he)
    issue = qd.record_of(grid, origin)
    if grid.t0 + issue*grid.dt != origin:
        raise ValueError("origin not exact on own-water records")
    _, _, at_origin, warmup = qd.run(water, src, grid, first, issue, [], start=initial)
    unchanged_origin = exp.state_digest(at_origin)
    # No analysis is applied. Fixed variations are explicit experimental inputs.
    boundary_index = grid.node_ids.index(plan["perturbation"]["boundary_node"])
    if boundary_index not in src.boundary:
        raise ValueError("Martinez is not an incoming stage-boundary concentration")
    arrays, branches = {}, {}
    for name in ["ec_free"] + plan["sensitivity_variants"]:
        branch_source = src
        state, addition = snapshot(at_origin), 0.
        if name.startswith("boundary_"):
            factor = plan["perturbation"]["factors"][name.endswith("high")]
            branch_source = scaled_boundary(src, boundary_index, factor)
        elif name.startswith("initial_"):
            factor = plan["perturbation"]["factors"][name.endswith("high")]
            state, addition = scaled_state(at_origin, factor)
        origin_digest = exp.state_digest(state)
        print(f"{event['name']} {name}", flush=True)
        rec, values, final, check = qd.run(water, branch_source, grid, issue, last, given + held,
            start=state, every=900 // grid.dt)
        if not np.array_equal(rec, ref["records"]):
            raise ValueError("reference timestamps changed")
        if name == "ec_free" and not np.array_equal(values, ref[name]):
            raise ValueError("previous EC-free station trajectories do not reproduce exactly")
        scale = max(1., abs(check["mass_start"]) + abs(check["in"]) + abs(check["out"]) + abs(check.get("assimilated", 0.)))
        physical = [final.c, final.cn, final.cp, *final.cb, values]
        if any(not np.isfinite(v).all() or (v < -1e-8).any() for v in physical) or abs(check["unaccounted"])/scale > 1e-6:
            save(args.out / (event["name"] + "-failed.json"), {"branch": name, "check": check, "scale": scale})
            raise ValueError("nonfinite/negative state or inventory gate failure")
        arrays[name] = values[:, len(given):]
        branches[name] = {"check": check, "normalized_residual": abs(check["unaccounted"])/scale,
            "experimental_initial_inventory_increment": addition, "origin_state_sha256": origin_digest,
            "final_state_sha256": exp.state_digest(final)}
    if hashes != {key: exp.array_digest(getattr(water, key)) for key in hashes}:
        raise ValueError("sensitivity mutated shared water")
    if exp.state_digest(at_origin) != unchanged_origin:
        raise ValueError("sensitivity mutated the common origin state")
    arrays["times"] = grid.t0 + grid.dt*rec
    arrays["observed"] = ref["verification"][:, len(given):]
    arrays["own_flow"] = point_flows(water.flow[rec], grid, held)
    for name in plan["reference_variants"]:
        if name not in ("ec_free", "archive_prescribed"):
            arrays[name] = ref[name][:, len(given):]
    store = exp.Readings(sqlite3.connect((args.frozen / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True))
    try:
        observed = a.observed(store, he, grid, last)[rec]
        boundary_entry = {"source": "cdec", "site": "MRZ", "parameter": "specific_conductance"}
        arrays["boundary_observed"] = a.observed(store, [boundary_entry], grid, last)[rec, 0]
    finally:
        store.db.close()
    if not np.array_equal(observed, arrays["observed"], equal_nan=True):
        raise ValueError("primary observation verification arrays changed")
    arrays["boundary_source"] = src.boundary[boundary_index][rec]
    archive_decl = json.loads((args.exchange / "declaration.json").read_text())
    archive_done = json.loads((args.exchange / "prescribed/complete.json").read_text())
    archive_trace = args.exchange / "prescribed/arrays.npz"
    if archive_done["signature"] != digest(archive_decl) or sha(archive_trace) != archive_done["arrays_sha256"]:
        raise ValueError("archived-HYDRO reference provenance mismatch")
    with np.load(archive_trace) as archive:
        archive_times = archive_decl["t0"] + archive_decl["dt"]*archive["records"]
        ix = np.searchsorted(archive_times, arrays["times"])
        if not np.array_equal(archive_times[ix], arrays["times"]) or archive_decl["plan"]["stations"] != plan["stations"]:
            raise ValueError("archived-HYDRO timestamps/stations differ")
        arrays["archive_prescribed"] = archive["samples"][ix]
    base_held, _, misses = a.points(config["held_out"], base, main)
    if misses:
        raise ValueError("archived-HYDRO station flow unavailable")
    lo, hi = qd.record_of(base, origin), qd.record_of(base, end)
    with qd._records(tide, base) as read:
        flow = read(lo+1, hi+1)[0]
    arrays["archive_flow"] = point_flows(flow[900//base.dt-1::900//base.dt], base, base_held)
    if len(arrays["archive_flow"]) != len(arrays["times"]):
        raise ValueError("archived flow regime timestamps differ")
    ref.close()
    unchanged(declaration["sha256"])
    np.savez_compressed(trace_path, **arrays)
    save(receipt, {"signature": signature, "event": event, "trace_sha256": sha(trace_path),
        "branches": branches, "own_water_sha256": hashes, "ec_free_pointwise_parity": True,
        "observations_equal": True, "preparation": prep, "warmup": warmup, "missing_given": missing,
        "boundary_input": boundary[0], "unit": "EC uS/cm; inventory EC*m3 proxy, not kg salt",
        "cpu_s": time.process_time()-start_cpu, "wall_s": time.monotonic()-start_wall})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("frozen", "consistent", "exchange", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--plan", type=Path, default=HERE / "plan.json")
    parser.add_argument("--event")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    for name in ("frozen", "consistent", "exchange", "out", "plan"):
        setattr(args, name, getattr(args, name).resolve())
    sys.path.insert(0, str(CODE / "python"))
    args.out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(args.plan.read_text())
    declaration = {"plan": plan, "sha256": files(args), "python": sys.version, "numpy": np.__version__,
        "inputs": {name: str(getattr(args, name)) for name in ("frozen", "consistent", "exchange")}}
    path = args.out / "declaration.json"
    if path.exists() and digest(json.loads(path.read_text())) != digest(declaration):
        raise ValueError("output already belongs to a different frozen experiment")
    save(path, declaration)
    print("signature=" + digest(declaration), flush=True)
    if args.prepare_only:
        return
    for event in plan["events"]:
        if args.event is None or event["name"] == args.event:
            event_run(args, declaration, event)


if __name__ == "__main__":
    main()
