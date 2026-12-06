"""Inspect frozen rejected cone systems without changing or solving them."""

from __future__ import annotations

import argparse
import hashlib
import json
import resource
import time
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigsh


def quantiles(values):
    return np.quantile(values, [0, 0.01, 0.5, 0.99, 1]).tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    prior = json.loads((args.previous / "results.json").read_text())
    rows = []
    started = time.monotonic()
    for label in sorted(prior["solver_failures"]):
        path = args.previous / "tasks" / label / "failed-cone.npz"
        a = np.load(path)
        matrix = sparse.csc_matrix(
            (a["A_data"], a["A_indices"], a["A_indptr"]), shape=a["A_shape"]
        ).tocsr()
        energy = sparse.csc_matrix(
            (a["P_data"], a["P_indices"], a["P_indptr"]), shape=a["P_shape"]
        )
        b, x, s, z = (a[key] for key in ("b", "x", "s", "z"))
        actual = b - matrix @ x
        residual = matrix @ x + s - b
        dimensions = a["cone_dims"]
        starts = np.r_[0, np.cumsum(dimensions)]
        assert starts[-1] == len(b)
        row_norm = np.sqrt(np.asarray(matrix.multiply(matrix).sum(axis=1)).ravel())
        blocks = []
        for dim in sorted(set(dimensions)):
            ids = np.flatnonzero(dimensions == dim)
            indices = starts[ids, None] + np.arange(dim)[None]
            rhs, primal, dual = actual[indices], s[indices], z[indices]
            equation = residual[indices]
            cone_violation = np.linalg.norm(rhs[:, 1:], axis=1) - rhs[:, 0]
            variable_norm = np.linalg.norm(row_norm[indices], axis=1)
            blocks.append(
                {
                    "dimension": int(dim),
                    "count": len(ids),
                    "max_equation_error": float(np.abs(equation).max()),
                    "rms_equation_error": float(np.sqrt(np.mean(equation**2))),
                    "max_cone_violation": float(cone_violation.max()),
                    "actual_slack_quantiles": quantiles(-cone_violation),
                    "dual_norm_quantiles": quantiles(np.linalg.norm(dual, axis=1)),
                    "complementarity_quantiles": quantiles(
                        np.sum(primal * dual, axis=1)
                    ),
                    "block_operator_norm_quantiles": quantiles(variable_norm),
                    "exact_fixed_blocks": int(np.sum(variable_norm == 0)),
                    "worst_equation_cone_id": int(
                        ids[np.argmax(np.max(np.abs(equation), axis=1))]
                    ),
                    "worst_equation_primal": primal[
                        np.argmax(np.max(np.abs(equation), axis=1))
                    ].tolist(),
                    "worst_equation_dual": dual[
                        np.argmax(np.max(np.abs(equation), axis=1))
                    ].tolist(),
                    "worst_equation_actual": rhs[
                        np.argmax(np.max(np.abs(equation), axis=1))
                    ].tolist(),
                }
            )
        record = {
            "label": label,
            "cone_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "variables": len(x),
            "rows": len(b),
            "cones": len(dimensions),
            "nonzeros": matrix.nnz,
            "P_diagonal": quantiles(energy.diagonal()),
            "A_nonzero_abs": quantiles(np.abs(matrix.data[matrix.data != 0])),
            "x_abs": quantiles(np.abs(x)),
            "linear_objective_abs": quantiles(np.abs(a["objective_linear"])),
            "dual_stationarity_max": float(
                np.max(np.abs(energy @ x + a["objective_linear"] + matrix.T @ z))
            ),
            "blocks": blocks,
        }
        if label == "interval-101":
            smallest = eigsh(
                energy, k=2, sigma=0.0, which="LM", return_eigenvectors=False
            )
            largest = eigsh(energy, k=2, which="LA", return_eigenvectors=False)
            record["P_smallest_eigenvalues"] = smallest.tolist()
            record["P_largest_eigenvalues"] = largest.tolist()
        rows.append(record)
        (args.output / "progress.json").write_text(json.dumps(rows, indent=2) + "\n")
    result = {
        "admitted": False,
        "new_solves": 0,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "previous_results_sha256": hashlib.sha256(
            (args.previous / "results.json").read_bytes()
        ).hexdigest(),
        "rows": rows,
        "elapsed_s": time.monotonic() - started,
        "cpu_s": resource.getrusage(resource.RUSAGE_SELF).ru_utime
        + resource.getrusage(resource.RUSAGE_SELF).ru_stime,
        "peak_rss_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    (args.output / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps({"diagnosed": len(rows), "elapsed_s": result["elapsed_s"]}),
        flush=True,
    )


if __name__ == "__main__":
    main()
