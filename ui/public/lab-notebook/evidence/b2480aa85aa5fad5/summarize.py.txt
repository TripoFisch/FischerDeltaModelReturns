"""Extract the declared reporting table without changing the frozen scores."""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scores", required=True, type=Path)
    parser.add_argument("--hydraulic", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    score = json.loads(args.scores.read_text(encoding="utf-8-sig"))
    assert score["status"] == "pass" and score["scored_cases"] == 24
    output = {"classification": score["classification"], "summary_source_sha256": sha(__file__),
              "scores_sha256": sha(args.scores), "score_source_sha256": score["score_sha256"],
              "plan_sha256": score["plan_sha256"], "cases": 24, "profile_runs": 48,
              "scalar_checks": score["scalar_checks"], "reversing_same_layer0": [],
              "max_checks": {name: max(case["checks"][name]["max_abs_error"] for case in score["cases"])
                  for name in ("cell_water", "cell_salt", "layer_dye_mass", "exact_discrete_dye", "analytic_requested_q", "accepted_requested_q", "spatial_q_deviation")},
              "max_velocity_rmse_ms": max(case["velocity_rmse_ms"] for case in score["cases"]),
              "max_integrated_displacement_error_m": max(case["max_integrated_displacement_error_m"] for case in score["cases"]),
              "spatial_monotone_count": sum(row["monotone_decrease"] for row in score["spatial_comparisons"]),
              "spatial_comparison_count": len(score["spatial_comparisons"]),
              "smaller_timestep_larger_error_count": sum(row["error_at_small_minus_large_timestep"] > 0 for row in score["courant_comparisons"]),
              "timestep_comparison_count": len(score["courant_comparisons"])}
    orders = [value for row in score["spatial_comparisons"] for value in row["successive_log2_error_ratios"]]
    output["observed_spatial_log2_ratio_range"] = [min(orders), max(orders)]
    for courant in (.002, .2):
        for dx in (500., 250., 125.):
            case = next(case for case in score["cases"] if case["carrier"] == "reversing_same" and case["dx_m"] == dx and case["target_advection_courant"] == courant)
            row = next(row for row in case["scores"] if row["time_s"] == 44712. and row["profile"] == "hat" and row["layer"] == 0)
            output["reversing_same_layer0"].append({"case": case["case"], "dx_m": dx, "advection_courant": courant,
                "final_hat_outside_support_fraction": row["tails"]["0"]["outside_support_mass_fraction"],
                "final_hat_outside_padded_250m_fraction": row["tails"]["250"]["outside_support_mass_fraction"],
                "final_hat_projection_tail_floor": row["tails"]["0"]["projection_only_mass_fraction"],
                "smooth_common_time_rms_relative_l1": case["continuum_l1_summary"]["smooth_layer0"]["rms_over_eight_noninitial_common_times"],
                "hat_common_time_rms_relative_l1": case["continuum_l1_summary"]["hat_layer0"]["rms_over_eight_noninitial_common_times"],
                "final_chart_variance_m2": row["observed"]["chart_variance_m2"],
                "final_chart_reference_variance_m2": row["projected_continuum"]["chart_variance_m2"],
                "final_seam_band_fraction": row["observed"]["seam_band_mass_fraction"],
                "final_circular_centroid_error_m": row["circular_centroid_error_m"]})
    if args.hydraulic:
        hydraulic = json.loads(args.hydraulic.read_text(encoding="utf-8"))
        output["separate_hydraulic_diagnostic"] = {"receipt_sha256": sha(args.hydraulic),
            "classification": hydraulic["classification"],
            "runs": {name: {key: row[key] for key in ("dt_s", "courant", "velocity_peak_all_retained_endpoints", "velocity_peak_common_regular_60s_grid", "final_interval_s")}
                     for name, row in hydraulic["runs"].items()}, "limits": hydraulic["limits"]}
    with args.out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"status": "pass", "summary_sha256": sha(args.out), "bytes": args.out.stat().st_size}))


if __name__ == "__main__":
    main()
