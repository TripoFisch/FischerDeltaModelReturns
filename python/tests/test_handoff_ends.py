"""A river reach's drawn line ends where it hands its water over (#187): cut
at the next model's junction when routed on past it, carried on to the next
reach where it would stop short, and started at the split that feeds it."""

import json
import math
from pathlib import Path

import numpy as np
import pytest

from fdmr_adapters import osm
from fdmr_plugins.river_routing.centreline import Centreline
from fdmr_plugins.river_routing.model import Element
from fdmr_runner import flood
from fdmr_runner.geometry import along, bridge_to, build_from_line
from fdmr_runner.publish import drawn_elements


@pytest.mark.parametrize("name", ["sf-bay-delta", "rhine-meuse", "columbia", "ny-harbor"])
def test_registered_river_ends_match_the_real_reaches(name, tmp_path):
    from fdmr_plugins.river_routing.model import elements_for
    from fdmr_runner.publish import element_lines, join_at, register_river_paths
    from fdmr_runner.region import load_region

    root = Path(__file__).resolve().parents[2] / "regions" / name
    region = load_region(root)
    courses = json.loads((root / "river_paths.json").read_bytes()).get("courses", {})
    geometries = {}
    (tmp_path / "geometry").mkdir()
    for reach in region.reaches:
        if reach["kind"] != "river-routing":
            continue
        key = reach["id"]
        raw = json.loads((root / f"{key}.json").read_bytes())
        line = Centreline(raw["coords"], raw["chainage_m"])
        elements = elements_for(raw.get("model_length_m", max(raw["gauges_m"].values(), default=0)))
        elements = elements[:drawn_elements(line, elements, reach.get("drawn_to"))]
        lines = element_lines(line, elements)
        original = json.loads(json.dumps(lines))
        register_river_paths(root, key, lines)
        assert len(lines) == len(elements)
        changed = courses.get(key, {}).get("segments", {})
        for i in range(1, len(lines) - 1):
            assert lines[i] == changed.get(str(i), original[i])
        assert all(a[-1] == b[0] for a, b in zip(lines, lines[1:]))
        geometries[key] = lines
        geo = {"lines": lines, "elements": [{"start_m": e.start, "end_m": e.end} for e in elements]}
        (tmp_path / "geometry" / f"{key}.json").write_text(json.dumps(geo))
    for h in region.handoffs:
        a, b = h["from"], h["to"]
        if a not in geometries or b not in geometries:
            continue
        assert any(geometries[a][-1][-1] in segment for segment in geometries[b]), (a, b)
        if h.get("share"):
            assert join_at(tmp_path, a, b) == 0.0
    if name == "sf-bay-delta":
        sac = next(r for r in region.reaches if r["id"] == "river")
        assert geometries["river"][-1][-1] == sac["drawn_to"]


def test_river_registration_refuses_a_changed_source(tmp_path):
    from fdmr_runner.publish import register_river_paths

    asset = {"schema": 1, "reaches": {"r": {"end": {"original": [[4, 52]], "replacement": [[4.001, 52]]}}}}
    (tmp_path / "river_paths.json").write_text(json.dumps(asset))
    with pytest.raises(ValueError, match="recheck end"):
        register_river_paths(tmp_path, "r", [[[3.99, 52], [4.2, 52]]])


def test_course_registration_rejects_stale_or_disconnected_bends(tmp_path):
    import hashlib
    from fdmr_runner.publish import register_river_paths

    lines = [[[3.99, 52], [4, 52]], [[4, 52], [4.1, 52]]]
    course = {"source_sha256": "stale", "segments": {"0": [[3.99, 52], [4.01, 52]]}}
    path = tmp_path / "river_paths.json"
    asset = {"schema": 1, "reaches": {}, "courses": {"r": course}}
    path.write_text(json.dumps(asset))
    with pytest.raises(ValueError, match="recheck course"):
        register_river_paths(tmp_path, "r", lines)
    course["source_sha256"] = hashlib.sha256(json.dumps(lines, separators=(",", ":")).encode()).hexdigest()
    path.write_text(json.dumps(asset))
    with pytest.raises(ValueError, match="disconnected"):
        register_river_paths(tmp_path, "r", lines)


def east_line(km: float, lat: float = 38.6) -> Centreline:
    """A straight line due east from -121.5, a point every 100 m."""
    step = 100 / (111_195 * math.cos(math.radians(lat)))
    coords = [(-121.5 + i * step, lat) for i in range(int(km * 10) + 1)]
    return Centreline(coords=coords, chainage=along(coords))


