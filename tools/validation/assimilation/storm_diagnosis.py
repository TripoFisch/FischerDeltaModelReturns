"""Diagnose and replay fixed storm-salinity sensitivities on identical own water."""
from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
import json
import math
from pathlib import Path
import sqlite3
from statistics import mean


def decomposition(row):
    """An algebraic error decomposition; it does not attribute physical cause."""
    free = row["free"] - row["measured"]
    increment = row["assimilated"] - row["free"]
    corrected = row["assimilated"] - row["measured"]
    change = abs(corrected) - abs(free)
    if abs(change) < 1e-12:
        kind = "unchanged"
    elif change < 0:
        kind = "improved"
    elif free * increment >= 0:
        kind = "reinforces_free_error"
    else:
        kind = "overshoot"
    return {**row, "free_bias": free, "increment": increment, "corrected_bias": corrected,
            "absolute_error_change": change, "classification": kind}


def diagnose(rows):
    rows = [decomposition(r) for r in rows if r.get("group", "held_out") == "held_out"]
    by_station = {}
    for name in dict.fromkeys(r["gauge"] for r in rows):
        station = [r for r in rows if r["gauge"] == name]
        late = [r for r in station if r["lead_day"] >= 7]
        by_station[name] = {"counts": dict(Counter(r["classification"] for r in station)),
                            "week2_mean_free_bias": mean(r["free_bias"] for r in late) if late else None,
                            "week2_mean_increment": mean(r["increment"] for r in late) if late else None}
    return {"station_days": len(rows), "counts": dict(Counter(r["classification"] for r in rows)),
            "by_station": by_station, "rows": rows,
            "interpretation": "Error algebra only: wrong-sign increments do not identify boundary, advection or observation errors by themselves."}


