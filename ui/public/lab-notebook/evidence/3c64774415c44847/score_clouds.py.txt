"""Audit the final cloud stage and preserve every policy/seed comparison."""
from __future__ import annotations

import argparse
import itertools
import json
import math
import statistics
from pathlib import Path

from run_clouds import legacy_rows
from run_restarts import rows, sha

LEDGER = ("in_water", "canal_in_water", "canal_exported", "network_to_sea", "mesh_to_sea", "exported", "diverted", "lost_at_join", "unsupported_at_join")
POLICIES = ("legacy", "adaptive_1cm", "adaptive_1mm")


def fractions(row):
    bay, coast = row["meshes"]
    gate = row["golden_gate"]
    result = {"current_outside_gate": bay["in_water"] - bay["inside_mouth"] + coast["in_water"],
              "coast_current": coast["in_water"], "delta_current": row["networks"][0]["in_water"],
              "stored_fraction": sum(sum(m["diagnostics"]["stored_mass"]) for m in row["meshes"])}
    for place in ("san_pablo", "suisun_carquinez"):
        result[place + "_current"] = gate["now_" + place]
        result[place + "_ever"] = gate["ever_" + place]
    for name in ("ever_exited", "ever_returned"):
        result[name] = gate[name]
    assert all(math.isfinite(value) and 0 <= value <= 4096 for value in result.values())
    return {key: value / 4096 for key, value in result.items()}


def difference(left, right):
    values = [100 * (a - b) for a, b in zip(left, right)]
    return {"mean_absolute_pp": statistics.mean(map(abs, values)), "mean_signed_pp": statistics.mean(values),
            "maximum_absolute_pp": max(map(abs, values)), "signed_at_hours_pp": {str(h): values[h-1] for h in (72, 168, 336)}}


