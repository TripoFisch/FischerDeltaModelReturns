"""The SF bank asset is reusable by river replays and the complete nine-region cycle."""

import json
from pathlib import Path

import pytest
from fdmr_runner import display_water
from fdmr_runner.region import load_region


def test_sacramento_and_delta_support_full_and_river_only(tmp_path):
    region = Path(__file__).resolve().parents[2] / "regions/sf-bay-delta"
    reaches = load_region(region).reaches
    index = {"reaches": reaches}
    display_water.publish(region, tmp_path, index)
    file = tmp_path / index["display_water"]
    assert file.read_bytes() == (region / "display_water.json").read_bytes()
    full = json.loads(file.read_bytes())
    assert set(full["reaches"]) == {r["id"] for r in reaches} - {"canals"}
    assert set(full["provenance"]["geometry_sha256"]) == set(full["reaches"])
    rivers = [r for r in reaches if r["kind"] == "river-routing"]
    replay = {"reaches": rivers, "hindcast": {"as_of": "2026-12-01T00:00:00Z"}}
    display_water.publish(region, tmp_path, replay)
    subset = json.loads(file.read_bytes())
    display_water.validate(subset)
    assert set(subset["reaches"]) == {r["id"] for r in rivers}
    assert full["geojson"] == subset["geojson"]
    with pytest.raises(ValueError, match="absent"):
        display_water.publish(region, tmp_path, {"reaches": [{"id": "typo"}, *rivers]})
