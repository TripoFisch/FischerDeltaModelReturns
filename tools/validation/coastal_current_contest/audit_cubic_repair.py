"""Independent original-cone KKT and physical audit of repaired interval probes.

No optimizer/certificate/producer derivatives imported. The retained free map
is explicit representation metadata: its multiplication binds optimizer x to
the independently evaluated physical field. This permits development only,
never radar/dye admission or replacement of the complete 1345-point audit.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from compact_cubic_audit import REVIEW, CompactAudit
from scipy import sparse


def original_certificate(p, q, a, b, dimensions, x, s, z):
    if not all(np.isfinite(v).all() for v in [p.data, q, a.data, b, x, s, z]):
        raise ValueError("Nonfinite original problem or returned solution")
    actual = b - a @ x
    equation, stationarity = a @ x + s - b, p @ x + q + a.T @ z
    primal = float(x @ (p @ x) / 2 + q @ x)
    dual = float(-x @ (p @ x) / 2 - b @ z)
    values = {
        "primal_residual": float(
            np.linalg.norm(equation)
            / max(1.0, np.linalg.norm(b) + np.linalg.norm(x) + np.linalg.norm(s))
        ),
        "dual_residual": float(
            np.linalg.norm(stationarity)
            / max(1.0, np.linalg.norm(q) + np.linalg.norm(x) + np.linalg.norm(z))
        ),
        "primal_objective": primal,
        "dual_objective": dual,
        "gap_abs": abs(primal - dual),
        "gap_rel": abs(primal - dual) / max(1.0, min(abs(primal), abs(dual))),
        "primal_equation_max_abs": float(np.max(abs(equation))),
        "stationarity_max_abs": float(np.max(abs(stationarity))),
        "complementarity_sum": float(s @ z),
    }
    offset = np.r_[0, np.cumsum(dimensions)]
    if offset[-1] != len(b):
        raise ValueError("Original cone partition mismatch")
    for name, vector in [("actual", actual), ("solver_slack", s), ("dual", z)]:
        maximum = 0.0
        for dimension in np.unique(dimensions):
            starts = offset[:-1][dimensions == dimension]
            blocks = vector[starts[:, None] + np.arange(dimension)[None]]
            violation = np.maximum(
                0.0, np.sqrt(np.sum(blocks[:, 1:] ** 2, axis=1)) - blocks[:, 0]
            )
            normalized = violation / np.maximum(1.0, np.sqrt(np.sum(blocks**2, axis=1)))
            maximum = max(maximum, float(np.max(normalized, initial=0)))
        values[f"normalized_{name}_cone_violation"] = maximum
    values["pass"] = bool(
        values["primal_residual"] < 1e-9
        and values["dual_residual"] < 1e-9
        and (values["gap_abs"] < 1e-9 or values["gap_rel"] < 1e-9)
        and all(
            values[f"normalized_{name}_cone_violation"] < 1e-9
            for name in ["actual", "solver_slack", "dual"]
        )
    )
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["compact", "original", "candidate", "free_map", "plan", "out"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Preserve previous independent audit")
    old = json.loads((args.original / "results.json").read_text())
    result = json.loads((args.candidate / "results.json").read_text())
    if result["plan_sha256"] != REVIEW.sha(args.plan) or result["admitted"]:
        raise ValueError(
            "Expected explicitly unadmitted repaired probe with exact plan"
        )
    labels = sorted(old["solver_failures"])
    if len(labels) != 17 or sorted(task["label"] for task in result["tasks"]) != labels:
        raise ValueError("Every original failed interval must be included once")
    mapping = sparse.load_npz(args.free_map)
    audit = CompactAudit(args.compact)
    report = {
        "admitted": False,
        "development_probe_pass": True,
        "scope": __doc__,
        "source_sha256": REVIEW.sha(__file__),
        "inputs": {
            str(p): REVIEW.sha(p)
            for p in [
                args.plan,
                args.free_map,
                args.original / "results.json",
                args.candidate / "results.json",
                args.compact / "manifest.json",
            ]
        },
        "maximum_producer_certificate_difference": 0.0,
        "rows": [],
    }
    for task in result["tasks"]:
        label, index = task["label"], task["index"]
        path = args.original / "tasks" / label / "failed-cone.npz"
        if REVIEW.sha(path) != task["original_cone_sha256"]:
            raise ValueError("Original problem changed")
        with (
            np.load(path) as problem,
            np.load(args.candidate / "tasks" / label / "returned.npz") as returned,
        ):
            a = sparse.csc_matrix(
                (problem["A_data"], problem["A_indices"], problem["A_indptr"]),
                shape=problem["A_shape"],
            )
            p = sparse.csc_matrix(
                (problem["P_data"], problem["P_indices"], problem["P_indptr"]),
                shape=problem["P_shape"],
            )
            difference = p - p.T
            if np.max(abs(difference.data), initial=0) > 1e-12:
                raise ValueError("Original quadratic matrix is not symmetric")
            checked = original_certificate(
                p,
                problem["objective_linear"],
                a,
                problem["b"],
                problem["cone_dims"],
                returned["x"],
                returned["s"],
                returned["z"],
            )
            old_task = args.original / "tasks" / label / "result.json"
            if REVIEW.sha(old_task) != task["original_result_sha256"]:
                raise ValueError("Original task receipt changed")
            scale = json.loads(old_task.read_text())["iterations"][0][
                "coordinate_scale"
            ]
            np.testing.assert_array_equal(
                returned["returned_free"], scale * returned["x"]
            )
            with np.load(
                args.original / "tasks" / label / "unaccepted.npz"
            ) as old_returned:
                np.testing.assert_array_equal(
                    returned["original_lift"], old_returned["original_lift"]
                )
            expected_bubble = (
                returned["original_lift"] + mapping @ returned["returned_free"]
            )
        retained = task["constraint_generation"]["original_full_certificate"]
        for key in [
            "primal_residual",
            "dual_residual",
            "primal_objective",
            "dual_objective",
            "gap_abs",
            "gap_rel",
            "complementarity_sum",
        ]:
            difference = abs(checked[key] - retained[key])
            report["maximum_producer_certificate_difference"] = max(
                report["maximum_producer_certificate_difference"], difference
            )
            if difference > 1e-12:
                raise ValueError("Independent original certificate arithmetic mismatch")
        path = args.candidate / (label + "-returned.npz")
        with np.load(path) as field:
            parts = [field[key] for key in ["left", "right", "bubble"]]
        np.testing.assert_array_equal(parts[2], expected_bubble)
        for delta, endpoint in enumerate(parts[:2]):
            with np.load(
                args.original / "tasks" / f"hour-{index + delta:03d}" / "solution.npz"
            ) as original_endpoint:
                np.testing.assert_array_equal(endpoint, original_endpoint["psi"])
        row = {
            "label": label,
            "status": task["status"],
            "original_cone_sha256": task["original_cone_sha256"],
            "returned_sha256": REVIEW.sha(
                args.candidate / "tasks" / label / "returned.npz"
            ),
            "physical_field_sha256": REVIEW.sha(path),
            "certificate": checked,
            "coordinates_and_fixed_endpoints_exact": True,
            "points": [],
        }
        passed = task["status"] == "Solved" and task["success"] and checked["pass"]
        for fraction in [0.25, 0.5, 0.75]:
            point = {"fraction": fraction}
            for mode in ["float64", "serialized_hi_lo"]:
                left, right, bubble = (
                    [REVIEW.decode(part) for part in parts]
                    if mode == "serialized_hi_lo"
                    else parts
                )
                psi = (
                    (1 - fraction) * left
                    + fraction * right
                    + 4 * fraction * (1 - fraction) * bubble
                )
                physical = audit.evaluate(audit.fields(index, fraction), psi)
                point[mode] = physical
                passed &= all(physical["gates"].values())
            row["points"].append(point)
        row["pass"] = bool(passed)
        report["development_probe_pass"] &= passed
        report["rows"].append(row)
    REVIEW.write(args.out, report)
    print(
        json.dumps(
            {
                "development_probe_pass": report["development_probe_pass"],
                "cases": len(report["rows"]),
                "physical_points": 3 * len(report["rows"]),
                "admitted": False,
                "maximum_certificate_difference": report[
                    "maximum_producer_certificate_difference"
                ],
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
