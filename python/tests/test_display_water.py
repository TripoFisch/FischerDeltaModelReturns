"""Cartographic masks cannot silently become hydraulic geometry."""
import copy
import json
from pathlib import Path

import pytest

from fdmr_runner import display_water


def sample():
    return {"schema": 1, "scope": "display-only", "reaches": ["tidal"], "coverage_bbox": [0, 0, 3, 3],
            "provenance": {"source": "test", "url": "https://example.test/water"},
            "geojson": {"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": {
                "type": "Polygon", "coordinates": [[[0, 0], [3, 0], [3, 3], [0, 0]],
                                                   [[1, 1], [2, 1], [2, 2], [1, 1]]]}}]}}


def test_publish_preserves_exact_asset_and_does_not_modify_reach_geometry(tmp_path):
    region, cycle = tmp_path / "region", tmp_path / "cycle"
    region.mkdir()
    cycle.mkdir()
    raw = json.dumps(sample(), indent=2).encode()
    (region / "display_water.json").write_bytes(raw)
    index = {"reaches": [{"id": "tidal", "elements": 12, "geometry": "geometry/tidal.json"}]}
    before = copy.deepcopy(index["reaches"])
    display_water.publish(region, cycle, index)
    assert (cycle / index["display_water"]).read_bytes() == raw
    assert index["reaches"] == before
    with pytest.raises(ValueError, match="absent"):
        display_water.publish(region, cycle, {"reaches": []})


@pytest.mark.parametrize("bad", ["scope", "ring", "nan", "coverage", "type", "provenance"])
@pytest.mark.parametrize("hindcast", [False, True])
def test_invalid_mask_is_not_published(tmp_path, bad, hindcast):
    data = sample()
    ring = data["geojson"]["features"][0]["geometry"]["coordinates"][0]
    if bad == "scope":
        data["scope"] = "hydraulic"
    elif bad == "ring":
        ring.pop()
    elif bad == "nan":
        ring[1][0] = float("nan")
    elif bad == "coverage":
        ring[1][0] = 4
    elif bad == "type":
        data["geojson"]["features"][0]["geometry"]["type"] = "LineString"
    else:
        data["provenance"] = {}
    (tmp_path / "display_water.json").write_text(json.dumps(data))
    out = tmp_path / "out"
    out.mkdir()
    index = {"reaches": [{"id": "river" if hindcast else "tidal"}]}
    if hindcast:
        index["hindcast"] = {"as_of": "2026-12-01T00:00:00Z"}
    with pytest.raises(ValueError):
        display_water.publish(tmp_path, out, index)
    assert not (out / "display_water.json").exists()


def test_reviewed_region_assets_validate():
    root = Path(__file__).resolve().parents[2]
    for region in ("rhine-meuse", "columbia", "ny-harbor"):
        display_water.validate(json.loads((root / "regions" / region / "display_water.json").read_text(encoding="utf-8")))


@pytest.mark.parametrize("region", ["rhine-meuse", "columbia"])
def test_river_only_hindcast_omits_inapplicable_reviewed_tidal_mask(tmp_path, region):
    from fdmr_runner.region import load_region

    region_dir = Path(__file__).resolve().parents[2] / "regions" / region
    rivers = [{"id": r["id"]} for r in load_region(region_dir).reaches if r.get("kind") == "river-routing"]
    assert rivers
    index = {"reaches": rivers, "hindcast": {"as_of": "2026-12-01T00:00:00Z"}}
    before = copy.deepcopy(index)
    display_water.publish(region_dir, tmp_path, index)
    assert index == before
    assert not (tmp_path / "display_water.json").exists()
    # A live cycle missing all mask targets still fails; no silent fallback.
    with pytest.raises(ValueError, match="absent"):
        display_water.publish(region_dir, tmp_path, {"reaches": rivers})


def test_hindcast_keeps_applicable_mask_and_refuses_partial_targets(tmp_path):
    region, cycle = tmp_path / "region", tmp_path / "cycle"
    region.mkdir()
    cycle.mkdir()
    data = sample()
    raw = json.dumps(data, indent=2).encode()
    (region / "display_water.json").write_bytes(raw)
    index = {"reaches": [{"id": "tidal"}], "hindcast": {"as_of": "2026-12-01T00:00:00Z"}}
    display_water.publish(region, cycle, index)
    assert (cycle / index["display_water"]).read_bytes() == raw
    data["reaches"].append("another-tidal-reach")
    (region / "display_water.json").write_text(json.dumps(data))
    with pytest.raises(ValueError, match="absent"):
        display_water.publish(region, cycle, index)


def test_cycle_publish_refuses_broken_configured_mask_before_touching_current(tmp_path, monkeypatch):
    from fdmr_runner import publish

    region, output = tmp_path / "region", tmp_path / "output"
    region.mkdir()
    output.mkdir()
    (region / "display_water.json").write_text('{"schema":1,"scope":"hydraulic"}')
    current = output / "current"
    current.write_bytes(b"previous valid published cycle")
    monkeypatch.setattr(publish, "load_region", lambda _: object())
    monkeypatch.setattr(publish, "cycle_times", lambda *args: pytest.fail("must refuse before building"))
    with pytest.raises(ValueError, match="display-only"):
        publish.publish(region, None, output, days=1)
    assert current.read_bytes() == b"previous valid published cycle"
    assert sorted(p.name for p in output.iterdir()) == ["current"]
