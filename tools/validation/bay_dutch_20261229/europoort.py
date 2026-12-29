"""Read a physical estuary verification plot without fitting response curves."""

import json
from pathlib import Path

import numpy as np

MARKS = json.loads(Path("europoort-marks.json").read_bytes())
PERIOD_MIN = MARKS["controls"]["period_h"] * 60
REFERENCE = "Hoek van Holland"


def levels(group):
    rows = np.array(group)
    x = rows[:, 0]
    y0 = np.array(
        [
            300.4 + 0.0085 * (x[0] - 200),
            510.8 + 0.00865 * (x[1] - 196),
            930.8 + 0.00825 * (x[2] - 194),
        ]
    )
    scale = np.array([526.0, 524.5, 5.265])
    delta = np.array([0.0, 1.1, 130.0])
    read = MARKS["rendering"]["read_allowance_px"]
    points = []
    for high, low in [(rows[:, 1], rows[:, 1]), (rows[:, 2], rows[:, 3])]:
        assert np.all(high <= low)
        center = delta + (y0 - (high + low) / 2) / scale
        tolerance = (read + (low - high) / 2) / scale
        points.append((center, tolerance))
    return points


def transform(point, modeled_reference, field_reference):
    # Apply the physical model's site-to-mouth transfer to the observed mouth.
    x, dx = point
    p, dp = modeled_reference
    b, db = field_reference
    result = b + x - p
    result[1] = b[1] * x[1] / p[1]
    spread = db + dx + dp
    assert min(x[1] - dx[1], p[1] - dp[1], b[1] - db[1]) > 0
    low = (b[1] - db[1]) * (x[1] - dx[1]) / (p[1] + dp[1])
    high = (b[1] + db[1]) * (x[1] + dx[1]) / (p[1] - dp[1])
    spread[1] = max(high - result[1], result[1] - low)
    return result, spread


def change_limit(point):
    # Absolute complex amplitude uncertainty, bounded without a phase fit.
    (_z, a, _p), (_dz, da, dp) = point
    return da + 2 * a * abs(np.sin(0.5 * np.deg2rad(dp)))


def phasor(point):
    _z, a, p = point
    return a * np.exp(-1j * np.deg2rad(p))


def describe(point):
    return {
        k: {"center": v, "read_plus_span": s}
        for k, v, s in zip(
            ("mean_m", "amplitude_m", "lag_degrees"), *point, strict=True
        )
    }


def contrast(estimate, field):
    x, dx = estimate
    b, db = field
    dz, da, dp = x - b
    assert abs(dp) < 180
    rms = abs(phasor(x) - phasor(b)) / np.sqrt(2.0)
    zeta = dx[0] + db[0]
    spread = (change_limit(estimate) + change_limit(field)) / np.sqrt(2.0)
    lo, hi = max(0.0, rms - spread), rms + spread
    return {
        "mean_difference_m": dz,
        "amplitude_difference_m": da,
        "phase_difference_deg": dp,
        "lag_difference_minutes": dp * PERIOD_MIN / 360.0,
        "rms_tide_m": rms,
        "lower_tide_m": lo,
        "upper_tide_m": hi,
        "rms_level_m": np.hypot(dz, rms),
        "lower_level_m": np.hypot(max(0.0, abs(dz) - zeta), lo),
        "upper_level_m": np.hypot(abs(dz) + zeta, hi),
    }


def main():
    series = {k: levels(g) for k, g in MARKS["stations"].items()}
    model, entrance = series[REFERENCE]
    report = {}
    for site, (physical, field) in series.items():
        cases = {"direct": physical}
        if site != REFERENCE:
            cases.update(carry=entrance, propagate=transform(physical, model, entrance))
        report[site] = {
            "physical": describe(physical),
            "field": describe(field),
            "errors": {k: contrast(point, field) for k, point in cases.items()},
        }
    results = {}
    for name in ("direct", "carry", "propagate"):
        rows = [v["errors"][name] for k, v in report.items() if k != REFERENCE]
        assert len(rows) == 6
        metrics = {}
        for key in rows[0]:
            x = np.array([r[key] for r in rows])
            metrics[key] = x.mean()
            if "difference" in key:
                metrics["absolute_" + key] = abs(x).mean()
        results[name] = metrics
    output = {"inland_mean": results, "stations": report}
    Path("europoort.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )
    for method, info in results.items():
        print(
            method,
            [
                round(info[k], 4)
                for k in (
                    "absolute_mean_difference_m",
                    "absolute_amplitude_difference_m",
                    "absolute_lag_difference_minutes",
                    "rms_tide_m",
                    "rms_level_m",
                    "lower_level_m",
                    "upper_level_m",
                )
            ],
        )


if __name__ == "__main__":
    main()