def experiment_module():
    path = Path(__file__).with_name("forecast_origin.py")
    spec = importlib.util.spec_from_file_location("storm_forecast_origin", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scores(records, predictions, free, verification, grid, origin, points, given_count, min_share):
    import numpy as np
    from fdmr_runner import assimilation as a
    dates = grid.t0 + records * grid.dt
    rows, quarter = [], {}
    for j, point in enumerate(points):
        daily = a.daily_errors(dates, predictions[:, j], free[:, j], verification[records, j], origin, 14, min_share)
        group = "given" if j < given_count else "held_out"
        for row in daily:
            select = ((dates > origin + row["lead_day"] * a.DAY) &
                      (dates <= origin + (row["lead_day"] + 1) * a.DAY) &
                      np.isfinite(verification[records, j]) & np.isfinite(predictions[:, j]) & np.isfinite(free[:, j]))
            rows.append({"gauge": point[0], "group": group, **row, "samples": int(select.sum())})
        valid = (dates > origin) & np.isfinite(verification[records, j]) & np.isfinite(predictions[:, j]) & np.isfinite(free[:, j])
        measures = {"samples": int(valid.sum()), "group": group}
        for key, values in (("free", free[:, j]), ("assimilated", predictions[:, j])):
            error = values[valid] - verification[records[valid], j]
            measures[key] = {"mae": float(np.mean(abs(error))), "rmse": float(np.sqrt(np.mean(error**2))),
                             "bias": float(np.mean(error))} if len(error) else None
        quarter[point[0]] = measures
    held = [r for r in rows if r["group"] == "held_out"]
    aggregate = {}
    for key in ("free", "assimilated"):
        aggregate[key] = {"absolute_mae": mean(abs(r[key] - r["measured"]) for r in held),
                          "relative_mae": mean(abs(r[key] - r["measured"]) / r["measured"] for r in held if r["measured"] > 0)}
    return {"rows": rows, "held_out_by_day": a.summarise(held, 14), "aggregate": aggregate,
            "quarter_hour_by_station": quarter, "decomposition": diagnose(held)}


def compare(water, src, grid, first, last, initial, origin, settings, variants, given, held,
            analysis_obs, verification):
    """One free branch, one immutable saved state, independent analysis branches."""
    import numpy as np
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation, along_channels, snapshot
    from fdmr_runner import assimilation as a
    exp = experiment_module()
    issue = qd.record_of(grid, origin)
    if grid.t0 + issue * grid.dt != origin or not first < issue < last or a.STEP % grid.dt:
        raise ValueError("exact interior origin and quarter-hour sample grid required")
    every = int(a.STEP // grid.dt)
    window = int(max(v["window_h"] for v in variants) * 3600 // grid.dt)
    branch = first + ((issue - window - every - first) // every) * every
    if branch < first:
        raise ValueError("insufficient analysis history")
    analysis_obs = np.array(analysis_obs, copy=True)
    analysis_obs[issue + 1:] = np.nan
    saved = {first: snapshot(initial)} if branch == first else {}
    initial_hash = exp.state_digest(initial)

    def keep(record, tr, *_):
        if record == branch:
            saved[record] = snapshot(tr)

    points = given + held
    print("Running common free transport", flush=True)
    rec, free, free_final, free_check = qd.run(water, src, grid, first, last, points, every=every,
                                              start=snapshot(initial), tally=keep)
    restart = saved[branch]
    restart_hash = exp.state_digest(restart)
    result = {"pairing": {"initial_state_sha256": initial_hash, "branch_state_sha256": restart_hash,
                           "branch_record": branch, "analysis_observation_cutoff": origin},
              "free_mass_check": exp.budget(free_check, t0=grid.t0, dt=grid.dt, first=first, last=last),
              "free_final_state_sha256": exp.state_digest(free_final), "variants": {}}
    distance = along_channels(grid.net, [(int(p[1]), float(p[2])) for p in held])
    result["withheld_boundary_distances_m"] = {p[0]: {str(grid.node_ids[n]): float(distance["nodes"][j, n])
                                                           for n in src.boundary} for j, p in enumerate(held)}
    arrays = {"free_records": rec, "free": free, "verification": verification[rec],
              "station_names": np.array([p[0] for p in points])}
    for n, values in src.boundary.items():
        arrays[f"boundary_ec_node_{grid.node_ids[n]}"] = values[rec]
    for j, p in enumerate(points):
        arrays[f"station_channel_flow_{j}"] = water.flow[rec, int(p[1]), :]

    class TracedAnalysis(Assimilation):
        def analyse(self, record, tr):
            before = [float(tr.at(p[1], p[2])) for p in points]
            entry = super().analyse(record, tr)
            entry["instantaneous_points"] = [{"name": p[0], "before": before[j],
                                                "after": float(tr.at(p[1], p[2]))} for j, p in enumerate(points)]
            return entry

    for variant in variants:
        cfg = {**settings, **variant}
        print("Running fixed sensitivity " + variant["name"], flush=True)
        analysis = TracedAnalysis(grid.net, given, analysis_obs, [issue], int(cfg["window_h"] * 3600 // grid.dt),
                                  cfg["length_m"], cfg["error_ratio"], cfg["space"], cfg["min_share"],
                                  math.log(cfg["max_factor"]), base=cfg["base"])
        rr, values, final, check = qd.run(water, src, grid, branch, last, points, every=every,
                                         start=snapshot(restart), assimilate=analysis)
        indices = np.searchsorted(rec, rr)
        if np.any(indices >= len(rec)) or not np.array_equal(rec[indices], rr):
            raise ValueError("branch sampling differs")
        if not np.array_equal(free[indices[rr < issue]], values[rr < issue]):
            raise ValueError("branch differs before the analysis")
        if exp.state_digest(restart) != restart_hash or exp.state_digest(initial) != initial_hash:
            raise ValueError("a branch mutated a saved state")
        result["variants"][variant["name"]] = {
            "settings": cfg, "analysis": analysis.log,
            "prediction_sha256": exp.array_digest(values), "final_state_sha256": exp.state_digest(final),
            "mass_check": exp.budget(check, t0=grid.t0, dt=grid.dt, first=branch, last=last),
            **scores(rr, values, free[indices], verification, grid, origin, points, len(given), settings["min_share"])}
        arrays[variant["name"]] = values
        arrays["branch_records"] = rr
    result["pairing"]["identical_before_analysis"] = True
    return result, arrays


def replay(plan_path, event_name, frozen, output):
    import numpy as np
    from fdmr_runner import assimilation as a, delta
    exp = experiment_module()
    plan = json.loads(plan_path.read_text())
    event = next(e for e in plan["events"] if e["name"] == event_name)
    origin, end = exp.utc_stamp(event["origin"]), exp.utc_stamp(event["end"])
    region, run = frozen / "region", frozen / "run"
    settings = a.settings(delta.load(region))
    if any(settings[k] != v for k, v in plan["common"].items()):
        raise ValueError("frozen settings differ from prespecified common settings")
    water, src, grid, first, last, initial, preparation = exp.own_water(
        region, run, run / "qual_ec.inp", 21, origin, end=end, warmup_days=plan["warmup_days"],
        dsstool=frozen / "runtime/dsstool")
    given, ge, missing = a.points(settings["stations"], grid, run / "qual_ec.inp")
    held, he, missing_h = a.points(settings["held_out"], grid, run / "qual_ec.inp")
    if missing_h:
        raise ValueError("a fixed withheld station cannot be placed")
    a.check_apart(given, ge, held, he)
    store = exp.Readings(sqlite3.connect((frozen / "gauges.sqlite").as_uri() + "?mode=ro", uri=True))
    try:
        verification = a.observed(store, ge + he, grid, last)
        obs = a.observed(store, ge, grid, last, through=origin)
    finally:
        store.db.close()
    water_hash = {name: exp.array_digest(getattr(water, name)) for name in ("flow", "volume", "pool_volume", "opening_flow", "qext")}
    result, arrays = compare(water, src, grid, first, last, initial, origin, settings,
                             plan["variants"], given, held, obs, verification)
    if water_hash != {name: exp.array_digest(getattr(water, name)) for name in water_hash}:
        raise ValueError("shared water mutated")
    result.update({"schema": 1, "event": event, "plan_sha256": exp.file_digest(plan_path),
                   "preparation": preparation, "water_sha256": water_hash,
                   "analysis_observation_sha256": exp.array_digest(obs), "not_placed": missing,
                   "observation_coverage": exp.observation_coverage(given + held, verification, grid, origin, last, 25),
                   "code_sha256": {"storm_diagnosis.py": exp.file_digest(Path(__file__)),
                                   "forecast_origin.py": exp.file_digest(Path(exp.__file__))},
                   "forcing_class": plan["forcing"], "selection": plan["selection"]})
    output.parent.mkdir(parents=True, exist_ok=True)
    array_path = output.with_suffix(".npz")
    np.savez_compressed(array_path, **arrays)
    result["quarter_hour_arrays"] = {"path": str(array_path), "sha256": exp.file_digest(array_path)}
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v["aggregate"] for k, v in result["variants"].items()}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    diagnostic = sub.add_parser("diagnose")
    diagnostic.add_argument("input", type=Path)
    diagnostic.add_argument("output", type=Path)
    run = sub.add_parser("replay")
    for name in ("plan", "event", "frozen", "output"):
        run.add_argument(name, type=str if name == "event" else Path)
    args = parser.parse_args()
    if args.command == "diagnose":
        data = json.loads(args.input.read_text())
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(diagnose(data.get("held_out_rows", data.get("rows", []))), indent=2) + "\n")
    else:
        replay(args.plan, args.event, args.frozen, args.output)
