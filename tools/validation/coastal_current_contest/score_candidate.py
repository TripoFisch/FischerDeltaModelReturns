"""Add an independently admitted cubic field to the exact frozen radar panels."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import controls as c
import numpy as np
from cubic_sampler import CubicSampler
from reproduce import pairs


def decoded(value):
    high = value.astype(np.float32)
    low = (value-high.astype(float)).astype(np.float32)
    return high.astype(float)+low.astype(float)


def admission(candidate, independent, contract, plan):
    result = json.loads((candidate/"results.json").read_text())
    receipt = json.loads((independent/"admission.json").read_text())
    audit = json.loads((independent/"audit.json").read_text())
    if (result.get("support") != "full" or result.get("completed") is not True or result.get("all_gates_pass") is not True
            or result.get("solver_failures") or len(result["rows"]) != 1345
            or receipt.get("independent_continuous_pass") is not True or audit.get("pass") is not True
            or audit.get("support") != "full" or len(audit["rows"]) != 1345
            or receipt["independent_audit_sha256"] != c.sha(independent/"audit.json")
            or audit["producer_results_sha256"] != c.sha(candidate/"results.json")
            or result["plan_sha256"] != contract["candidate_plan_sha256"]
            or receipt["plan_sha256"] != result["plan_sha256"] or audit["plan_sha256"] != result["plan_sha256"]):
        raise ValueError("Full independently admitted physical screen required before radar scores")
    audited_parts = {}
    for path, expected in audit["coefficients"].items():
        name = Path(path).name
        if name.startswith("coefficients-") and name.endswith(".npz"):
            if name in audited_parts:
                raise ValueError("Ambiguous physically audited coefficient inventory")
            audited_parts[name] = expected
    actual_parts = {path.name: path for path in candidate.glob("coefficients-*.npz")}
    if not audited_parts or actual_parts.keys() != audited_parts.keys():
        raise ValueError("Candidate coefficient inventory differs from physical audit")
    for name, path in actual_parts.items():
        if c.sha(path) != audited_parts[name]:
            raise ValueError("Candidate coefficient bytes differ from physical audit")
    for name in ["series", "geometry"]:
        record = plan["frozen_inputs"][name]
        if c.sha(record["path"]) != record["sha256"]:
            raise ValueError("Frozen field/geometry changed")
    if result["input_sha256"] != plan["frozen_inputs"]["series"]["sha256"] or result["geometry_sha256"]["coast"] != plan["frozen_inputs"]["geometry"]["sha256"]:
        raise ValueError("Candidate and observation controls use different inputs")
    return {"candidate_results_sha256": c.sha(candidate/"results.json"), "physical_audit_sha256": c.sha(independent/"audit.json"),
            "admission_sha256": c.sha(independent/"admission.json"), "native_verified": False,
            "verified_coefficient_files": dict(sorted(audited_parts.items()))}


def strip_candidate(panel):
    if isinstance(panel, dict):
        return {k: strip_candidate(v) for k, v in panel.items() if not k.startswith("candidate_")}
    return panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("controls", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("independent", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--contract", type=Path, help="Separately frozen numerical-repair contract; the original declaration remains unchanged")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    contract_path = args.contract or here/"candidate-contract.json"
    plan = json.loads((here/"plan.json").read_text())
    contract = json.loads(contract_path.read_text())
    control_results = json.loads((args.controls/"results.json").read_text())
    if c.sha(args.controls/"results.json") != contract["controls_results_sha256"] or c.sha(here/"plan.json") != contract["parent_plan_sha256"]:
        raise ValueError("Declared control cohort changed")
    binding = admission(args.candidate, args.independent, contract, plan)
    geo = json.loads(Path(plan["frozen_inputs"]["geometry"]["path"]).read_text())
    with np.load(plan["frozen_inputs"]["series"]["path"]) as z:
        times, level = z["t"], np.asarray(z["coast_raw_level"], float)
    knots, bubbles, edges = {}, {}, None
    for name, expected in binding["verified_coefficient_files"].items():
        path = args.candidate/name
        if c.sha(path) != expected:
            raise ValueError("Verified candidate coefficient changed before loading")
        with np.load(path) as z:
            if edges is not None and not np.array_equal(edges, z["edges"]):
                raise ValueError("Canonical edge layout differs between coefficient parts")
            edges = z["edges"]
            for index, value in zip(z["hour_indices"], z["psi"], strict=True):
                if int(index) in knots:
                    raise ValueError("Duplicate endpoint coefficient")
                knots[int(index)] = decoded(value)
            for index, value in zip(z["interval_indices"], z["bubble"], strict=True):
                if int(index) in bubbles:
                    raise ValueError("Duplicate bubble coefficient")
                bubbles[int(index)] = decoded(value)
    if set(knots) != set(range(337)) or set(bubbles) != set(range(336)):
        raise ValueError("Complete candidate coefficient clock required")
    sampler = CubicSampler(times, np.column_stack([geo["x"], geo["y"]]), geo["triangles"], edges,
                           geo["depth_m"], level, np.zeros(level.shape, complex),
                           np.array([knots[i] for i in range(337)]), np.array([bubbles[i] for i in range(336)]))
    restored = pairs(args.controls/"restored-pairs")
    ids, weights = restored["triangle_id"], restored["weight"]
    correction = {"instantaneous": np.array([sampler.at(t, ids, weights)[0] for t in times[:-1]])}
    for kind in ["hour_centered", "preceding_hour"]:
        values = np.full(correction["instantaneous"].shape, np.nan, complex)
        for i, t in enumerate(times[1:-1], 1):
            start, end = (t-1800, t+1800) if kind == "hour_centered" else (t-3600, t)
            values[i] = sampler.mean(start, end, ids, weights)
        correction[kind] = values
    c.write(args.out/"preparation.json", {"plan_sha256": c.sha(here/"plan.json"), "contract_sha256": c.sha(contract_path),
                                         "binding": binding, "sources": {str(p): c.sha(p) for p in [Path(__file__), here/"cubic_sampler.py", here/"sampler.py", here/"controls.py"]}})
    comparison = json.loads((here.parent/"coastal_currents/plan.json").read_text())
    result = {"binding": binding, "plan_sha256": c.sha(here/"plan.json"), "contract_sha256": c.sha(contract_path),
              "scope": "Retrospective exposed control comparison; independent decoded cubic point oracle, not verified native particle transport or forecast skill", "cohorts": {}}
    for name, folder in [("legacy", "legacy-pairs"), ("restored_provider", "restored-pairs")]:
        original = pairs(args.controls/folder)
        if any(not np.array_equal(original[key], restored[key]) for key in ["triangle_id", "weight", "observation_xy"]):
            raise ValueError("Original physical observation operator changed between cohorts")
        ix = c.unique(original["t"], times[:-1], .01)
        output = {"time_operator_sensitivity": {}}
        for kind in ["primary", "instantaneous", "hour_centered", "preceding_hour"]:
            data = original.copy() if kind == "primary" else c.common_time(original, kind)
            delta = correction["instantaneous" if kind in ["primary", "instantaneous"] else kind][ix]
            for operator in ["surface2m", "top_level", "carrier"]:
                data["model_candidate_"+operator] = data["model_raw_"+operator]+delta
            panel = c.METRICS.panel(data, comparison)
            if kind == "primary":
                output["instantaneous"] = panel
            else:
                output["time_operator_sensitivity"][kind] = panel
        n, error = c.compare(control_results[name], strip_candidate(output))
        output["control_parity"] = {"scalars": n, "maximum_absolute_difference": error}
        screens = []
        for block in ["B4_held", "B5_held"]:
            for region, row in output["instantaneous"]["all_models"][block].items():
                if row["gate"] != "pass":
                    screens.append({"block": block, "region": region, "gate": "insufficient support"})
                    continue
                baseline, candidate = (row["scores"][name]["vector_rmse_mps"] for name in ["control_surface2m", "candidate_surface2m"])
                limit = 0 if region == "all" else .05
                screens.append({"block": block, "region": region, "existing_rmse": baseline, "candidate_rmse": candidate,
                                "relative_change": candidate/baseline-1, "maximum_increase": limit,
                                "gate": "pass" if candidate <= baseline*(1+limit) else "fail"})
        output["declared_screens"] = screens
        result["cohorts"][name] = output
        c.write(args.out/"results.json", result)
    # Exact common sampled additions make offline score reproduction possible;
    # the source coefficient files remain independently hash-bound above.
    (args.out/"added-vectors").mkdir()
    for start in range(0, len(times)-1, 16):
        np.savez_compressed(args.out/"added-vectors"/f"hours-{start:03d}.npz", t=times[start:start+16],
                            **{key: value[start:start+16] for key, value in correction.items()})
    result["added_vector_files"] = {p.name: {"sha256": c.sha(p), "bytes": p.stat().st_size} for p in sorted((args.out/"added-vectors").glob("*.npz"))}
    c.write(args.out/"results.json", result)
    print(json.dumps({"restored_primary": result["cohorts"]["restored_provider"]["instantaneous"]["all_models"]["all"]["all"],
                      "screens": result["cohorts"]["restored_provider"]["declared_screens"]}), flush=True)


if __name__ == "__main__":
    main()
