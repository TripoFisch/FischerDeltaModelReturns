"""Review the old native sample clock without any meteorological downloads."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from weather_review import finish, load


def inspect(folder):
    old = load(ROOT / "skyspan.json")["issues"]
    new = load(folder / "bundletail.json")
    assert new.keys() == old.keys()
    summary = {}
    for d, r in new.items():
        prior = old[d]
        assert prior["issue"] == r["issue"] and prior["cycle"] == r["cycle"]
        goal = math.ceil((r["issue"] - r["cycle"] + 336 * 3600) / 10800) * 3
        assert goal == r["plan"]["last_hour"] == r["plan"]["hourly_values"] - 1
        assert r["plan"]["last_valid"] == r["cycle"] + goal * 3600
        assert 0 <= r["plan"]["overshoot_s"] < 10800
        assert r["point_hours"] == 343
        fields = r["surface_index"]["fields"]
        for k in ("TMP", "UGRD", "VGRD"):
            assert fields[k] == "342 hour fcst"
        assert fields["TCDC"] == "336-342 hour ave fcst"
        present = goal < r["point_hours"]
        for k, item in r["prefixes"].items():
            assert item["sha256"] == prior["listing"][k]["sha256"]
            assert (
                item["truncated"] and item["count"] == 390 and item["next_page_present"]
            )
            assert item["last_item"] in ("342.idx", "342.grib2.idx")
            assert item["state"] == ("listed" if present else "continue")
            assert item["keys_in_bundle"] == (2 if present else 0)
        for test in r["sample_test"].values():
            assert test["can_sample_end"] == present
            assert test["agreement"] <= 1e-10
            assert (
                test["quarter_checks"]
                == 1 + (prior["last_s"] - prior["first_s"]) // 900
            )
        assert not r["fully_paired"]
        summary[d] = {
            "required_hour": goal,
            "point_count_needed": goal + 1,
            "weather_endpoint": present,
            "water_endpoint": r["water_h"] >= 336,
        }
    return summary


if __name__ == "__main__":
    finish("bundletail", inspect)
