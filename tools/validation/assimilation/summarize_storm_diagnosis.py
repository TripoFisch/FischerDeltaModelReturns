"""Summarize fixed salinity sensitivities and their retained pointwise traces."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
from statistics import mean


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def summarize(path):
    import numpy as np
    data = json.loads(path.read_text(encoding="utf-8"))
    trace = path.with_suffix(".npz")
    if sha(trace) != data["quarter_hour_arrays"]["sha256"]:
        raise ValueError("quarter-hour trace hash changed")
    arrays = np.load(trace, allow_pickle=False)
    names = list(arrays["station_names"])
    records, branch = arrays["free_records"], arrays["branch_records"]
    indices = np.searchsorted(records, branch)
    start, end = data["preparation"]["window_start"], data["preparation"]["window_end"]
    dt = (end - start) / int(records[-1])  # Own-water records start at zero.
    origin = int(datetime.fromisoformat(data["event"]["origin"].replace("Z", "+00:00")).timestamp())
    hours = (start + branch * dt - origin) / 3600
    future = hours > 0
    dates = start + records * dt
    boundary = {key: [float(np.mean(values[(dates > origin + day * 86400) &
                                         (dates <= origin + (day + 1) * 86400)]))
                      for day in range(14)]
                for key, values in arrays.items() if key.startswith("boundary_ec_node_")}
    output = {"event": data["event"], "result_sha256": sha(path), "trace_sha256": sha(trace),
              "plan_sha256": data["plan_sha256"], "variants": {},
              "observation_coverage_25h": data["observation_coverage"],
              "not_placed": data["not_placed"], "pairing": data["pairing"],
              "free_budget": data["free_mass_check"], "water_sha256": data["water_sha256"],
              "boundary_daily_mean_ec_uScm": boundary,
              "ground_wetness": data["preparation"]["ground_wetness"],
              "boundary_distances_m": data["withheld_boundary_distances_m"]}
    for name, variant in data["variants"].items():
        rows = [r for r in variant["rows"] if r["group"] == "held_out"]
        if not np.array_equal(np.isfinite(arrays[name]), np.isfinite(arrays["free"][indices])):
            raise ValueError("variant finite masks differ")
        stations, propagation = {}, {}
        instant = {p["name"]: p for p in variant["analysis"][0]["instantaneous_points"]}
        for station in dict.fromkeys(r["gauge"] for r in rows):
            group = [r for r in rows if r["gauge"] == station]
            stations[station] = {"days": len(group), **{
                key + "_mae": mean(abs(r[key] - r["measured"]) for r in group)
                for key in ("free", "assimilated")}}
            j = names.index(station)
            increment = (arrays[name][:, j] - arrays["free"][indices, j])[future]
            h = hours[future]
            propagation[station] = {
                "instantaneous_increment_uScm": instant[station]["after"] - instant[station]["before"],
                "minimum_future_increment_uScm": float(increment.min()),
                "minimum_at_hours": float(h[np.argmin(increment)]),
                "maximum_future_increment_uScm": float(increment.max()),
                "maximum_at_hours": float(h[np.argmax(increment)]),
                "note": "Difference of physically evolved branches with identical forcing; not a tagged tracer or a uniquely identified travel path."}
        output["variants"][name] = {"settings": variant["settings"], "aggregate": variant["aggregate"],
            "held_out_rows": rows,
            "lead_days": variant["held_out_by_day"], "stations": stations,
            "quarter_hour_by_station": {n: v for n, v in variant["quarter_hour_by_station"].items() if v["group"] == "held_out"},
            "error_categories": variant["decomposition"]["counts"],
            "station_error_categories": variant["decomposition"]["by_station"],
            "increment_propagation": propagation, "analysis_gauges": variant["analysis"][0]["gauges"],
            "budget": variant["mass_check"], "prediction_sha256": variant["prediction_sha256"]}
    arrays.close()
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("results", nargs="+", type=Path)
    args = parser.parse_args()
    result = {"schema": 1, "events": [summarize(p) for p in args.results],
              "units": {"ec": "uS/cm", "relative_error": "fraction of observed daily mean",
                        "budgets": "EC times water volume, not dissolved-salt mass"},
              "lead_days": "Zero-based indices: 0 is the first full day, 13 is day fourteen.",
              "weighting": "Equal matched station-day weights; at least 48 finite quarter-hour samples per day. Quarter-hour scores retain all matched finite samples.",
              "interpretation": "Fixed exploratory sensitivities, known historical mixed-source boundaries; no as-issued or untouched-independent-validation claim."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
