"""Reproduce the common weather clocks and paired quarter counts."""

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from weather_review import BEFORE, GROUPS, REFERENCE, finish, load


def inspect(folder):
    data = load(folder / "skyspan.json")
    assert (
        data["archive"] == REFERENCE["archive"]
        and data["issues"].keys() == REFERENCE["issues"].keys()
    )
    groups = ("earlier", "additional")
    coverage = {g: [0] * 14 for g in groups}
    matches = 0
    clocks = {}
    for d, row in data["issues"].items():
        name = "delta_sky_extra_20261230" if d == "09-18" else "delta_sky_runs_20261230"
        archived = load(BEFORE.parent / name / "driver.json")
        source = archived["coverage"][d]
        assert archived["driver_sha256"] == row["driver"]
        assert row["point"] == source["point_digest"]
        assert REFERENCE["inputs"][d]["water"] == row["water"]
        assert row["issue"] == REFERENCE["issues"][d]["issue"]
        assert row["issue"] == datetime.fromisoformat(source["origin"]).timestamp()
        assert row["cycle"] == datetime.fromisoformat(source["cycle"]).timestamp()
        assert row["last_s"] == source["last_lead_h"] * 3600
        assert row["first_s"] == source["first_lead_h"] * 3600
        assert row["hourly_count"] == 343
        assert row["weather_stamps"] == 112
        for rec in row["listing"].values():
            assert rec["files"] == 224 and len(rec["sha256"]) == 64
        assert row["margin_s"] > 0 and row["issue"] - row["margin_s"] == max(
            x["latest_utc_s"] for x in row["listing"].values()
        )
        bound = min(row["last_s"], row["water_s"])
        assert bound == row["common_s"] == row["common_quarters"] * 900
        assert row["direct_stamps"] == 1 + (bound - row["first_s"]) // 10800
        assert row["before_first"] == row["first_s"] // 900 - 1
        assert row["unsupported_final_day"] == 1344 - row["common_quarters"]
        assert row["repeated_after_last"] * 900 == max(
            0, row["water_s"] - row["last_s"]
        )
        matches += int(row["common_quarters"] == 1344)
        clocks[d] = {
            "air_wind_h": row["last_s"] / 3600,
            "thermal_h": row["water_s"] / 3600,
            "paired_h": bound / 3600,
            "eligible_files": sum(z["files"] for z in row["listing"].values()),
            "margin_s": row["margin_s"],
        }
        for g in groups:
            pairs = row["pairs"][g]
            saved = GROUPS[g]["dates"][d]
            assert (
                saved["all"]["n"] == sum(pairs["daily"])
                and len(saved["sites"]) == pairs["stations"]
            )
            for j, n in enumerate(pairs["daily"]):
                assert n <= pairs["stations"] * 96
                coverage[g][j] += n
    return {"clocks": clocks, "matched_full": matches, "pairs": coverage}


if __name__ == "__main__":
    finish("skyspan", inspect)