def test_a_reach_routed_past_its_handoff_is_drawn_only_to_the_element_holding_it():
    line = east_line(10)
    els = [Element(i * 1000.0, (i + 1) * 1000.0) for i in range(10)]
    assert drawn_elements(line, els, None) == 10  # no `drawn_to`: the whole reach
    # A junction 3.4 km along and 150 m off the river: the reach is drawn to the end of its fourth element.
    to = line.point_at(3400)
    assert drawn_elements(line, els, [to[0], to[1] + 150 / 111_195]) == 4
    assert drawn_elements(line, els, list(line.point_at(4600))) == 5
    # At the reach's very end, every element is drawn.
    assert drawn_elements(line, els, list(line.point_at(10_000))) == 10


def test_a_drawn_to_point_far_from_the_river_is_refused():
    line = east_line(10)
    els = [Element(i * 1000.0, (i + 1) * 1000.0) for i in range(10)]
    with pytest.raises(ValueError, match="from the reach's line"):
        drawn_elements(line, els, [-121.45, 38.62])  # about 2 km north


def test_a_mouth_off_the_main_stem_is_reached_straight_and_recorded():
    coords, chainage = [[-121.70, 38.68], [-121.68, 38.68]], [0.0, 1739.3]
    gaps = bridge_to(coords, chainage, [-121.65, 38.68], 2609.0)
    assert coords[-1] == [-121.65, 38.68] and chainage[-1] == pytest.approx(1739.3 + 2609.0)
    assert gaps == [{"lon": -121.68, "lat": 38.68, "m": 2609.0}]
    # With no crossing to make, the line is left as it is.
    assert bridge_to(coords, chainage, [-121.65, 38.68], None) == [] and len(coords) == 3


REGION = """
id = "t"
name = "test"
timezone = "UTC"
[[reaches]]
id = "r"
name = "a branch below a split"
kind = "river-routing"
top = [5.05, 52.0]
mouth = [5.30, 52.0]
[[gauges]]
reach = "r"
site = "up"
name = "its first gauge, below the split"
role = "release"
source = "rws"
lon = 5.10
lat = 52.001
[[gauges]]
reach = "r"
site = "down"
name = "downstream"
role = "main"
source = "rws"
lon = 5.20
lat = 51.999
"""


def test_a_branch_starts_at_its_split_above_its_first_gauge(tmp_path):
    (tmp_path / "region.toml").write_text(REGION)
    coords = [(5.0 + 0.01 * i, 52.0) for i in range(41)]
    g = build_from_line(tmp_path, "r", coords, "test line")
    km = 0.01 * math.cos(math.radians(52.0)) * 111.195
    assert g["coords"][0] == [5.05, 52.0] and g["top"] == [5.05, 52.0]
    assert g["gauges_m"]["up"] == pytest.approx(5 * km * 1000, abs=1)  # the release gauge 5 steps below the split
    assert g["gauges_m"]["down"] == pytest.approx(15 * km * 1000, abs=1)
    assert g["length_m"] == pytest.approx(25 * km * 1000, abs=1)


def test_a_top_far_from_the_line_is_refused(tmp_path):
    (tmp_path / "region.toml").write_text(REGION.replace("top = [5.05, 52.0]", "top = [5.05, 52.05]"))
    with pytest.raises(ValueError, match="top is .* m from the line"):
        build_from_line(tmp_path, "r", [(5.0 + 0.01 * i, 52.0) for i in range(41)], "test line")


def test_land_beside_a_reach_whose_geometry_changed_is_left_out_alone(tmp_path):
    # Built on 30 river elements and 5 creek elements; the creek now has 7.
    (tmp_path / "flood_land.json").write_text(json.dumps({
        "gauges": ["G1", "G2"], "reaches": ["river", "creek"], "elements": {"river": 30, "creek": 5},
        "cells": [[0, 0, 10, 3.5, 0, 0, 1, 1], [1, 1, 2, 3.5, 0, 0, 1, 1]]}))
    geos = {"river": {"lines": [[]] * 30}, "creek": {"lines": [[]] * 7}}
    wet = (0, 900, np.array([4.0, 4.0]), np.array([flood.OVER, flood.OVER]))
    navd = {("river", 10): wet, ("creek", 2): wet}
    gaps: list[dict] = []
    got = flood.land_flooded(tmp_path, navd, lambda r: geos[r], gaps)
    assert [c["cell"] for c in got["cells"]] == [0]  # the river's cell is still shown
    assert [g["reach"] for g in gaps] == ["creek"]


