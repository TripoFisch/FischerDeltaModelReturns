"""Retain fixed connectivity outcomes and the declared transfer gate."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(path):
    raw = json.loads(path.read_bytes())
    if sha(path.with_suffix(".npz")) != raw["trace_sha256"]:
        raise ValueError("retained connectivity trace hash differs")
    if not all(raw.get("reference_pointwise_parity", {"not_required": True}).values()):
        raise ValueError("standard reference parity failed")
    report = {"event": raw["event"], "raw_result_sha256": sha(path), "trace_sha256": raw["trace_sha256"],
              "plan_sha256": raw["plan_sha256"], "code_sha256": raw["code_sha256"],
              "classification": raw["classification"], "graph": raw["graph"], "flow_coverage": raw["flow_coverage"],
              "origin_maximum_state_difference_uScm": raw["origin_maximum_state_difference_uScm"],
              "origin_analysis_inventory_change": raw["origin_analysis_inventory_change"],
              "observation_coverage": raw["observation_coverage"],
              "ground_wetness": raw["preparation"]["ground_wetness"],
              "reference_pointwise_parity": raw.get("reference_pointwise_parity"),
              "origin_state_hashes": raw["origin_state_hashes"]}
    if "branches" not in raw:
        report["forecast_scored"] = False
        return report
    branches = {}
    cohorts = []
    for name in ("standard", "candidate"):
        branch = raw["branches"][name]
        rows = [r for r in branch["rows"] if r["group"] == "held_out"]
        cohorts.append([(r["gauge"], r["lead_day"], r["samples"], r["measured"], r["free"]) for r in rows])
        stations = {g: mean(abs(r["assimilated"] - r["measured"]) for r in rows if r["gauge"] == g)
                    for g in dict.fromkeys(r["gauge"] for r in rows)}
        branches[name] = {key: branch[key] for key in ("aggregate", "held_out_by_day", "budget", "prediction_sha256")}
        branches[name].update({"held_out_rows": rows, "station_mae_uScm": stations,
                              "quarter_hour_by_station": {k: v for k, v in branch["quarter_hour_by_station"].items() if v["group"] == "held_out"}})
    if cohorts[0] != cohorts[1]:
        raise ValueError("candidate and standard score different cohorts")
    standard, candidate = branches["standard"], branches["candidate"]
    gate = {"aggregate_no_worse": all(candidate["aggregate"]["assimilated"][key] <= standard["aggregate"]["assimilated"][key]
                                     for key in ("absolute_mae", "relative_mae")),
            "any_aggregate_improvement": any(candidate["aggregate"]["assimilated"][key] < standard["aggregate"]["assimilated"][key]
                                             for key in ("absolute_mae", "relative_mae")),
            "station_deteriorations_over_2percent": [g for g, value in candidate["station_mae_uScm"].items()
                                                   if value > 1.02 * standard["station_mae_uScm"][g]]}
    report.update({"forecast_scored": True, "branches": branches, "declared_event_gate": gate,
                   "absolute_mae_change_uScm": candidate["aggregate"]["assimilated"]["absolute_mae"] - standard["aggregate"]["assimilated"]["absolute_mae"],
                   "relative_mae_change": candidate["aggregate"]["assimilated"]["relative_mae"] - standard["aggregate"]["assimilated"]["relative_mae"]})
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("results", nargs="+", type=Path)
    args = parser.parse_args()
    events = [summarize(path) for path in args.results]
    expected = {"storm_nov17", "oct03", "nov02"}
    gates = [event.get("declared_event_gate") for event in events]
    complete = {event["event"]["name"] for event in events} == expected and all(gates)
    passed = complete and all(g["aggregate_no_worse"] and not g["station_deteriorations_over_2percent"] for g in gates) and any(g["any_aggregate_improvement"] for g in gates)
    result = {"schema": 1, "events": events, "declared_reserve_gate_passed": bool(passed),
              "gate_completeness": bool(complete), "summarizer_sha256": sha(Path(__file__)),
              "interpretation": "Graph mechanics and predictive scores are separate. Zero prior flow does not prove zero state-error covariance. No default or production assimilation change is implied."}
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
