"""Tidal marsh beside the Bay mesh as storage (#134): the tide reaches a
marsh plain through its creek from the mesh's water, not ground behind a
levee; each unit's table is put on the mesh's own datum at its mouth."""

import json
import math

import numpy as np

from fdmr_plugins.flooded import Ground, metres_per_lon
from fdmr_runner import marsh_build
from fdmr_runner.bay import storage_units

LAT0, LON0 = 38.1, -122.3
DLAT = 0.00003
ROWS, COLS = 210, 300
STATION = {"id": "0", "name": "test", "lon": LON0, "lat": LAT0, "mhhw": 1.865, "msl": 1.046, "mllw": 0.11}
CFG = {"margin_m": 100.0, "reach_above_mhhw_m": 0.3, "pool_cells": 3, "group_m": 2000.0}


def ground() -> Ground:
    """Water (the mesh's) west of column 60; a bank at 3 m to column 99 cut by a
    creek at 0 m (rows 90 to 98); the marsh plain at 1.5 m east of it, with a pond
    at 0.5 m inside a levee at 3 m (rows 30 to 74, columns 210 to 269)."""
    z = np.full((ROWS, COLS), 1.5)
    z[:, :60] = -2.0
    z[:, 60:99] = 3.0
    z[90:99, 60:99] = 0.0
    z[30:75, 210:270] = 3.0
    z[36:69, 216:264] = 0.5
    dlon = DLAT * 111_000.0 / metres_per_lon(LAT0)
    return Ground(z, LON0, LAT0, dlon, DLAT)


def corners(g: Ground, c0: int, c1: int) -> list:
    """The ground's box between columns c0 and c1, as (lon, lat) corners."""
    w, e = g.west + c0 * g.dlon, g.west + c1 * g.dlon
    n, s = g.north, g.north - ROWS * g.dlat
    return [(w, s), (e, s), (e, n), (w, n)]


def test_the_tide_reaches_marsh_through_its_creek_and_not_behind_a_levee():
    g = ground()
    sq = corners(g, 0, 60)
    geom = {"lon": [p[0] for p in sq], "lat": [p[1] for p in sq], "triangles": [[0, 1, 2], [0, 2, 3]]}
    outline = corners(g, 99, 300)
    area = {"osm": "way/1", "kind": "marsh", "area_m2": 1e6}
    rec = marsh_build.build_area(area, CFG, geom, [STATION], lambda e: [outline + [outline[0]]], lambda box: g)
    assert len(rec["units"]) == 1
    u = rec["units"][0]
    cell = g.dlat * 111_000.0 * g.dlon * metres_per_lon(LAT0)
    plain = (ROWS * (COLS - 99) - 45 * 60) * cell  # the marsh less the pond and its levee
    assert abs(u["area_km2"] * 1e6 - plain) < 0.03 * plain
    # Its prism is the plain's water between the station's low and high water: 0.365 m over it.
    assert abs(u["prism_m3"] - plain * (1.865 - 1.5)) < 0.03 * plain * 0.365
    assert u["levels"][-1] == round(1.865 + 0.3, 3) and u["ground_m"][1] == 1.5
    # Without its creek, the bank keeps the tide out.
    z = g.z.copy()
    z[90:99, 60:99] = 3.0
    shut = Ground(z, g.west, g.north, g.dlon, g.dlat)
    rec = marsh_build.build_area(area, CFG, geom, [STATION], lambda e: [outline + [outline[0]]], lambda box: shut)
    assert "skipped" in rec


def test_a_units_table_is_put_on_the_meshs_datum_at_its_mouth(tmp_path):
    unit = {"mouth": [-122.3, 38.1], "area_km2": 1.0, "prism_m3": 3.65e5, "levels": [1.5, 1.865, 2.165],
            "volumes": [0.0, 3.65e5, 6.65e5]}
    (tmp_path / "marsh_storage.json").write_text(json.dumps({
        "reach_m": 500.0, "areas": [{"osm": "way/1", "msl_m": 1.046, "units": [unit]},
                                    {"osm": "way/2", "msl_m": 1.0, "units": [{**unit, "mouth": [-121.0, 38.1]}]}]}))
    lon = np.array([-122.31, -122.3001, -122.29])
    lat = np.array([38.1, 38.1, 38.1])
    mean = np.array([0.1, -0.02, 0.0])  # the mesh's mean level at each node, its own datum
    out = storage_units(tmp_path, lon, lat, mean)
    assert len(out) == 1  # the second unit's mouth is far from every node
    u = out[0]
    assert u["node"] == 1 and u["name"] == "way/1#0" and u["reach_m"] == 500.0
    # NAVD88 less the station's mean sea level, plus the mesh's mean there.
    assert all(math.isclose(a, b - 1.046 - 0.02, abs_tol=1e-9) for a, b in zip(u["levels"], unit["levels"]))
    assert u["volumes"] == unit["volumes"]
    assert storage_units(tmp_path / "none", lon, lat, mean) is None


def test_an_outline_is_read_from_openstreetmaps_own_api():
    from fdmr_adapters import osm

    xml = b"""<osm><node id="1" lon="-122.0" lat="38.0"/><node id="2" lon="-122.1" lat="38.0"/>
    <node id="3" lon="-122.1" lat="38.1"/><way id="10"><nd ref="1"/><nd ref="2"/></way>
    <way id="11"><nd ref="2"/><nd ref="3"/><nd ref="1"/></way>
    <relation id="5"><member type="way" ref="10" role="outer"/><member type="way" ref="11" role="outer"/></relation></osm>"""
    asked = []

    def get(url, timeout):
        asked.append(url)
        return xml

    assert osm.outline_api("relation/5", get) == [[(-122.0, 38.0), (-122.1, 38.0)],
                                                  [(-122.1, 38.0), (-122.1, 38.1), (-122.0, 38.0)]]
    assert asked == ["https://api.openstreetmap.org/api/0.6/relation/5/full"]
    assert osm.outline_api("way/11", get)[0][-1] == (-122.0, 38.0)
