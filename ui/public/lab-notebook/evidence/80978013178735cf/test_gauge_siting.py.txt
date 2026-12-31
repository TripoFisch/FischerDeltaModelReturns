"""Historical metadata and physical diagnostic regressions. No service calls."""

import csv
import hashlib
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def summary():
    return json.loads((HERE / "summary.json").read_bytes())


def test_plans_and_inputs():
    sources = json.loads((HERE / "inputs.json").read_bytes())
    for label, h in sources["inputs"].items():
        if label.startswith("study/"):
            assert hashlib.sha256((HERE / label[6:]).read_bytes()).hexdigest() == h
    assert (
        sources["inputs"]["study/plan.md"]
        == "004c9aecf7ef6eed9153bca989b855e8465d2ffdf3fcd4ec181036f43c0f633b"
    )


def test_assignment_controls():
    ids = {r["site"]: r for r in rows("identity")}
    assert len(ids) == 23
    for name, slot, j in [("MDM", "131", "144"), ("VCU", "212", "229")]:
        r = ids[name]
        assert (
            r["live_slots"]
            == r["live:ours_slots"]
            == r["current_slot"]
            == r["scorecard_slot"]
            == slot
        )
        assert r["inferred_scorecard_id"] == r["current_channel"] == j
    assert ids["MSL"]["inferred_scorecard_id"] == "529"
    assert ids["MSL"]["current_channel"] == "512"
    assert sum(r["metadata_checked"] == "1" for r in ids.values()) == 19
    quartiles = summary()["quartiles"]
    assert all(not q["both_overlays_exposed"] for q in quartiles.values())
    assert quartiles["branch_m"]["controls"] == 21
    assert quartiles["turn_250_degrees"]["controls"] == 20
    assert quartiles["turn_250_degrees"]["exposed"]["VCU.overlay"] is None
    assert quartiles["turn_250_degrees"]["exposed"]["VCU.dwr-left-bank"] is False
    assert quartiles["branch_m"]["exposed"]["MDM.overlay"]


def test_intake_location_and_earlier_node_file():
    positions = {(r["site"], r["source"]): r for r in rows("locations")}
    assert positions["ccw", "ccwd-intake"]["channel"] == "230"
    assert float(positions["ccw", "ccwd-intake"]["marker_delta_m"]) == pytest.approx(
        884.09, abs=0.2
    )
    assert float(positions["VCU", "dwr-left-bank"]["marker_delta_m"]) == pytest.approx(
        172.19, abs=0.2
    )
    assert positions["MDM", "usgs-bed-center"]["closest"] == "145"
    x = summary()
    assert x["issue"]["published"] == "2026-12-31T06:37:35Z"
    assert x["issue"]["from"] == "2026-12-31T07:00:00Z"
    y = x["separate_earlier_check"]
    assert y["cycle"] != x["issue"]["cycle"]
    assert y["nodes"]["191"]["export_hours"] == 24
    assert y["nodes"]["80"]["export_hours"] == 0
    for node in y["nodes"].values():
        assert max(abs(v) for v in node["unallocated_m3s"]) < 0.0001
    assert all(r["samples"] == "24" for r in rows("spatial"))


def test_volume_and_false_positives():
    storage = rows("storage")
    assert len(storage) == 55
    assert all(
        int(r["median_exclusive_m3"]) <= int(r["median_near_m3"]) for r in storage
    )
    assert all(float(r["median_model_over_near"]) < 1 for r in storage)
    cases = {
        (r["channel"], r["method"]): r
        for r in rows("alternatives")
        if r["grid_m"] == "2"
    }
    assert int(cases["213", "raw"]["found"]) == 23
    assert int(cases["213", "midpoints"]["found"]) == 2
    assert int(cases["213", "mapped"]["found"]) == 22
    assert int(cases["258", "mapped"]["found"]) == 18
    for case in cases.values():
        assert (
            0
            <= int(case["minus25"])
            <= int(case["unshifted"])
            <= int(case["plus25"])
            <= int(case["section_hours"])
        )


def test_forks_and_ends(monkeypatch):
    shapely = pytest.importorskip("shapely", minversion="2")
    pytest.importorskip("pyproj")
    monkeypatch.syspath_prepend(str(HERE))
    from siting_map import closest_branch, turn

    bends = shapely.LineString([(0, 0), (10, 0), (10, 15)])
    assert turn(bends, 10, 10) == 90.0
    assert turn(bends, 10, 10.01) is None
    assert turn(bends, 3, 3) == 0.0
    graph = {1: [(2, 5)], 2: [(1, 5), (3, 4), (4, 8)], 3: [(2, 4)], 4: [(2, 8)], 5: []}
    assert closest_branch(graph) == {1: (5, 2), 2: (0, 2), 3: (4, 2), 4: (8, 2)}


def test_no_divider_through_missing_cells(monkeypatch):
    np = pytest.importorskip("numpy")
    s = pytest.importorskip("shapely", minversion="2")
    pytest.importorskip("pyproj")
    pytest.importorskip("rasterio")
    monkeypatch.syspath_prepend(str(HERE))
    from siting_bed import connected, divider, water_test

    bounds = np.arange(-150.0, 151.0, 5.0)
    z = np.full(len(bounds) - 1, -2.0)
    z[29:31] = 2.0
    ok, ridge = divider(bounds, z, 0.5, 100.0)
    assert ok and ridge[1] == 10
    missing = z.copy()
    missing[30] = np.nan
    assert divider(bounds, missing, 0.5, 100.0) == (None, None)
    assert connected(bounds, missing, 0.5) is None
    p, n = np.array([0, 0]), np.array([1, 0])
    # Low fields behind a levee are insufficient. Require water on both sides.
    field = s.box(-100, -1, -5, 1)
    assert water_test(field, p, n, bounds, z, ridge) == (None, None)
    water = field.union(s.box(5, -1, 100, 1))
    assert water_test(water, p, n, bounds, z, ridge) == (ridge, ridge)
    assert connected(bounds, z, 2.1) == (-150.0, 150.0, False)
