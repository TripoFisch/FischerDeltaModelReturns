"""Generate all E3 coefficients and audit all fixed knots/quarter intervals.

python -m tools.validation.coastal_flux_e3.full_audit HROOT NEW_OUTPUT
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

import numpy as np

from .method import exact_product_flux, interpolate_psi, split_float32
from .probe import ARITHMETIC_CORRECTION, HERE, OPERATOR_CORRECTION, Inputs, diagnostics, sha


def continuity(model, depth, velocity, depth_rate, psi):
    """Exact P1 product volume residual; added curl flux must leave it intact."""
    grad_u = np.einsum("tiv,tij->tvj", velocity[model.tri], model.gradient)
    grad_h = np.einsum("ti,tij->tj", depth[model.tri], model.gradient)
    div_hu = (depth[model.tri].mean(axis=1) * np.trace(grad_u, axis1=1, axis2=2)
              + (grad_h * velocity[model.tri].mean(axis=1)).sum(axis=1))
    rate = depth_rate[model.tri].mean(axis=1)
    # Independently reconstruct the three oriented cell-face fluxes from q,
    # rather than inserting zero into the corrected continuity arithmetic.
    points = model.xy[model.tri]
    sides = np.roll(points, -1, axis=1) - points
    normals = np.stack([sides[..., 1], -sides[..., 0]], axis=-1)
    side1, side2 = points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]
    signs = np.sign(side1[:, 0] * side2[:, 1] - side1[:, 1] * side2[:, 0])
    added_cell = np.einsum("tiv,tv->ti", normals * signs[:, None, None], model.transport(psi)).sum(axis=1)
    before = rate + div_hu
    after = before + added_cell / model.area
    def report(value):
        return {"area_weighted_rms_m_s": float(np.sqrt(np.sum(model.area * value**2) / model.area.sum())),
                "max_abs_m_s": float(np.max(np.abs(value))),
                "net_volume_residual_m3_s": float(np.dot(model.area, value))}
    boundary_sign = np.array([model.signs[k][0] for k in model.boundary])
    exterior = exact_product_flux(model.xy, model.edges[model.boundary], boundary_sign, depth, velocity).sum()
    return {"control": report(before), "E3": report(after),
            "maximum_added_cell_flux_m3_s": float(np.max(np.abs(added_cell))),
            "maximum_added_residual_m_s": float(np.max(np.abs(after - before))),
            "control_divergence_theorem_error_m3_s": float(np.dot(model.area, div_hu) - exterior),
            "scope": "Prescribed carrier depth/level, not a new hydraulic solution or full-depth offshore volume."}


def run(root, output):
    output.mkdir(parents=True, exist_ok=False)
    started = time.time()
    full_plan = json.loads((HERE / "full_plan.json").read_text())
    if sha(HERE / "plan.json") != full_plan["parent_plan_sha256"]:
        raise ValueError("Parent frozen plan changed")
    declaration = {"full_plan": full_plan, "parent_plan": json.loads((HERE / "plan.json").read_text()),
                   "pre_outcome_operator_correction": OPERATOR_CORRECTION,
                   "post_probe_arithmetic_correction": ARITHMETIC_CORRECTION,
                   "source_sha256": {p.name: sha(p) for p in sorted(HERE.glob("*")) if p.is_file()}}
    (output / "declaration.json").write_text(json.dumps(declaration, indent=2) + "\n")
    inputs = Inputs(root)
    model = inputs.model
    n = len(inputs.times)
    psi = np.full((n, model.n), np.nan)
    midpoint = np.full((n - 1, model.n), np.nan)
    failures = []
    for i in range(n):
        try:
            psi[i] = model.solve(inputs.forcing(inputs.fields(i)))
        except Exception as error:
            failures.append({"stage": "knot", "index": i, "error": str(error)})
    for i in range(n - 1):
        try:
            midpoint[i] = model.solve(inputs.forcing(inputs.fields(i, .5)))
        except Exception as error:
            failures.append({"stage": "midpoint", "index": i, "error": str(error)})
    bubble = np.zeros_like(psi)
    bubble[:-1] = midpoint - (psi[:-1] + psi[1:]) / 2
    # Missing coefficients remain explicit and cannot enter the native writer.
    packed_psi = np.full_like(psi, np.nan)
    packed_bubble = np.full_like(bubble, np.nan)
    for original, packed in ((psi, packed_psi), (bubble, packed_bubble)):
        for i, values in enumerate(original):
            if np.isfinite(values).all():
                hi, lo = split_float32(values)
                packed[i] = hi.astype(float) + lo.astype(float)
    coefficients = output / "coefficients.npz"
    np.savez_compressed(coefficients, t=inputs.times.astype(np.int64), psi=psi, bubble=bubble)
    levels = inputs.values["coast_control_level"].astype(float)
    slopes = np.diff(levels, axis=0) / 3600
    rows = []
    for index in range(n):
        fractions = [0., .25, .5, .75] if index < n - 1 else [0.]
        for fraction in fractions:
            row = {"hour_index": index, "fraction": fraction,
                   "time": float(inputs.times[index] + fraction * 3600)}
            try:
                fields = inputs.fields(index, fraction)
                values = psi[index] if fraction == 0 else interpolate_psi(psi[index], psi[index + 1], bubble[index], fraction)
                decoded = packed_psi[index] if fraction == 0 else interpolate_psi(
                    packed_psi[index], packed_psi[index + 1], packed_bubble[index], fraction)
                if not np.isfinite(values).all() or not np.isfinite(decoded).all():
                    raise ValueError("Coefficient support is missing; this declared point cannot be evaluated")
                row["float64"] = diagnostics(inputs, fields, values)
                row["serialized_hi_lo"] = diagnostics(inputs, fields, decoded)
                row["absolute_continuity"] = continuity(model, fields[0], fields[1], slopes[min(index, n - 2)], decoded)
                row["storage_slope"] = "right_interval" if index < n - 1 else "left_interval_at_final_knot"
                row["passed"] = all(all(row[key]["gates"].values()) for key in ("float64", "serialized_hi_lo"))
                # The absolute theorem check verifies the diagnostic itself;
                # absolute continuity error is reported, never fitted away.
                if abs(row["absolute_continuity"]["control_divergence_theorem_error_m3_s"]) > .01:
                    raise ValueError("Absolute continuity diagnostic fails exact divergence theorem")
            except Exception as error:
                row.update(passed=False, error=f"{type(error).__name__}: {error}")
            rows.append(row)
    expected = n + 3 * (n - 1)
    if len(rows) != expected:
        raise ValueError("Full declared support was not retained")
    result = {"completed": True, "native_candidate_eligible": not failures and all(row["passed"] for row in rows),
              "declared_points": expected, "passed_points": sum(row["passed"] for row in rows),
              "coefficient_failures": failures, "rows": rows,
              "input_sha256": sha(inputs.path), "geometry_sha256": {"bay": sha(inputs.geo_path), "coast": sha(inputs.coast_geo_path)},
              "geometry_rounding": inputs.geometry_rounding, "coefficients_sha256": sha(coefficients),
              "support": {"knots": n, "intervals": n - 1, "start": int(inputs.times[0]), "end": int(inputs.times[-1]),
                          "step_s": 3600, "final_bubble_zero": bool(np.all(bubble[-1] == 0)), "extrapolation": False},
              "elapsed_s": time.time() - started}
    (output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = run(args.root, args.output)
    except Exception as error:
        if args.output.is_dir():
            (args.output / "failed.json").write_text(json.dumps({"error": str(error), "type": type(error).__name__}, indent=2) + "\n")
        raise
    print(json.dumps({k: value for k, value in result.items() if k != "rows"}), flush=True)


if __name__ == "__main__":
    main()
