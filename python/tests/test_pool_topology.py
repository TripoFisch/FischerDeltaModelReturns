"""Real shoreline paths can be unordered, open, or as short as one edge."""

import json

import pytest
from shapely.geometry import Point, shape

from fdmr_runner import pool_water


def generate(tmp_path, edges):
    (tmp_path / "dsm2.toml").write_text('[pool_water.pond]\nosm=["relation/123"]\n')
    ways = [{"type": "way", "geometry": [{"lon": x, "lat": y} for x, y in edge]} for edge in edges]
    response = {"elements": [{"type": "relation", "id": 123, "members": ways}]}
    return pool_water.build(tmp_path, osm_get=lambda _: response)["pools"]["pond"]


def test_open_shore_cannot_draw_a_diagonal(tmp_path):
    with pytest.raises(ValueError, match="incomplete"):
        generate(tmp_path, [[(0, 0), (0, .01), (.01, .01)]])


def test_join_loose_ways_without_filling_an_island_or_linking_ponds(tmp_path):
    first = [(0, 0), (.01, 0), (.01, .01), (0, .01)]
    last = [(0, 0), (0, .01)]
    hole = [(.003, .003), (.003, .007), (.007, .007), (.007, .003), (.003, .003)]
    other = [(.02, 0), (.02, .01), (.03, 0), (.02, 0)]
    data = generate(tmp_path, [hole, first, other, last])
    polys = data["polygons"]
    geom = shape({"type": "MultiPolygon", "coordinates": polys})
    assert geom.is_valid and len(polys) == 2
    assert geom.contains(Point(.001, .001)) and geom.contains(Point(.021, .001))
    assert not geom.contains(Point(.005, .005)) and not geom.contains(Point(.015, .001))
    assert not data.get("outline")
    assert all(geom.covers(Point(p)) for p in json.loads(json.dumps(data["points"])))


def test_legacy_supplement_is_bound_to_one_pool(tmp_path):
    from fdmr_plugins.dsm2 import grid

    data = {"points": [[1, 1]], "outline": [[[0, 0], [1, 1], [2, 0]]]}
    polygons = [[[[0, 0], [3, 0], [0, 3], [0, 0]]]]
    legacy = tmp_path / "pool_water.json"
    legacy.write_text(json.dumps({"pools": {"lake": data}}))
    (tmp_path / "pool_polygons.json").write_text(json.dumps({
        "lake": {"source_sha256": pool_water.pool_digest(data), "polygons": polygons}
    }))
    mapped = pool_water.mapped_pools(tmp_path)
    extras = grid.Extras([{"id": "lake"}], [], [], [], [])
    geo = grid.add_extras({"nodes": []}, extras, {}, {}, water={"lake": data["points"]},
                          polygons={"lake": mapped["lake"]["polygons"]})
    assert geo["pools"] == [{"id": "lake", "nodes": [], "points": data["points"], "polygons": polygons}]
    data["points"] = [[1, 2]]
    legacy.write_text(json.dumps({"pools": {"lake": data}}))
    assert "polygons" not in pool_water.mapped_pools(tmp_path)["lake"]


def test_frozen_region_keeps_valid_areas_and_all_particle_inputs():
    from pathlib import Path

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    original = json.loads((region / "pool_water.json").read_bytes())["pools"]
    prepared = pool_water.mapped_pools(region)
    assert original.keys() == prepared.keys()
    for name, data in prepared.items():
        assert data["points"] == original[name]["points"]
        area = shape({"type": "MultiPolygon", "coordinates": data["polygons"]})
        assert area.is_valid
        # Input particles round to 5 decimals. Never move them to fit a bank.
        assert all(area.distance(Point(p)) < .000008 for p in data["points"])
