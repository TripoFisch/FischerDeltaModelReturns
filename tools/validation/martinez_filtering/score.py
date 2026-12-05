"""Score all fixed Martinez branches on shared support; never select a threshold."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


HERE = Path(__file__).resolve().parent
run = module(HERE/"run.py", "martinez_score_run")
matched = module(HERE.parent/"salinity_matched_reference/score.py", "martinez_matched_metrics")


def material_change(baseline, candidate):
    delta = candidate-baseline
    gate = max(1., .01*baseline)
    return {"delta": delta, "relative_change": delta/baseline if baseline else None,
        "material_threshold": gate, "verdict": "material_improvement" if delta <= -gate else
        "material_harm" if delta >= gate else "smaller_change"}


def comparison(rows, regions, aggregate, baseline, candidate):
    result = matched.harms(rows, baseline, candidate)
    material = []
    for station, row in rows.items():
        a = row["daily"][baseline]["daily_mean"]
        b = row["daily"][candidate]["daily_mean"]
        if a["n"]:
            material.append({"station": station, **material_change(a["mae"], b["mae"])})
    result["material_station_changes"] = material
    result["material_station_counts"] = {key: sum(row["verdict"] == key for row in material)
                                         for key in ("material_improvement", "material_harm", "smaller_change")}
    result["aggregate"] = material_change(aggregate[baseline]["daily_mean"]["mae"], aggregate[candidate]["daily_mean"]["mae"])
    result["regions"] = {key: material_change(values[baseline]["daily_mean"]["mae"], values[candidate]["daily_mean"]["mae"])
                         for key, values in regions.items()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    declaration = json.loads((args.out/"declaration.json").read_text())
    plan, signature = declaration["plan"], run.digest(declaration)
    complete = json.loads((args.out/"complete.json").read_text())
    if complete["signature"] != signature or complete["completed_events"] != [event["name"] for event in plan["events"]]:
        raise ValueError("all declared cases must complete before interpretation")
    run.prior.unchanged(declaration["sha256"])
    qa = json.loads((args.out/"quality-decisions.json").read_text())
    if qa["signature"] != signature or run.sha(args.out/"prepared-boundaries.npz") != qa["arrays_sha256"]:
        raise ValueError("prepared source/QC artifact changed")
    model_names = plan["branches"]+["raw_qual", "archive_prescribed"]
    panel_names = {"model_only": model_names, "causal_baselines": model_names+["persistence", "preceding_25h_mean", "previous_24h_repeat"]}
    results, support = {}, {}
    pairs = [("frozen_control", name) for name in plan["branches"] if name != "frozen_control"]
    pairs += [tuple(pair) for pair in plan["controls"]["causal_contrasts"]]
    pairs = list(dict.fromkeys(pairs))
    for event in plan["events"]:
        name = event["name"]
        receipt = json.loads((args.out/(name+".json")).read_text())
        if receipt["signature"] != signature or run.sha(args.out/(name+".npz")) != receipt["trace_sha256"]:
            raise ValueError("case trace/signature mismatch")
        if not receipt["exact_frozen_control_parity"] or not receipt["observations_equal"]:
            raise ValueError("reference parity failed")
        if any(row["normalized_residual"] > 1e-6 or row["input_increment_reconstruction_normalized"] > 1e-9 for row in receipt["branches"].values()):
            raise ValueError("physical gate failed")
        panels = {}
        with np.load(args.out/(name+".npz")) as arrays:
            times = arrays["times"]
            expected = np.arange(run.stamp(event["origin"])+900, run.stamp(event["end"])+1, 900)
            if not np.array_equal(times, expected):
                raise ValueError("quarter-hour timestamp support changed")
            if any(not np.isfinite(arrays[key]).all() or (arrays[key] < 0).any() for key in model_names):
                raise ValueError("candidate missing/negative values cannot censor observations")
            support[name+"_times"] = times
            for panel, names in panel_names.items():
                rows, masks = {}, []
                for j, station in enumerate(plan["stations"]):
                    row, mask = matched.evaluate(times, arrays["observed"][:, j],
                        {key: arrays[key][:, j] for key in names}, arrays["archive_flow"][:, j])
                    rows[station] = row
                    masks.append(mask)
                support[name+"_"+panel+"_mask"] = np.column_stack(masks)
                aggregate = matched.aggregate(rows, plan["stations"], names)
                regions = {key: matched.aggregate(rows, stations, names) for key, stations in plan["fixed_groups"].items()}
                panels[panel] = {"stations": rows, "all_stations": aggregate, "regions": regions,
                    "contrasts": [comparison(rows, regions, aggregate, a, b) for a, b in pairs]}
            # Independent saved-input sum versus the driver receipt, with every five-minute port reversal preserved.
            for branch in plan["branches"]:
                integral = float(np.dot(arrays["martinez_qin_m3s"], arrays[branch+"_boundary_5min"])*300.)
                if integral != receipt["branches"][branch]["martinez_incoming_EC_volume"]:
                    raise ValueError("saved boundary integral differs from runtime receipt")
        results[name] = {"event": event, "panels": panels, "budgets": receipt["branches"]}
    aggregate_decisions = {}
    for candidate in plan["branches"][1:]:
        contrasts = [next(c for c in event["panels"]["model_only"]["contrasts"] if
                         c["baseline"] == "frozen_control" and c["candidate"] == candidate) for event in results.values()]
        improved = sum(c["aggregate"]["delta"] < 0 for c in contrasts)
        harmed = sum(c["aggregate"]["verdict"] == "material_harm" for c in contrasts)
        station_harms = sum(c["material_station_counts"]["material_harm"] for c in contrasts)
        region_harms = sum(row["verdict"] == "material_harm" for c in contrasts for row in c["regions"].values())
        aggregate_decisions[candidate] = {"aggregate_improved_cases": improved, "material_aggregate_harms": harmed,
            "material_station_harms": station_harms, "material_region_harms": region_harms,
            "broad_promise_gate": improved >= 3 and not harmed and station_harms <= 8 and not region_harms,
            "meaning": "Descriptive prospective-research gate only; not scientific QA or production acceptance. Range-only variants remain diagnostics."}
    np.savez_compressed(args.out/"shared-support.npz", **support)
    output = {"schema": 1, "signature": signature, "classification": plan["classification"], "events": results,
        "fixed_reporting_gates": aggregate_decisions, "support_sha256": run.sha(args.out/"shared-support.npz"),
        "postprocessing_sha256": {str(p): run.sha(p) for p in [Path(__file__), HERE.parent/"salinity_matched_reference/score.py",
                                HERE.parent/"salinity_attribution/metrics.py"]}}
    run.save(args.out/"results.json", output)
    print(json.dumps({name: event["panels"]["model_only"]["all_stations"] for name, event in results.items()}, indent=2))


if __name__ == "__main__":
    main()