def test_ways_of_a_name_with_no_relation_are_taken_beside_another_name_s_main_stream():
    asked = []

    def get(ql):
        asked.append(ql)
        if "relation" in ql:  # only the second river is mapped as a waterway relation here
            return {"elements": [{"type": "way", "id": 2, "tags": {"name": "Bergsche Maas"}, "nodes": [3, 4],
                                  "geometry": [{"lon": 5.18, "lat": 51.74}, {"lon": 5.05, "lat": 51.72}]}]}
        return {"elements": [{"type": "way", "id": 1, "tags": {"name": "Maas"}, "nodes": [1, 3],
                              "geometry": [{"lon": 5.44, "lat": 51.81}, {"lon": 5.18, "lat": 51.74}]}]}

    got = osm.ways(["Maas", "Bergsche Maas"], (5.0, 51.7, 5.5, 51.9), get=get)
    assert len(asked) == 2 and '"name"~"^(Maas)$"' in asked[1]
    assert [s[0][0] for s in got] == [3, 1]


def test_a_published_reach_stops_at_its_drawn_to_and_its_fields_with_it(tmp_path):
    """End to end on the plain test region (as test_publish_cycle): the river
    given a `drawn_to` two thirds of the way down publishes only the elements
    to there, its day files hold as many, and their flow is the whole run's."""
    import shutil
    import time
    from pathlib import Path

    import fdmr_py

    from fdmr_runner import publish
    from fdmr_store import ChannelMeasurement, Store, Value

    step, day = 900, 86_400
    src = Path(__file__).resolve().parents[2] / "regions" / "test-colorado"
    now = int(time.time()) // step * step - 2 * step
    (tmp_path / "store").mkdir()
    store = Store(tmp_path / "store" / "fdmr.sqlite")
    t0 = (now - 3 * day) // step * step
    for site, q in {"09380000": 350.0, "09402500": 380.0}.items():
        store.put_values("usgs", site, "discharge", "m3/s",
                         [Value(t, q * (1 + 0.2 * math.sin(2 * math.pi * (t % day) / day))) for t in range(t0, now + 1, step)])
        store.put_channel_measurements("usgs", site, [ChannelMeasurement(now - 365 * day + i * day, f, 20 * f**0.6, 8 * f**0.3, f / (20 * f**0.6))
                                                      for i, f in enumerate(range(100, 1300, 100))])

    def run(region: Path, out: str):
        cdir = publish.publish(region, store, tmp_path / out, days=1, datums={}, ahead=1)
        geo = json.loads((cdir / "geometry" / "river.json").read_text(encoding="utf-8"))
        name = json.loads((cdir / "index.json").read_text(encoding="utf-8"))["time"]["days"][0]
        _, _, n_el, _, k, _, _, fields = fdmr_py.read_field_file(str(cdir / "river" / f"{name}.fdf"))
        return geo, n_el, k, dict((f, v) for f, _, v in fields)["flow"]

    whole = run(src, "whole")
    region = tmp_path / "region"
    shutil.copytree(src, region)
    line = json.loads((region / "river.json").read_text(encoding="utf-8"))
    to = line["coords"][len(line["coords"]) * 2 // 3]
    text = (region / "region.toml").read_text(encoding="utf-8")
    drawn = f'kind = "river-routing"\ndrawn_to = [{to[0]}, {to[1]}]\n'
    (region / "region.toml").write_text(text.replace('kind = "river-routing"\n', drawn, 1), encoding="utf-8")
    geo, n_el, k, flow = run(region, "cut")

    n = len(whole[0]["elements"])
    assert 0 < len(geo["elements"]) == len(geo["lines"]) == n_el < n
    assert geo["elements"] == whole[0]["elements"][:n_el] and geo["lines"] == whole[0]["lines"][:n_el]
    end = geo["lines"][-1][-1]
    assert math.hypot((end[0] - to[0]) * math.cos(math.radians(to[1])), end[1] - to[1]) * 111_195 < 1500  # within an element
    full = np.array(whole[3]).reshape(whole[2], whole[1])
    assert np.allclose(np.array(flow).reshape(k, n_el), full[:, :n_el])


def test_channels_the_river_draws_are_named_by_their_place_in_the_network():
    """#189: region.toml `drawn_by_from` names DWR's channels by number; the index gives their place in the geometry."""
    from fdmr_runner.publish import channel_places

    geometry = {"elements": [{"id": 1}, {"id": 700}, {"id": 2}, {"id": 701}]}
    assert channel_places(geometry, [700, 701]) == ([1, 3], [])
    assert channel_places(geometry, [700, 999]) == ([1], [999])


def test_the_sacramento_hands_over_with_dwrs_channels_above_node_330_drawn_by_it():
    """#189: DWR's dead-end channels 700-703 above node 330 are the Sacramento's own water, drawn by the river reach."""
    import tomllib
    from pathlib import Path

    toml = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta" / "region.toml"
    hs = tomllib.loads(toml.read_text(encoding="utf-8"))["handoffs"]
    (h,) = [h for h in hs if h["from"] == "river" and h["to"] == "delta"]
    assert h["node"] == 330 and h["drawn_by_from"] == [700, 701, 702, 703]
