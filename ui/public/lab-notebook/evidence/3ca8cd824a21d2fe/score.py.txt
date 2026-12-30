"""Matched station-time comparisons, including every numerical sensitivity."""

import sys
from pathlib import Path

import numpy as np
from flume import DAM, MODES, SILL, bed, run
from measure import LOC, RADII, TIMES, records, save

# Fixed support removes the three possibly obscured locations in ALL cases.
KEEP = np.abs(LOC - SILL) > 0.075
DOWN = (LOC > DAM) & KEEP
AFTER = LOC > SILL + 0.075
WET = 0.01
SETUPS = {
    "base": (0.01, 1.0, 0.0),
    "coarse": (0.02, 1.0, 0.0),
    "fine": (0.005, 1.0, 0.0),
    "half_step": (0.01, 0.5, 0.0),
    "wait_080": (0.01, 1.0, 0.08),
    "wait_160": (0.01, 1.0, 0.16),
}


def first(z):
    wet = z > WET
    return float(TIMES[np.argmax(wet)]) if wet.any() else None


def metrics(y, p):
    departure = np.abs(p - y)
    on = p > WET
    actual = y > WET
    t = [(first(a), first(b)) for a, b in zip(y[:, DOWN].T, p[:, DOWN].T)]
    common = [v - u for u, v in t if u is not None and v is not None]
    return {
        "mae_mm": float(np.mean(departure[:, KEEP]) * 1000),
        "downstream_mm": float(np.mean(departure[:, DOWN]) * 1000),
        "beyond_mm": float(np.mean(departure[:, AFTER]) * 1000),
        "peak_mae_mm": float(
            np.mean(abs(p[:, KEEP].max(axis=0) - y[:, KEEP].max(axis=0))) * 1000
        ),
        "wet_errors": int(np.sum((on != actual)[:, KEEP])),
        "false_dry": int(np.sum((~on & actual)[:, KEEP])),
        "early_mm": float(np.mean(departure[TIMES <= 1][:, KEEP]) * 1000),
        "late_mm": float(np.mean(departure[TIMES > 1][:, KEEP]) * 1000),
        "all_mm": float(np.mean(departure) * 1000),
        "both_arrived": len(common),
        "no_observed_arrival": sum(u is None for u, v in t),
        "no_simulated_arrival": sum(v is None for u, v in t),
        "arrival_sample_mae_s": float(np.mean(np.abs(common))) if common else None,
        "arrival_sample_bias_s": float(np.mean(common)) if common else None,
    }


def per_station(y, p, pool, flat):
    out = []
    for j, x in enumerate(LOC):
        a = y[:, j]
        b = p[:, j]
        out.append(
            {
                "x_cm": round(x * 100),
                "primary": bool(KEEP[j]),
                "measured_wet_samples": int(sum(a > WET)),
                "wet_misses": int(np.sum((b > WET) != (a > WET))),
                "first_observed_s": first(a),
                "first_modeled_s": first(b),
                "peak_error_mm": float((b.max() - a.max()) * 1000),
                "mae_mm": float(np.abs(b - a).mean() * 1000),
                "pool_mm": float(np.abs(pool[:, j] - a).mean() * 1000),
                "flat_mm": float(np.abs(flat[:, j] - a).mean() * 1000)
                if KEEP[j]
                else None,
            }
        )
    return out


def evaluate(cache):
    data = records(cache)
    observations = {r: np.maximum(0.0, z - bed(LOC, r)) for r, z in data.items()}
    detail = {}
    overview = {}
    for test, (dx, scale, delay) in SETUPS.items():
        outputs = {}
        for mode in MODES:
            for r in (0.0, 0.045, 0.075):
                try:
                    outputs[mode, r] = run(r, dx, mode, scale, delay)
                except ArithmeticError as e:
                    print("unstable", test, mode, r, e)
                    outputs[mode, r] = str(e)
        tables = {}
        for r in RADII:
            label = str(round(r * 1000))
            tables[label] = {}
            if test == "base":
                detail[label] = {}
            y = observations[r]
            for mode in MODES:
                result = outputs[mode, r]
                if isinstance(result, str):
                    tables[label][mode] = {"failed": result}
                    continue
                p, pool, physical = result
                flat = outputs[mode, 0][0]
                same = metrics(y, p)
                baseline = metrics(y, pool)
                uniform = metrics(y, flat)
                record = {
                    "moving": same,
                    "pool": baseline,
                    "flat_bed_off_crest_mm": uniform["mae_mm"],
                    "flat_bed_beyond_mm": uniform["beyond_mm"],
                    "state": physical,
                }
                tables[label][mode] = record
                if test == "base":
                    detail[label][mode] = per_station(y, p, pool, flat)
        overview[test] = tables
        print(test, flush=True)
    save("stations.json", detail)
    save("scores.json", overview)
    return overview


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    result = evaluate(Path(sys.argv[1]))
    for r, d in result["base"].items():
        for mode, v in d.items():
            if "failed" in v:
                continue
            m = v["moving"]
            print(
                r,
                mode,
                [
                    round(q, 3) if q is not None else None
                    for q in (
                        m["mae_mm"],
                        v["pool"]["mae_mm"],
                        v["flat_bed_off_crest_mm"],
                        m["downstream_mm"],
                        m["beyond_mm"],
                        v["flat_bed_beyond_mm"],
                        m["wet_errors"],
                        m["arrival_sample_mae_s"],
                    )
                ],
            )
