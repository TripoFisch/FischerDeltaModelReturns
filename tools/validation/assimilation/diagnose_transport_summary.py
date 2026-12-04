"""Summarize every fixed salinity component, retaining numerical interactions."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(raw_path, reference_path):
    data = json.loads(raw_path.read_bytes())
    if not all(data["baseline_pointwise_parity"].values()):
        raise ValueError("baseline parity failed; no component interpretation permitted")
    if sha(raw_path.with_suffix(".npz")) != data["trace_sha256"]:
        raise ValueError("attribution trace hash mismatch")
    if sha(reference_path) != data["reference_sha256"] or sha(reference_path.with_suffix(".npz")) != data["reference_trace_sha256"]:
        raise ValueError("reference changed")
    with np.load(raw_path.with_suffix(".npz"), allow_pickle=False) as arrays, np.load(reference_path.with_suffix(".npz"), allow_pickle=False) as reference:
        origin = int(datetime.fromisoformat(data["plan"]["event"]["origin"].replace("Z", "+00:00")).timestamp())
        prep = data["preparation"]
        dt = (prep["window_end"] - prep["window_start"]) / arrays["records"][-1]
        hours = (prep["window_start"] + arrays["records"] * dt - origin) / 3600
        if not np.all(np.diff(hours) == .25) or hours[0] != .25 or hours[-1] != 336:
            raise ValueError("expected complete quarter-hour 14-day forecast support")
        initial_record = np.flatnonzero(prep["window_start"] + reference["free_records"] * dt == origin)
        if len(initial_record) != 1 or not np.array_equal(arrays["station_names"], reference["station_names"]):
            raise ValueError("reference origin or stations differ")
        initial_free = reference["free"][initial_record[0]]
        held = list(dict.fromkeys(row["gauge"] for row in data["branches"]["full_1.0"]["rows"] if row["group"] == "held_out"))
        output = {"schema": 1, "raw_result_sha256": sha(raw_path), "trace_sha256": data["trace_sha256"],
            "reference_sha256": data["reference_sha256"], "reference_trace_sha256": data["reference_trace_sha256"],
            "plan": data["plan"], "plan_sha256": data["plan_sha256"], "code_sha256": data["code_sha256"],
            "summarizer_sha256": sha(Path(__file__)), "baseline_pointwise_parity": data["baseline_pointwise_parity"],
            "initial_partition_inventory_residual_uScm_m3": data["initial_partition_inventory_residual_uScm_m3"],
            "free_budget": data["free_budget"], "branches": {}, "stations": {},
            "observation_coverage": data["observation_coverage"], "ground_wetness": prep["ground_wetness"],
            "interpretation": "Paired counterfactual responses on identical prescribed water/boundaries; TVD interactions retained, not assumed to be exactly additive tagged tracers. Component-only states are diagnostics, not proposed production candidates."}
        for label, branch in data["branches"].items():
            output["branches"][label] = {key: branch[key] for key in (
                "component", "amplitude", "initial_increment_inventory_uScm_m3", "prediction_sha256",
                "final_state_sha256", "budget", "paired_budget_difference", "aggregate", "held_out_by_day")}
            output["branches"][label]["held_out_rows"] = [r for r in branch["rows"] if r["group"] == "held_out"]
        for name in held:
            j = list(arrays["station_names"]).index(name)
            station = {}
            for amplitude in data["plan"]["amplitudes"]:
                key = str(amplitude)
                full_name = "full_" + key
                full = (arrays[full_name][:, j] - arrays["free"][:, j]) / amplitude
                parts = {part: (arrays[part + "_" + key][:, j] - arrays["free"][:, j]) / amplitude
                         for part in data["plan"]["components"]}
                low, high = int(np.argmin(full)), int(np.argmax(full))
                station[key] = {"superposition": data["superposition"][key][name],
                    "initial_full_increment_uScm": (data["branches"][full_name]["initial_station_ec_uScm"][j] - initial_free[j]) / amplitude,
                    "full_minimum": {"hours": float(hours[low]), "response_uScm": float(full[low]),
                                     "components_uScm": {p: float(v[low]) for p, v in parts.items()},
                                     "full_minus_component_sum_uScm": float(full[low] - sum(v[low] for v in parts.values()))},
                    "full_maximum": {"hours": float(hours[high]), "response_uScm": float(full[high])},
                    "components": {p: {"mean_first_week_uScm": float(v[hours <= 168].mean()),
                                        "mean_second_week_uScm": float(v[hours > 168].mean()),
                                        "minimum_uScm": float(v.min()), "minimum_hours": float(hours[np.argmin(v)]),
                                        "maximum_uScm": float(v.max()), "maximum_hours": float(hours[np.argmax(v)])}
                                   for p, v in parts.items()}}
            output["stations"][name] = station
            hourly = (hours % 1) == 0
            full = arrays["full_1.0"][:, j] - arrays["free"][:, j]
            components = {part: arrays[part + "_1.0"][:, j] - arrays["free"][:, j]
                          for part in data["plan"]["components"]}
            initial = {part: data["branches"][part + "_1.0"]["initial_station_ec_uScm"][j] - initial_free[j]
                       for part in ("full", *components)}
            station["hourly_trace"] = {"hours": [0.] + hours[hourly].tolist(), "full": [initial["full"]] + full[hourly].tolist(),
                **{part: [initial[part]] + values[hourly].tolist() for part, values in components.items()},
                "interaction": [initial["full"] - sum(initial[part] for part in components)] + (full - sum(components.values()))[hourly].tolist(),
                "sampling": "Origin followed by every fourth retained quarter-hour sample, at the exact hour; future extrema above use every quarter hour."}
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "reference", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = summarize(args.raw, args.reference)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
