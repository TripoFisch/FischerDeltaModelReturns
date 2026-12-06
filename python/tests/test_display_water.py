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
def test_invalid_mask_is_not_published(tmp_path, bad):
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
    with pytest.raises(ValueError):
        display_water.publish(tmp_path, out, {"reaches": [{"id": "tidal"}]})
    assert not (out / "display_water.json").exists()


def test_reviewed_region_assets_validate():
    root = Path(__file__).resolve().parents[2]
    for region in ("rhine-meuse", "columbia"):
        display_water.validate(json.loads((root / "regions" / region / "display_water.json").read_text(encoding="utf-8")))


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
