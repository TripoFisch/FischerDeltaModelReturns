"""Recompute every restart error and the fixed admission gate from raw evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def point(row):
    mesh = row["meshes"][0]
    bits = mesh["diagnostics"]["coordinate_bits"][0]
    xy = [struct.unpack(">d", int(value).to_bytes(8, "big"))[0] for value in bits]
    assert xy == [mesh["x_quantiles"][0], mesh["diagnostics"]["y_quantiles"][0]]
    return xy


def score(root):
    execution = json.loads((root / "execution.json").read_text())
    assert execution["success"] and len(execution["cases"]) == 15
    assert sha(root / "plan.json") == execution["plan_sha256"]
    assert sha(root / "executed-run.py") == execution["executed_source_sha256"]
    data = {}
    exact = 0
    for case in execution["cases"]:
        name = case["name"]
        spath, opath, lpath = root / "specs" / (name + ".json"), root / "runs" / (name + ".jsonl"), root / "runs" / (name + ".log")
        assert [sha(spath), sha(opath), sha(lpath)] == [case["spec_sha256"], case["output_sha256"], case["log_sha256"]]
        spec = json.loads(spath.read_text())
        assert spec["storage"] is False and spec["parcels"] == 1
        assert spec["mesh_diffusivity"] == spec["network_dispersion"] == 0 and spec["node_diffusivity"] is False
        assert spec["end"] - spec["start"] == 21600 and "integration_step_s" not in spec
        initial = json.loads(lpath.read_text().splitlines()[0])
        assert initial["region_time"] == spec["start"]
        assert initial["native_initial"][0]["coordinate_bits"] == [spec["restart_coordinate_bits"]]
        assert all(m["time"] == spec["start"] for m in initial["native_initial"])
        assert all(not m["states"] for m in initial["native_initial"][1:])
        values = rows(opath)
        assert len(values) == 6
        for index, row in enumerate(values):
            assert row["hours"] == index + 1 and row["t"] == spec["start"] + 3600 * (index + 1)
            assert row["released"] == row["in_water"] == row["accounted"] == 1
            assert row["lost_at_join"] == row["unsupported_at_join"] == row["mesh_to_sea"] == 0
            assert row["meshes"][0]["handed_on"] == 0
            a = row["meshes"][0]["advection"]
            assert a["attempted"] == a["completed"] + sum(a[k] for k in ("boundary_fallback", "dry_fallback", "missing_field_fallback", "exhausted_fallback"))
            assert a["max_accepted_error_ratio"] <= 1
        label = name.split("-", 1)[1]
        if label in ("legacy60", "legacy15"):
            prior = rows(root / "reference" / f"restart{case['restart_h']}-{label}.jsonl")
            assert all(point(a) == point(b) for a, b in zip(values, prior))
            exact += 6
        data[case["restart_h"], label] = values
    assert exact == 36
    panels = []
    for hour in (48, 72, 120):
        reference = {"3.75": data[hour, "legacy3p75"], "7.5": rows(root / "reference" / f"restart{hour}-legacy7.5.jsonl")}
        errors = {ref: {label: [math.dist(point(row), point(target)) for row, target in zip(data[hour, label], values)]
                        for label in ("legacy60", "legacy15", "adaptive_1cm", "adaptive_1mm")}
                  for ref, values in reference.items()}
        diagnostics = {label: data[hour, label][-1]["meshes"][0]["advection"] for label in ("adaptive_1cm", "adaptive_1mm")}
        panels.append({"restart_h": hour, "hours_after_restart": [1, 2, 3, 4, 5, 6],
                       "xy": {label: [point(row) for row in data[hour, label]] for label in ("legacy60", "legacy15", "legacy3p75", "adaptive_1cm", "adaptive_1mm")},
                       "legacy7p5_xy": [point(row) for row in reference["7.5"]], "errors_m": errors,
                       "final_advection_diagnostics": diagnostics})
    comparisons = {}
    for label in ("adaptive_1cm", "adaptive_1mm"):
        references = {}
        for ref in ("3.75", "7.5"):
            baseline = [p["errors_m"][ref]["legacy60"][-1] for p in panels]
            candidate = [p["errors_m"][ref][label][-1] for p in panels]
            rms = lambda x: math.sqrt(sum(v * v for v in x) / len(x))
            references[ref] = {"baseline_endpoint_rms_m": rms(baseline), "candidate_endpoint_rms_m": rms(candidate),
                               "at_least_twofold_improvement": 2 * rms(candidate) <= rms(baseline),
                               "no_window_over_25_percent_worse": all(a <= 1.25 * b for a, b in zip(candidate, baseline))}
        exhaustion = sum(p["final_advection_diagnostics"][label]["exhausted_fallback"] for p in panels)
        comparisons[label] = {"references": references, "exhausted_fallbacks": exhaustion,
                              "numerical_gate": exhaustion == 0 and all(r["at_least_twofold_improvement"] and r["no_window_over_25_percent_worse"] for r in references.values())}
    return {"success": True, "cases": 15, "ledgers": 90, "exact_default_off_continuation_points": exact,
            "panels": panels, "comparisons": comparisons,
            "larger_stage_numerical_admission": comparisons["adaptive_1mm"]["numerical_gate"],
            "interpretation": "Admission is only to further numerical research, also conditional on manufactured/source gates. Neither numerical reference is truth; no production or forecast-skill promotion.",
            "execution_sha256": sha(root / "execution.json"), "scorer_sha256": sha(__file__)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = score(args.root)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: result[k] for k in ("cases", "ledgers", "exact_default_off_continuation_points", "comparisons", "larger_stage_numerical_admission")}))


if __name__ == "__main__":
    main()
