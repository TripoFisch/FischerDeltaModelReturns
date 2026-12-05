"""Post-outcome E3 failure localization only; never changes/re-solves coefficients."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from .method import interpolate_psi, split_float32
from .probe import Inputs, sha


def mean_inverse_depth(depths, order):
    """Reference-triangle Duffy/Gauss integral, used as a diagnostic only."""
    x, w = np.polynomial.legendre.leggauss(order)
    x, w = (x + 1) / 2, w / 2
    s, t = np.meshgrid(x, x, indexing="ij")
    weights = (w[:, None] * w[None, :] * (1 - s)).ravel() * 2
    a, b = s.ravel(), ((1 - s) * t).ravel()
    bary = np.c_[1 - a - b, a, b]
    return np.sum(weights / (depths @ bary.T), axis=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("full", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    results_path, coefficients = args.full / "results.json", args.full / "coefficients.npz"
    result = json.loads(results_path.read_text())
    if sha(coefficients) != result["coefficients_sha256"]:
        raise ValueError("Full-cohort coefficient identity failed")
    inputs = Inputs(args.root)
    if result["input_sha256"] != sha(inputs.path):
        raise ValueError("Input identity failed")
    with np.load(coefficients) as data:
        time, psi, bubble = data["t"], data["psi"], data["bubble"]
    if not np.array_equal(time, inputs.times):
        raise ValueError("Actual coefficient times differ")
    m = inputs.model
    decoded = [sum(part.astype(float) for part in split_float32(x)) for x in (psi, bubble)]
    chosen = {(r["hour_index"], r["fraction"]): "failed fixed gate" for r in result["rows"] if not r["passed"]}
    for key in ("sampled_max_speed_ratio", "max_gradient_ratio", "max_tangent_jump_over_control_max_speed"):
        row = max(result["rows"], key=lambda r: r["serialized_hi_lo"][key])
        chosen[(row["hour_index"], row["fraction"])] = "failed fixed gate or cohort maximum"
    # Include all four original successful probes as fixed comparison context.
    for index in (0, 72, 168, 336):
        chosen.setdefault((index, 0.), "original development context")
    declared = {"scope": "Post-outcome localization; no candidate solve or parameter change.",
                "selection": "All35failed declared points, cohort speed/gradient/jump maxima, and four original development knots.",
                "sources": {"script": sha(Path(__file__)), "full_results": sha(results_path), "coefficients": sha(coefficients)},
                "points": [{"index": k[0], "fraction": k[1], "reason": v} for k, v in sorted(chosen.items())]}
    (args.output / "declaration.json").write_text(json.dumps(declared, indent=2) + "\n")
    inverse8 = mean_inverse_depth(inputs.bed[m.tri], 8)
    inverse16 = mean_inverse_depth(inputs.bed[m.tri], 16)
    weight_ratio = inverse16 * inputs.bed[m.tri].mean(axis=1)
    coast = json.loads(inputs.coast_geo_path.read_text())
    join_nodes = set(m.edges[m.join].ravel())
    land_nodes = set(m.edges[m.land].ravel())
    def describe(cell, h):
        nodes = m.tri[cell]
        points = m.xy[nodes]
        lengths = np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)
        return {"cell": int(cell), "nodes": nodes.tolist(), "centroid_lon": float(np.asarray(coast["lon"])[nodes].mean()),
                "centroid_lat": float(np.asarray(coast["lat"])[nodes].mean()), "area_m2": float(m.area[cell]),
                "minimum_altitude_m": float(2 * m.area[cell] / lengths.max()), "bed_m": inputs.bed[nodes].tolist(),
                "actual_H_m": h[nodes].tolist(), "touches_join": bool(join_nodes.intersection(nodes)),
                "touches_land": bool(land_nodes.intersection(nodes)),
                "consistent_reference_energy_over_old": float(weight_ratio[cell]),
                "inverse_depth_quadrature_relative_change_8_to16": float(abs(inverse16[cell] - inverse8[cell]) / inverse16[cell])}
    rows = []
    for (index, fraction), reason in sorted(chosen.items()):
        h, u, _, _ = inputs.fields(index, fraction)
        p = decoded[0][index] if fraction == 0 else interpolate_psi(decoded[0][index], decoded[0][index + 1], decoded[1][index], fraction)
        q = m.transport(p)
        gu = np.einsum("tiv,tij->tvj", u[m.tri], m.gradient)
        gh = np.einsum("ti,tij->tj", h[m.tri], m.gradient)
        depths = np.c_[h[m.tri].min(axis=1), h[m.tri].max(axis=1)]
        correction = -q[:, None, :, None] * gh[:, None, None, :] / depths[:, :, None, None]**2
        changed = gu[:, None] + correction
        magnitude = np.linalg.norm(changed, axis=(2, 3))
        cell, end = np.unravel_index(int(np.argmax(magnitude)), magnitude.shape)
        grad = {**describe(cell, h), "evaluated_H_m": float(depths[cell, end]), "q_m2_s": q[cell].tolist(),
                "gradient_H": gh[cell].tolist(), "control_gradient_s_inv": float(np.linalg.norm(gu[cell])),
                "correction_gradient_s_inv": float(np.linalg.norm(correction[cell, end])),
                "new_gradient_s_inv": float(magnitude[cell, end]),
                "control_global_max_gradient_s_inv": float(np.linalg.norm(gu, axis=(1, 2)).max())}
        jumps = []
        for edge in m.interior:
            a, b = m.edges[edge]
            left, right = m.owners[edge]
            tangent = (m.xy[b] - m.xy[a]) / np.linalg.norm(m.xy[b] - m.xy[a])
            jumps.append(abs(np.dot(q[left] - q[right], tangent)) / min(h[a], h[b]))
        largest = int(np.argmax(jumps))
        edge = int(m.interior[largest])
        left, right = m.owners[edge]
        jump = {"edge_index": edge, "nodes": m.edges[edge].tolist(), "jump_m_s": float(jumps[largest]),
                "left": describe(left, h), "right": describe(right, h),
                "q_left_m2_s": q[left].tolist(), "q_right_m2_s": q[right].tolist()}
        rows.append({"index": index, "fraction": fraction, "reason": reason, "worst_gradient": grad, "worst_jump": jump})
    output = {"completed": True, "no_new_candidate_solved": True, "rows": rows,
              "gradient_cell_counts": dict(Counter(str(r["worst_gradient"]["cell"]) for r in rows)),
              "jump_edge_counts": dict(Counter(str(r["worst_jump"]["edge_index"]) for r in rows)),
              "consistent_reference_energy_ratio": {"minimum": float(weight_ratio.min()), "median": float(np.median(weight_ratio)),
                                                     "maximum": float(weight_ratio.max())},
              "maximum_inverse_depth_quadrature_relative_change_8_to16": float(np.max(np.abs(inverse16 - inverse8) / inverse16))}
    (args.output / "results.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k != "rows"}), flush=True)


if __name__ == "__main__":
    main()