def score(root):
    receipt = json.loads((root / "execution.json").read_text())
    assert receipt["success"] and len(receipt["cases"]) == 18
    assert sha(root / "plan.json") == receipt["plan_sha256"]
    assert sha(root / "executed-run.py") == receipt["executed_source_sha256"]
    assert sha(root / "run_restarts.py") == receipt["helper_source_sha256"]
    assert sha(root / "native_resource.py") == receipt["resource_source_sha256"]
    curves, diagnostics, resources = {}, {}, {}
    parity_rows = 0
    maximum_mass_error = 0.0
    for case in receipt["cases"]:
        name = case["name"]
        spath, opath, lpath, rpath = (root / "specs" / (name + ".json"), root / "runs" / (name + ".jsonl"),
                                    root / "runs" / (name + ".log"), root / "runs" / (name + "-resources.json"))
        assert [sha(p) for p in (spath, opath, lpath, rpath)] == [case[k] for k in ("spec_sha256", "output_sha256", "log_sha256", "resources_sha256")]
        spec = json.loads(spath.read_text())
        assert spec["storage"] and spec["parcels"] == 4096 and spec["advection_tolerance_m_per_60s"] == case["tolerance"]
        original = json.loads((root / "reference" / (case["reference_name"] + ".json")).read_text())
        clean = dict(spec)
        clean.pop("advection_tolerance_m_per_60s")
        assert clean == original
        data = rows(opath)
        assert len(data) == 336
        previous = None
        for h, row in enumerate(data, 1):
            assert row["hours"] == h and row["t"] == spec["start"] + h * 3600
            assert row["released"] == 4096
            assert all(math.isfinite(row[k]) and row[k] >= 0 for k in LEDGER)
            error = max(abs(sum(row[k] for k in LEDGER) - 4096), abs(row["accounted"] - 4096))
            maximum_mass_error = max(maximum_mass_error, error)
            assert error <= 1e-6 and row["lost_at_join"] == row["unsupported_at_join"] == 0
            assert abs(sum(m["in_water"] for m in row["meshes"]) + sum(n["in_water"] for n in row["networks"]) - row["in_water"] - row["canal_in_water"]) <= 1e-6
            g = row["golden_gate"]
            assert g["sample_s"] == 300 and 0 <= g["ever_returned"] <= g["ever_exited"] <= 4096
            if previous:
                assert all(g[k] >= previous[k] for k in ("ever_returned", "ever_exited", "exit_crossings", "return_crossings"))
            previous = g
            for m in row["meshes"]:
                assert 0 <= m["inside_mouth"] <= m["in_water"] <= 4096
                d, a = m["diagnostics"], m["advection"]
                for key in ("center_xy", "covariance_xy", "y_quantiles", "stored_mass", "stored_water"):
                    assert all(math.isfinite(value) for value in d[key])
                assert sum(d["stored_mass"]) <= m["in_water"]
                assert all(value >= 0 for value in d["stored_mass"] + d["stored_water"])
                assert a["attempted"] == a["completed"] + sum(a[k] for k in ("boundary_fallback", "dry_fallback", "missing_field_fallback", "exhausted_fallback"))
                assert a["max_accepted_error_ratio"] <= 1
        if case["policy"] == "legacy":
            assert legacy_rows(data) == rows(root / "reference" / (case["reference_name"] + ".jsonl"))
            parity_rows += 336
        key = (case["site"], case["seed"], case["policy"])
        assert key not in curves
        curves[key] = [fractions(row) for row in data]
        diagnostics[name] = [{**m["advection"], "completed_fraction": m["advection"]["completed"] / m["advection"]["attempted"] if m["advection"]["attempted"] else None} for m in data[-1]["meshes"]]
        resources[name] = json.loads(rpath.read_text())
    assert parity_rows == 2016
    comparisons, means = [], []
    for site in ("richmond_deep", "chipps"):
        mean = {policy: {metric: [statistics.mean(curves[site, seed, policy][hour][metric] for seed in (2027, 2028, 2029)) for hour in range(336)]
                         for metric in curves[site, 2027, policy][0]} for policy in POLICIES}
        means.append({"site": site, "hours": list(range(1, 337)), "policies": mean})
        for left, right in itertools.combinations(POLICIES, 2):
            # Signed results consistently express right minus left.
            comparisons.append({"site": site, "right_minus_left": [right, left],
                                "three_seed_mean": {metric: difference(mean[right][metric], mean[left][metric]) for metric in mean[left]},
                                "individual_seeds": {str(seed): {metric: difference([row[metric] for row in curves[site, seed, right]], [row[metric] for row in curves[site, seed, left]]) for metric in mean[left]} for seed in (2027, 2028, 2029)}})
    cost = []
    for site in ("richmond_deep", "chipps"):
        for policy in POLICIES:
            cpu = [resources[f"{site}-{seed}-{policy}"]["user_s"] + resources[f"{site}-{seed}-{policy}"]["system_s"] for seed in (2027, 2028, 2029)]
            ratios = [cpu[i] / (resources[f"{site}-{seed}-legacy"]["user_s"] + resources[f"{site}-{seed}-legacy"]["system_s"]) for i, seed in enumerate((2027, 2028, 2029))]
            cost.append({"site": site, "policy": policy, "cpu_s_each": cpu, "paired_cpu_ratios": ratios, "mean_cpu_ratio": statistics.mean(ratios)})
    return {"success": True, "cases": 18, "hourly_ledgers": 6048, "exact_legacy_rows": parity_rows,
            "maximum_mass_error": maximum_mass_error, "comparisons": comparisons, "three_seed_mean_curves": means,
            "advection_diagnostics": diagnostics, "resources": resources, "cost": cost,
            "interpretation": "Development numerical tolerance and policy comparisons. No arm is truth; faster flushing is not observed improvement. All hourly moments, quantiles and tagged snapshots remain in raw records.",
            "execution_sha256": sha(root / "execution.json"), "scorer_sha256": sha(__file__)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = score(args.root)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: result[k] for k in ("success", "cases", "hourly_ledgers", "exact_legacy_rows", "maximum_mass_error", "cost")}))


if __name__ == "__main__":
    main()
