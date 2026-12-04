"""Audit a fixed hydraulic-isolation covariance and score only a changed state."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sqlite3

import numpy as np

import diagnose_transport as transport
import diagnose_transport_connectivity as connectivity


def replay(plan_path, event_name, frozen, output, reference=None):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation, apply, snapshot
    from fdmr_runner import assimilation as a, delta
    diag = transport.helper()
    exp = diag.experiment_module()
    plan = json.loads(plan_path.read_bytes())
    event = next(e for e in plan["events"] if e["name"] == event_name)
    origin, end = exp.utc_stamp(event["origin"]), exp.utc_stamp(event["end"])
    region, run = frozen / "region", frozen / "run"
    cfg = a.settings(delta.load(region))
    if cfg["window_h"] != plan["analysis_window_hours"]:
        raise ValueError("analysis history differs from plan")
    water, src, grid, first, last, initial, preparation = exp.own_water(region, run, run / "qual_ec.inp", 21,
        origin, end=end, warmup_days=plan["warmup_days"], dsstool=frozen / "runtime/dsstool")
    issue = qd.record_of(grid, origin)
    window = int(cfg["window_h"] * 3600 // grid.dt)
    if grid.t0 + issue * grid.dt != origin or first > issue - window:
        raise ValueError("exact origin and complete pre-origin own-water history required")
    masks, coverage = connectivity.history_masks(water, issue, window, plan["zero_flow_m3s"])
    given, ge, missing = a.points(cfg["stations"], grid, run / "qual_ec.inp")
    held, he, missing_h = a.points(cfg["held_out"], grid, run / "qual_ec.inp")
    if missing_h:
        raise ValueError("fixed withheld station is not placed")
    a.check_apart(given, ge, held, he)
    gain, graph = connectivity.gain(grid.net, given, masks["channel_ends"], masks["pool_openings"],
                                     cfg["length_m"], cfg["error_ratio"])
    store = exp.Readings(sqlite3.connect((frozen / "gauges.sqlite").as_uri() + "?mode=ro", uri=True))
    try:
        observed = a.observed(store, ge, grid, last, through=origin)
        verification = a.observed(store, ge + he, grid, last)
    finally:
        store.db.close()
    analysis = Assimilation(grid.net, given, observed, [issue], window, cfg["length_m"], cfg["error_ratio"],
        cfg["space"], cfg["min_share"], math.log(cfg["max_factor"]), base=cfg["base"])
    captured = {}
    def capture(record, state, *_):
        if record == issue:
            captured["before"] = snapshot(state)
    _, _, standard, warmup_budget = qd.run(water, src, grid, first, issue, given + held,
        every=900 // grid.dt, start=snapshot(initial), tally=capture, assimilate=analysis)
    before = captured["before"]
    candidate = snapshot(before)
    innovations, _ = analysis.innovations(issue)
    increment = gain.increments(innovations)
    apply(candidate, increment, cfg["space"], math.log(cfg["max_factor"]), cfg["base"])
    state_difference = {key: float(np.max(np.abs(getattr(candidate, key) - getattr(standard, key)), initial=0))
                        for key in ("c", "cn", "cp")}
    coverage["channel_id_by_index"] = grid.channel_ids
    coverage["node_id_by_index"] = grid.node_ids
    coverage["pool_name_by_index"] = grid.pool_names
    coverage["pool_opening_node_indices"] = grid.net.openings
    history = slice(issue - window + 1, issue + 1)
    arrays = {"history_channel_end_flow": water.flow[history], "history_pool_opening_flow": water.opening_flow[history],
        "closed_channel_ends": masks["channel_ends"], "closed_pool_openings": masks["pool_openings"],
        "station_names": np.array([p[0] for p in given + held]), "innovations": innovations}
    for field in ("c", "cn", "cp", "v", "vp"):
        arrays["origin_free_" + field] = getattr(before, field)
        arrays["origin_standard_" + field] = getattr(standard, field)
        arrays["origin_candidate_" + field] = getattr(candidate, field)
    result = {"schema": 1, "plan_sha256": exp.file_digest(plan_path), "event": event, "settings": cfg,
        "preparation": preparation, "flow_coverage": coverage, "graph": graph,
        "origin_maximum_state_difference_uScm": state_difference,
        "origin_state_hashes": {"free": exp.state_digest(before), "standard": exp.state_digest(standard),
                                "candidate": exp.state_digest(candidate)},
        "initialization_budget": exp.budget(warmup_budget, t0=grid.t0, dt=grid.dt, first=first, last=issue),
        "origin_analysis_inventory_change": {"standard": standard.mass() - before.mass(), "candidate": candidate.mass() - before.mass()},
        "analysis": analysis.log, "not_placed": missing,
        "water_sha256": {key: exp.array_digest(getattr(water, key)) for key in ("flow", "volume", "pool_volume", "opening_flow", "qext")},
        "observation_coverage": exp.observation_coverage(given + held, verification, grid, origin, last, cfg["window_h"]),
        "code_sha256": {Path(p).name: exp.file_digest(Path(p)) for p in
                         (__file__, transport.__file__, connectivity.__file__, diag.__file__, exp.__file__)}}
    if not any(value > 0 for value in state_difference.values()):
        result["classification"] = "Applied state unchanged: no candidate forecast scored."
    else:
        result["classification"] = "Fixed exploratory hydraulic-isolation candidate on historical mixed-source forcing."
        result["branches"] = {}
        for name, state in (("free", before), ("standard", standard), ("candidate", candidate)):
            print("Forecasting " + name, flush=True)
            records, predictions, final, check = qd.run(water, src, grid, issue, last, given + held,
                every=900 // grid.dt, start=snapshot(state))
            arrays[name], arrays["records"] = predictions, records
            result["branches"][name] = {"budget": exp.budget(check, t0=grid.t0, dt=grid.dt, first=issue, last=last),
                "prediction_sha256": exp.array_digest(predictions), "final_state_sha256": exp.state_digest(final)}
        arrays["verification"] = verification[records]
        for name in ("standard", "candidate"):
            result["branches"][name].update(diag.scores(records, arrays[name], arrays["free"], verification,
                grid, origin, given + held, len(given), cfg["min_share"]))
        if reference is not None:
            ref_data = json.loads(reference.read_bytes())
            if exp.file_digest(reference.with_suffix(".npz")) != ref_data["quarter_hour_arrays"]["sha256"]:
                raise ValueError("reference trace hash differs")
            with np.load(reference.with_suffix(".npz"), allow_pickle=False) as ref:
                ir = np.searchsorted(ref["free_records"], records)
                ia = np.searchsorted(ref["branch_records"], records)
                result["reference_pointwise_parity"] = {"free": bool(np.array_equal(ref["free"][ir], arrays["free"])),
                    "standard": bool(np.array_equal(ref["standard"][ia], arrays["standard"]))}
            result["reference_sha256"] = exp.file_digest(reference)
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output.with_suffix(".npz"), **arrays)
    result["trace_sha256"] = exp.file_digest(output.with_suffix(".npz"))
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    if not all(result.get("reference_pointwise_parity", {"not_required": True}).values()):
        raise ValueError("standard parity failed; failure retained, do not interpret candidate")
    print(json.dumps({"graph": graph, "state_change": state_difference,
        "scores": {name: value.get("aggregate") for name, value in result.get("branches", {}).items()}}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "event", "frozen", "output"):
        parser.add_argument(name, type=str if name == "event" else Path)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    replay(args.plan, args.event, args.frozen, args.output, args.reference)
