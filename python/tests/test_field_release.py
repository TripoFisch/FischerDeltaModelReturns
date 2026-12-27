"""Offline checks for published water and habitat evidence, without issuing a forecast."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ROOT / "tools/validation/field_release_20261227"
CARD = ROOT / "tools/validation/habitat_scorecard_20261227"


def test_same_cycle_habitat_and_measured_review_support():
    review = FIELDS
    series = json.loads((review / "forecast-days.json").read_bytes())["regions"]
    for region, rows in json.loads((review / "shared-days.json").read_bytes())["regions"].items():
        series[region].extend(rows)
    for channel in ("chrome", "msedge"):
        results = json.loads((FIELDS / f"{channel}.json").read_bytes())["regions"]
        assert len(results) == 9 and set(results) == set(series)
        for region, result in results.items():
            report = result["habitat"]
            slug = "bay-delta" if region == "sf-bay-delta" else region
            base = f"https://tripofisch.com/sturgeon/{slug}/data/{region}/current/"
            if region == "sf-bay-delta":
                base += "versions/ours/"
                assert "temperature" not in report["delta_fields"]
            for file, data in report["payloads"].items():
                assert data["url"] == base + file
                assert len(bytes.fromhex(data["sha256"])) == 32
            if region == "rhine-meuse":
                assert report["report"] == "unavailable" and report["rows"] == 0
            else:
                assert set(report["payloads"]) == {"index.json", "fishing.json"}
                assert report["rows"] == sum(report["counts"].values()) > 0
                assert report["dates"] == sorted(set(report["dates"]))
            rows = [(s, d) for s in series[region] for d in s["days"] if d is not None]
            assert result["review"] == {
                "series": len(series[region]),
                "measured_rows": len(rows),
                "paired_rows": sum(("NOAA" if s.get("area") == "bay" else "DSM2") in d for s, d in rows),
                "hold_rows": sum("hold" in d for _, d in rows),
            }


def test_public_biological_numbers_trace_to_field_data():
    results = json.loads((CARD / "evidence.json").read_bytes())
    assert results["regions_with_target_ratings"] == ["sf-bay-delta"]
    assert results["humboldt"]["north_bay_breaches"] == 1335
    assert results["DJFMP"] == [109, 18079]
    assert results["Baystudy"] == [31, 7555]
    seasonal = results["spring_early_days"]
    assert len(seasonal) == 6 and min(seasonal) == 6 and max(seasonal) == 13
    assert round(sum(seasonal) / len(seasonal), 1) == 8.8
    assert round(sum(results["control_absolute_days"]) / len(seasonal), 1) == 2.7
    ratios = results["september_percent_of_august"]
    assert len(ratios) == 3 and min(ratios.values()) == 32 and max(ratios.values()) == 56
    for group in ("forecast-days", "shared-days"):
        path = FIELDS / (group + ".json")
        assert results[group] == hashlib.sha256(path.read_bytes()).hexdigest()
