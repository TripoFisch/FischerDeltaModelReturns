"""Independent checks of local coastal compatibility evidence; no producer imports."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.linalg import null_space
from scipy.optimize import minimize_scalar


def audit(case_path: Path, output: Path) -> None:
    raw = case_path.read_bytes()
    rows = json.loads(raw)["rows"]
    checked = []
    for row in rows:
        if not row["solved"]:
            raise ValueError("Unsolved case requires explicit review")
        xy, h, u = (np.asarray(row[k], float) for k in ("xy", "H", "base_u"))
        # Columns of the local edge matrix are physical displacements. Each
        # affine component solves edge_matrix * derivative = value differences.
        edge_matrix = xy[1:] - xy[0]
        dh = np.linalg.solve(edge_matrix, h[1:] - h[0])
        du = np.linalg.solve(edge_matrix, u[1:] - u[0]).T

        def gradient(q):
            dq = np.linalg.solve(edge_matrix, q[1:] - q[0]).T
            return du[None] + dq[None] / h[:, None, None] - q[:, :, None] * dh[None, None, :] / h[:, None, None] ** 2

        # Derive the complete linear constraint matrix by applying independent
        # moment and divergence operators to the six Cartesian unit vectors.
        def constraints(q):
            values = [np.trace(np.linalg.solve(edge_matrix, q[1:] - q[0]).T)]
            for edge in row["constraints"]:
                a, b, n = edge["a"], edge["b"], np.asarray(edge["normal"])
                # Two-point Gauss integrates both required polynomial moments.
                s = np.array([0.5 - 1 / np.sqrt(12), 0.5 + 1 / np.sqrt(12)])
                normal = ((1 - s[:, None]) * q[a] + s[:, None] * q[b]) @ n
                values.extend([np.mean(normal), np.mean((2 * s - 1) * normal)])
            return np.asarray(values)

        target = [0.0]
        for edge in row["constraints"]:
            target.extend([edge["M0"], edge["M1"]])
        target = np.asarray(target)
        matrix = np.stack([constraints(unit.reshape(3, 2)) for unit in np.eye(6)], axis=1)
        row_scale = np.linalg.norm(matrix, axis=1)
        normalized = matrix / row_scale[:, None]
        rhs = target / row_scale
        particular = np.linalg.lstsq(normalized, rhs, rcond=1e-12)[0]
        null = null_space(normalized, rcond=1e-12)
        if null.shape[1] != row["nullity"] or null.shape[1] > 1:
            raise ValueError("Constraint rank disagrees")
        scale = max(1.0, np.linalg.norm(particular))

        def objective(t):
            q = (particular + (null[:, 0] * t * scale if null.shape[1] else 0)).reshape(3, 2)
            return float(np.max(np.sum(gradient(q) ** 2, axis=(1, 2))))

        value_scale = max(objective(0), 1e-24)
        if null.shape[1]:
            result = minimize_scalar(lambda t: objective(t) / value_scale, method="brent", options={"xtol": 1e-12, "maxiter": 2000})
            if not result.success:
                raise ValueError(f"Independent optimizer failed: {result.message}")
            independent = np.sqrt(objective(result.x))
        else:
            independent = np.sqrt(objective(0))
        reported = row["maximum_gradient"]
        error = abs(independent - reported)
        if error > 1e-7 * max(reported, 1e-12):
            raise ValueError(f"Local lower bound disagrees: {error}")
        q = np.asarray(row["local_optimal_q"])
        residual = np.abs(constraints(q) - target)
        area = abs(np.linalg.det(edge_matrix)) / 2
        residual[0] *= area
        if residual.max() > 0.01:
            raise ValueError("Reported minimizer violates a physical flux constraint")
        actual = np.max(np.linalg.norm(gradient(q), axis=(1, 2)))
        if not np.isclose(actual, reported, rtol=1e-9, atol=1e-15):
            raise ValueError("Reported minimizer does not attain reported bound")
        checked.append({"label": row["label"], "triangle": row["triangle"], "independent_bound_s_inv": independent,
                        "reported_bound_s_inv": reported, "absolute_difference_s_inv": error,
                        "maximum_flux_residual_m3_s": float(residual.max()),
                        "necessary_gate_pass": bool(independent <= 2 * row["control_global_gradient_s_inv"])})
    output.write_text(json.dumps({"passed": True, "input_sha256": hashlib.sha256(raw).hexdigest(),
        "method": "Independent Cartesian affine solves, Gauss moment quadrature and derivative-free Brent minimization; no producer imports.",
        "limitation": "Floating-point verification of necessary local bounds only; no globally feasible carrier or observation skill is established.",
        "cases": len(checked), "maximum_absolute_difference_s_inv": max(r["absolute_difference_s_inv"] for r in checked),
        "necessary_gate_failures": sum(not r["necessary_gate_pass"] for r in checked), "rows": checked}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cases", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    audit(args.cases, args.output)
