"""Report fixed populations without dropping a disconnected component or failed hour."""

import numpy as np
from operators import Stranded, control, diagnose, face_data, solve
from receipts import parser, sources

from audit import save, stat

MODES = ("bay", "impedance", "wave", "joint", "protected")


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def observed(rows):
    def col(k):
        return np.array([x[k] for x in rows])

    return {
        "n": len(rows),
        "net_m3_s": stat(col("net")),
        "mid_net_m3_s": stat(col("net_mid")),
        "face_rms_m3_s": float(np.sqrt(col("face_mse").mean())),
        "midpoint_face_rms_m3_s": float(np.sqrt(col("midpoint_mse").mean())),
        "sum_abs_mean_m3_s": float(col("absolute").mean()),
        "max_face_m3_s": float(col("max_face").max()),
        "opposed": int(col("opposed").sum()),
        "opposed_fraction": float(col("opposed").sum() / (66 * len(rows))),
        "min_area_m2": float(col("area_min").min()),
        "max_head_m": float(col("head_max").max()),
        "max_range_head_m": float(col("head_range").max()),
        "salt_gap_rms_psu_m3_s": rms(col("salt")),
        "temp_gap_rms_degC_m3_s": rms(col("temp")),
        "bay_gross_mean_m3_s": float(col("bay_gross").mean()),
        "coast_gross_mean_m3_s": float(col("coast_gross").mean()),
        "bay_max_m_s": float(col("nominal_peak").max()),
        "bay_counterflow": int(col("reverse_bay").sum()),
        "coast_counterflow": int(col("reverse_coast").sum()),
        "fast_face_hours": int(col("channel_count").sum()),
        "gate_face_hours": int(col("gate_count").sum()),
    }


def merged(rows):
    failures = [r for r in rows if "error" in r]
    passed = [r for r in rows if "error" not in r]
    summary = {"hours": len(rows), "failed": len(failures), "solved": len(passed)}
    if failures:
        summary["first_failure"] = failures[0]
        summary["max_imbalance_m3_s"] = max(x.get("load", 0.0) for x in failures)
    if not passed:
        return summary

    def col(k):
        return np.array([x[k] for x in passed])

    summary.update(
        {k + "_hours": int(col(k).sum()) for k in ("closure", "freeze", "velocity", "physical")}
    )
    summary.update(
        {
            k + "_max": float(col(k).max())
            for k in (
                "cell",
                "shared",
                "ocean",
                "join",
                "dry",
                "fast",
                "gate",
                "peak",
                "speed",
                "unserved",
            )
        }
    )
    summary.update(
        {k + "_count": int(col(k).sum()) for k in ("reversals", "seam_reversals", "missing")}
    )
    summary.update({k + "_mean": float(col(k).mean()) for k in ("energy", "unserved", "new_gross")})
    summary.update({k: rms(col(k)) for k in ("rms_join_edit", "bay_rms", "coastal_rms")})
    summary["rms_velocity_edit"] = float(np.sqrt(col("edit_mse").mean()))
    summary["supported_hours"] = int(np.sum(col("missing") == 0))
    if not summary["missing_count"]:
        summary["oceanward_salt_proxy_psu_m3_s"] = stat(col("salt_served"))
        summary["oceanward_temperature_proxy_degC_m3_s"] = stat(col("temp_served"))
    return summary


def populations(rows, g):
    selected = g.nsource[: len(rows)]
    masks = {"all": np.ones_like(selected), "native": selected, "continued": ~selected}
    return {
        key: [r for r, keep in zip(rows, mask, strict=True) if keep]
        for key, mask in masks.items()
        if mask.any()
    }


def summarize(g, rows):
    return {
        key: {
            period: (observed if key == "control" else merged)(part)
            for period, part in populations(items, g).items()
        }
        for key, items in rows.items()
    }


def run(g, limit=None, modes=MODES):
    rows = {name: [] for name in ("control", *modes)}
    for i in range(len(g.clock[:limit])):
        f = face_data(g, i)
        rows["control"].append(control(g, f))
        for mode in modes:
            try:
                F, delta = solve(g, f, mode)
                result = diagnose(g, f, F, delta)
            except Stranded as exc:
                result = {"error": str(exc), "step": i, "load": exc.load}
            rows[mode].append(result)
        if i % 48 == 0:
            print(
                i,
                rows["control"][-1]["net"],
                [(mode, rows[mode][-1].get("cell")) for mode in modes],
                flush=True,
            )
    return summarize(g, rows)


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {key: run(g, a.limit) for key, g in sources(a)})
