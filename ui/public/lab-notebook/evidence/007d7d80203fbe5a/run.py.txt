"""Frozen Martinez boundary-only experiment on the existing own-water cases."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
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


prior = module(HERE.parent/"salinity_attribution/run.py", "martinez_prior_run")
boundary = module(HERE/"boundary.py", "martinez_fixed_boundary")
sha, digest, save, stamp = prior.sha, prior.digest, prior.save, prior.stamp


def water_hashes(water, exp):
    direct = {key: exp.array_digest(getattr(water, key)) for key in ("flow", "volume", "pool_volume", "opening_flow", "qext")}
    return {**direct, **{key: [exp.array_digest(v) for v in getattr(water, key)] for key in ("basin_volume", "basin_flow")}}


def source_hashes(source, exp):
    return {kind: {str(key): exp.array_digest(value) for key, value in getattr(source, kind).items()}
            for kind in ("conc", "boundary")}


def inventory_gate(check, final, values):
    scale = max(1., abs(check["mass_start"])+abs(check["in"])+abs(check["out"])+abs(check.get("assimilated", 0.)))
    normalized = abs(check["unaccounted"])/scale
    if check.get("assimilated", 0.) or any(not np.isfinite(v).all() or (v < -1e-8).any()
                                         for v in [final.c, final.cn, final.cp, *final.cb, values]) or normalized > 1e-6:
        raise ValueError("nonfinite/negative state, analysis increment or inventory gate failure")
    return normalized


def file_manifest(args, plan):
    selected = {args.plan, Path(__file__), HERE/"boundary.py", HERE.parent/"salinity_attribution/run.py"}
    for package in ("fdmr_plugins", "fdmr_runner", "fdmr_adapters", "fdmr_store"):
        selected.update((CODE/"python"/package).rglob("*.py"))
    selected.update((CODE/"tools/validation/assimilation").glob("*.py"))
    selected.update(p for p in args.frozen.rglob("*") if p.is_file())
    selected.update(p for p in args.primary.rglob("*") if p.is_file())
    for event in plan["events"]:
        for suffix in (".json", ".npz"):
            selected.add(args.consistent/(event["name"]+suffix))
            selected.add(args.matched/(event["name"]+suffix))
    selected.update(args.matched/name for name in ("declaration.json", "complete.json", "compatibility.json"))
    selected.add(Path(importlib.util.find_spec("fdmr_py").origin))
    return {str(p.resolve()): sha(p) for p in sorted(selected)}


def prepare_primary(args, declaration):
    grouped, receipts = boundary.load_primary(args.primary, declaration["plan"]["primary_manifest_sha256"])
    arrays, decisions = {}, {}
    for name, (duration, cadence, mode) in boundary.VARIANTS.items():
        times, values, audit = boundary.prepare(grouped[duration], cadence, mode)
        arrays[name+"_times"], arrays[name+"_values"] = times, values
        decisions[name] = audit
    np.savez_compressed(args.out/"prepared-boundaries.npz", **arrays)
    save(args.out/"quality-decisions.json", {"signature": digest(declaration), "primary_receipts": receipts,
        "variants": decisions, "arrays_sha256": sha(args.out/"prepared-boundaries.npz"),
        "interpretation": "Preliminary research inputs; inherited500 threshold unvalidated; range-only variants retain suspects diagnostically."})
    return arrays


def event_run(args, declaration, event, prepared):
    from fdmr_plugins.dsm2 import driver, qual_driver as qd
    from fdmr_plugins.transport.assimilate import snapshot
    from fdmr_runner import assimilation as a, delta
    exp = module(CODE/"tools/validation/assimilation/forecast_origin.py", "martinez_forecast_origin")
    name, signature = event["name"], digest(declaration)
    receipt_path = args.out/(name+".json")
    if receipt_path.exists():
        old = json.loads(receipt_path.read_text())
        if old["signature"] != signature or sha(receipt_path.with_suffix(".npz")) != old["trace_sha256"]:
            raise ValueError("completed case belongs to different source or is corrupt")
        print("Reusing exactly hashed case "+name, flush=True)
        return
    cpu, wall = time.process_time(), time.monotonic()
    plan = declaration["plan"]
    origin, end = stamp(event["origin"]), stamp(event["end"])
    reference = json.loads((args.consistent/(name+".json")).read_text())
    if sha(args.consistent/(name+".npz")) != reference["trace_sha256"]:
        raise ValueError("previous consistent trace hash differs")
    matched_decl = json.loads((args.matched/"declaration.json").read_text())
    matched_receipt = json.loads((args.matched/(name+".json")).read_text())
    if matched_receipt["signature"] != digest(matched_decl) or sha(args.matched/(name+".npz")) != matched_receipt["trace_sha256"]:
        raise ValueError("matched reference trace changed")
    main = args.frozen/"run/qual_ec.inp"
    row = [r for r in driver.read(main).rows("NODE_CONCENTRATION") if r["NAME"] == "mtz" and r["VARIABLE"].lower() == "ec"]
    if len(row) != 1 or int(row[0]["NODE_NO"]) != 361 or row[0]["FILLIN"].lower() != "last" or "/RSAC054/EC//1HOUR/" not in row[0]["PATH"]:
        raise ValueError("declared Martinez boundary identity/operator differs")
    water, source, grid, first, last, initial, preparation = exp.own_water(args.frozen/"region", args.frozen/"run", main,
        21, origin, end=end, warmup_days=7, dsstool=args.frozen/"runtime/dsstool")
    if grid.dt != 300:
        raise ValueError("declared five-minute solver clock changed")
    water_digest = water_hashes(water, exp)
    if any(water_digest[key] != value for key, value in reference["own_water_sha256"].items()):
        raise ValueError("previous own-water arrays do not reproduce")
    config = a.settings(delta.load(args.frozen/"region"))
    given, ge, missing = a.points(config["stations"], grid, main)
    held, he, missing_h = a.points(config["held_out"], grid, main)
    if missing_h or [p[0] for p in held] != plan["stations"]:
        raise ValueError("fixed station support changed")
    a.check_apart(given, ge, held, he)
    issue = qd.record_of(grid, origin)
    if grid.t0+grid.dt*issue != origin:
        raise ValueError("origin is off the model clock")
    _, _, at_origin, warmup = qd.run(water, source, grid, first, issue, [], start=initial)
    origin_digest = exp.state_digest(at_origin)
    original_sources = source_hashes(source, exp)
    node = grid.node_ids.index(361)
    if node not in source.boundary:
        raise ValueError("Martinez is not a stage concentration boundary")
    times = grid.t0+grid.dt*np.arange(last+1, dtype=np.int64)
    qin, qout = boundary.stage_exchange(water, grid, node)
    selected = slice(issue+1, last+1)
    branches, arrays = {}, {}
    with np.load(args.consistent/(name+".npz")) as old, np.load(args.matched/(name+".npz")) as matched:
        if not np.array_equal(old["station_names"], np.array([p[0] for p in given+held])):
            raise ValueError("prior station order changed")
        for key in ("times", "observed", "raw_qual", "archive_prescribed", "archive_flow", "persistence", "preceding_25h_mean", "previous_24h_repeat"):
            arrays[key] = matched[key].copy()
        if not np.array_equal(arrays["observed"], old["verification"][:, len(given):], equal_nan=True):
            raise ValueError("matched and prior verification differ")
        for branch in plan["branches"]:
            branch_source = source
            if branch != "frozen_control":
                values = boundary.held_on_steps(prepared[branch+"_times"], prepared[branch+"_values"], times)
                branch_source = boundary.replace_after_origin(source, node, values, issue)
            source_digest = source_hashes(branch_source, exp)
            for kind, entries in original_sources.items():
                for key, expected in entries.items():
                    if kind != "boundary" or key != str(node):
                        if source_digest[kind][key] != expected:
                            raise ValueError("non-Martinez source changed")
            if not np.array_equal(branch_source.boundary[node][:issue+1], source.boundary[node][:issue+1]):
                raise ValueError("pre-origin source changed")
            state = snapshot(at_origin)
            if exp.state_digest(state) != origin_digest:
                raise ValueError("branch origin state differs")
            stage_out = [0.]
            def tally(record, block, flow, qext):
                stage_out[0] += float(qout[record]*block.node_concentration_time[node])
            print(f"{name} {branch}", flush=True)
            records, station_values, final, check = qd.run(water, branch_source, grid, issue, last, given+held,
                start=state, every=900//grid.dt, tally=tally)
            if not np.array_equal(records, old["records"]) or not np.array_equal(grid.t0+grid.dt*records, arrays["times"]):
                raise ValueError("quarter-hour model support changed")
            if branch == "frozen_control" and (not np.array_equal(station_values, old["ec_free"]) or
                                               not np.array_equal(station_values[:, len(given):], matched["ec_free"])):
                raise ValueError("exact frozen-control trajectory parity failed")
            concentration = branch_source.boundary[node]
            incoming = float(np.dot(qin[selected], concentration[selected])*grid.dt)
            branches[branch] = {"origin_state_sha256": origin_digest, "final_state_sha256": exp.state_digest(final),
                "source_sha256": source_digest, "check": check, "normalized_residual": inventory_gate(check, final, station_values),
                "martinez_incoming_EC_volume": incoming, "martinez_outgoing_EC_volume": stage_out[0],
                "martinez_incoming_water_m3": float(qin[selected].sum()*grid.dt),
                "martinez_outgoing_water_m3": float(qout[selected].sum()*grid.dt),
                "initial_inventory_increment": 0.}
            arrays[branch] = station_values[:, len(given):]
            arrays[branch+"_boundary_5min"] = concentration[selected].copy()
            control = branches["frozen_control"]
            expected_increment = incoming-control["martinez_incoming_EC_volume"]
            actual_increment = check["in"]-control["check"]["in"]
            error = actual_increment-expected_increment
            scale = max(1., abs(check["in"]), abs(control["check"]["in"]))
            if abs(error)/scale > 1e-9:
                raise ValueError("independent Martinez input integral disagrees with actual transport increment")
            branches[branch].update({"incoming_increment_vs_control": expected_increment,
                "actual_total_in_increment_vs_control": actual_increment, "input_increment_reconstruction_error": error,
                "input_increment_reconstruction_normalized": abs(error)/scale})
            if exp.state_digest(at_origin) != origin_digest or source_hashes(source, exp) != original_sources:
                raise ValueError("branch mutated shared state or source")
        arrays["boundary_times_5min"] = times[selected]
        arrays["martinez_qin_m3s"] = qin[selected]
        arrays["martinez_qout_m3s"] = qout[selected]
    if water_hashes(water, exp) != water_digest:
        raise ValueError("shared hydraulic arrays changed")
    prior.unchanged(declaration["sha256"])
    np.savez_compressed(receipt_path.with_suffix(".npz"), **arrays)
    save(receipt_path, {"signature": signature, "event": event, "trace_sha256": sha(receipt_path.with_suffix(".npz")),
        "branches": branches, "own_water_sha256": water_digest, "origin_state_sha256": origin_digest,
        "exact_frozen_control_parity": True, "observations_equal": True, "preparation": preparation,
        "warmup": warmup, "missing_given": missing, "boundary_input": row[0],
        "unit": "EC uS/cm; EC*m3 proxy, not kg salt", "cpu_s": time.process_time()-cpu, "wall_s": time.monotonic()-wall})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("frozen", "consistent", "matched", "primary", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--plan", type=Path, default=HERE/"plan.json")
    parser.add_argument("--event")
    args = parser.parse_args()
    for key in ("frozen", "consistent", "matched", "primary", "out", "plan"):
        setattr(args, key, getattr(args, key).resolve())
    plan = json.loads(args.plan.read_text())
    args.out.mkdir(parents=True, exist_ok=True)
    declaration = {"plan": plan, "sha256": file_manifest(args, plan), "python": sys.version, "numpy": np.__version__,
        "inputs": {key: str(getattr(args, key)) for key in ("frozen", "consistent", "matched", "primary")}}
    path = args.out/"declaration.json"
    if path.exists() and digest(json.loads(path.read_text())) != digest(declaration):
        raise ValueError("output directory belongs to a different frozen experiment")
    save(path, declaration)
    print("signature="+digest(declaration), flush=True)
    prepared = prepare_primary(args, declaration)
    for event in plan["events"]:
        if args.event is None or args.event == event["name"]:
            try:
                event_run(args, declaration, event, prepared)
            except Exception as error:
                save(args.out/(event["name"]+"-failed.json"), {"signature": digest(declaration), "event": event,
                    "error": repr(error), "interpretation": "Stop score interpretation; no retuning or selective case deletion."})
                raise
    save(args.out/"complete.json", {"signature": digest(declaration), "completed_events": [event["name"] for event in plan["events"] if (args.out/(event["name"]+".json")).exists()]})


if __name__ == "__main__":
    main()
