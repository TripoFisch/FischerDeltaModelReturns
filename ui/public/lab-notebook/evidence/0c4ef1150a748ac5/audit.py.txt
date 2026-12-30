"""Recompute station roll-ups and pairwise case diagnostics from published evidence."""

import json
from hashlib import sha256
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "delta_flood_field_20261230"


def read(p):
    return json.loads(p.read_bytes())


def check_hash(p, target):
    assert sha256(p.read_bytes()).hexdigest() == target, p


def check_stations(stations, m):
    keep = [s for s in stations if s["primary"]]
    beyond = [s for s in stations if s["x_cm"] > 259.5]
    down = [s for s in keep if s["x_cm"] > 152]
    assert (
        len(stations) == 20 and len(keep) == 17 and len(beyond) == 4 and len(down) == 9
    )
    assert len({s["x_cm"] for s in stations}) == 20
    assert all(s["n"] == 15 for s in stations)

    def check(k, v):
        assert abs(v - m[k]) < 1e-9, (v, m[k], k)

    for group, prefix in [(stations, "all_"), (keep, ""), (beyond, "beyond_")]:
        check(prefix + "peak_mae_mm", mean(abs(s["peak_error_mm"]) for s in group))
    for group, key in [(stations, "all_mm"), (keep, "mae_mm"), (beyond, "beyond_mm")]:
        check(key, mean(s["mae_mm"] for s in group))
    check("wet_errors", sum(s["wet_errors"] for s in keep))
    check("peak_bias_mm", mean(s["peak_error_mm"] for s in keep))
    arrived = [
        s
        for s in down
        if s["first_wet_observed_s"] is not None and s["first_wet_model_s"] is not None
    ]
    check("both_arrived", len(arrived))
    if arrived:
        check(
            "arrival_sample_mae_s",
            mean(
                abs(s["first_wet_model_s"] - s["first_wet_observed_s"]) for s in arrived
            ),
        )


def inspect():
    proof = read(HERE / "verified.json")
    check_hash(OLD / "verified.json", proof["prior_verified_sha256"])
    for name, expect in proof["sha256"].items():
        check_hash(HERE / name, expect)
    data = read(HERE / "scores.json")
    local = read(HERE / "stations.json")
    old = read(OLD / "scores.json")["base"]
    assert len(data) == 18 and len(local) == 8
    failures = []
    count = 0
    maximum = 0.0
    floor = 0.0
    for label, trial in data.items():
        cases = trial["cases"]
        assert set(cases) == {"0", "45", "75"}
        for k, row in cases.items():
            if "failed" in row:
                failures.append([label, k, row["failed"]])
                continue
            s = row["state"]
            assert 0 <= s["out_m3"] <= s["initial_m3"]
            assert abs(s["initial_m3"] - 0.1368) < 1e-12
            maximum = max(maximum, s["max_budget_m3"])
            floor = min(floor, s["min_depth_m"])
            if label in local:
                count += 1
                check_stations(local[label][k], row["moving"])
    assert maximum < 1e-9 and floor >= -1e-10
    return {
        "successful_runs": 54 - len(failures),
        "failures": failures,
        "station_tables_checked": count,
        "maximum_budget_m3": maximum,
        "min_depth_m": floor,
        "semi_implicit_peaks_mm": {
            k: d["implicit"]["moving"]["peak_mae_mm"] for k, d in old.items()
        },
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(inspect())
