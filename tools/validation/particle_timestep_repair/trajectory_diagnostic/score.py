"""Reproduce restart errors and perturbation growth from retained native ledgers."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def point(row):
    mesh = row["meshes"][0]
    xy = np.array([mesh["x_quantiles"][0], mesh["diagnostics"]["y_quantiles"][0]])
    if "coordinate_bits" in mesh["diagnostics"]:
        bits = mesh["diagnostics"]["coordinate_bits"][0]
        authoritative = np.array([struct.unpack(">d", int(value).to_bytes(8, "big"))[0] for value in bits])
        assert np.array_equal(xy, authoritative)
    return xy


def score(root):
    receipt = json.loads((root / "execution.json").read_text())
    assert receipt["success"] is True and len(receipt["cases"]) == 24
    assert sha(root / "amendment.json") == receipt["declared_sha256"]
    assert sha(root / "coordinate-amendment.json") == receipt["coordinate_amendment_sha256"]
    assert sha(root / "executed-run.py") == receipt["executed_source_sha256"]
    assert sha(root / "prior-point-trajectory.jsonl") == receipt["prior_trajectory_sha256"]
    assert sha(root / "prior-specification.json") == receipt["prior_specification_sha256"]
    previous = {r["hours"]: r for r in rows(root / "prior-point-trajectory.jsonl")}
    original = json.loads((root / "prior-specification.json").read_text())
    geometry = original["meshes"][0]["geometry"]
    xy = np.column_stack((geometry["x"], geometry["y"]))
    triangles = np.asarray(geometry["triangles"])
    vertices = xy[triangles]
    a, b = vertices[:, 1] - vertices[:, 0], vertices[:, 2] - vertices[:, 0]
    det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]

    def cell(q):
        d = q - vertices[:, 0]
        s = (d[:, 0] * b[:, 1] - d[:, 1] * b[:, 0]) / det
        t = (a[:, 0] * d[:, 1] - a[:, 1] * d[:, 0]) / det
        inside = np.where((s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9))[0]
        assert len(inside)
        return int(inside[0])

    data = {}
    exact_count = 0
    for case in receipt["cases"]:
        name = case["name"]
        spath, opath, lpath = root / "specs" / (name + ".json"), root / "runs" / (name + ".jsonl"), root / "runs" / (name + ".log")
        assert [sha(spath), sha(opath), sha(lpath)] == [case["spec_sha256"], case["output_sha256"], case["log_sha256"]]
        spec = json.loads(spath.read_text())
        assert spec["parcels"] == 1 and spec["storage"] is False and spec["mesh_diffusivity"] == spec["network_dispersion"] == 0
        assert spec["node_diffusivity"] is False and "integration_step_s" not in spec
        assert spec["end"] - spec["start"] == 21600
        native = json.loads(lpath.read_text().splitlines()[0])
        assert native["region_time"] == spec["start"]
        assert native["native_initial"][0] == {"time": spec["start"], "states": [[spec["release"]["x"], spec["release"]["y"], -1]], "coordinate_bits": [spec["restart_coordinate_bits"]]}
        expected = point(previous[case["restart_h"]]) + np.array(case["perturbation_m"])
        assert np.array_equal(expected, case["initial_xy"])
        values = rows(opath)
        assert len(values) == 6
        for h, row in enumerate(values, 1):
            assert row["hours"] == h and row["t"] == spec["start"] + h * 3600
            assert abs(row["accounted"] - 1) <= 1e-10 and row["released"] == row["in_water"] == 1
            assert row["lost_at_join"] == row["unsupported_at_join"] == row["mesh_to_sea"] == 0
            assert row["meshes"][0]["in_water"] == 1 and row["meshes"][0]["handed_on"] == 0
            assert row["meshes"][0]["diagnostics"]["wet_count"] == 1
            assert row["meshes"][0]["diagnostics"]["tagged_xy"] == [[1, *point(row).tolist()]]
            if case["step_s"] == 15 and case["perturbation_m"] == [0, 0]:
                assert np.array_equal(point(row), point(previous[case["restart_h"] + h]))
                exact_count += 1
        key = (case["restart_h"], case["step_s"], *case["perturbation_m"])
        assert key not in data
        data[key] = np.array([point(row) for row in values])
    assert exact_count == 18
    panels = []
    for restart in (48, 72, 120):
        controls = {step: data[(restart, step, 0, 0)] for step in (60, 30, 15, 7.5)}
        reference = controls[7.5]
        errors = {str(step): np.linalg.norm(controls[step] - reference, axis=1).tolist() for step in (60, 30, 15)}
        adjacent = {"60_30": np.linalg.norm(controls[60] - controls[30], axis=1),
                    "30_15": np.linalg.norm(controls[30] - controls[15], axis=1),
                    "15_7p5": np.linalg.norm(controls[15] - reference, axis=1)}
        estimates = {}
        for label, left, right in (("60_30_vs_30_15", "60_30", "30_15"), ("30_15_vs_15_7p5", "30_15", "15_7p5")):
            estimates[label] = [float(np.log2(a / b)) if a > 0 and b > 0 else None for a, b in zip(adjacent[left], adjacent[right])]
        perturbations = []
        for dx, dy in ((0.01, 0), (-0.01, 0), (0, 0.01), (0, -0.01)):
            values = data[(restart, 7.5, dx, dy)]
            differences = values - reference
            distance = np.linalg.norm(differences, axis=1)
            perturbations.append({"initial_offset_m": [dx, dy], "difference_xy_m": differences.tolist(),
                                  "distance_m": distance.tolist(), "gain": (distance / 0.01).tolist(),
                                  "containing_cells": [cell(q) for q in values]})
        panels.append({"restart_h": restart, "hours_after_restart": [1, 2, 3, 4, 5, 6],
                       "initial_xy": point(previous[restart]).tolist(),
                       "control_xy": {str(step): values.tolist() for step, values in controls.items()},
                       "error_vs_7p5_m": errors, "adjacent_step_distance_m": {k: v.tolist() for k, v in adjacent.items()},
                       "local_order_estimates": estimates,
                       "containing_cells": {str(step): [cell(q) for q in values] for step, values in controls.items()},
                       "perturbations": perturbations})
    return {"success": True, "cases": 24, "ledgers": 144, "native_initial_states_verified": 24,
            "one_parcel_continuation_exact_points": exact_count, "panels": panels,
            "interpretation": "Short development-window numerical diagnostics. Finest7.5-second reference is not truth; perturbation gains are not Lyapunov exponents, forecast skill or confidence intervals.",
            "execution_sha256": sha(root / "execution.json"), "scorer_sha256": sha(__file__)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = score(args.root)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: result[k] for k in ("success", "cases", "ledgers", "one_parcel_continuation_exact_points")}))
    for panel in result["panels"]:
        print(json.dumps({"restart_h": panel["restart_h"],
                          "six_hour_errors_m": {s: v[-1] for s, v in panel["error_vs_7p5_m"].items()},
                          "six_hour_perturbation_gains": [p["gain"][-1] for p in panel["perturbations"]]}))


if __name__ == "__main__":
    main()
