"""The network's residence and exposure times by spring and neap tide (#197)."""

import itertools
import json
import math

import numpy as np
import pytest

fdmr_py = pytest.importorskip("fdmr_py")

from fdmr_runner import network_timescales as nt  # noqa: E402

DAY = 86_400
STEP = 900
M2 = 12.42 * 3600
SPRING_NEAP = 6 * DAY  # shortened from 14.77 days, so a short record holds both
T0 = 1_795_132_800  # 2026-11-20T00:00Z


def amplitude(t):
    return 1.0 + 0.5 * np.cos(2 * np.pi * (t - T0) / SPRING_NEAP)


def publish(tmp_path, days=10):
    """A published network reach: channel 0 (2 km, east, in the area) then
    channel 1 (4 km) to the sea at junction 2, the tide running along both:
    level a(t) cos(wt), current 0.1 a(t) sin(wt) m/s seaward, so water near
    channel 0's lower end crosses into channel 1 on each ebb and comes back
    on the flood."""
    pub = tmp_path / "published" / "latest"
    (pub / "geometry").mkdir(parents=True)
    (pub / "net").mkdir()
    geo = {
        "reach": "net", "dims": 1, "network": True,
        "elements": [{"id": 1, "up": 1, "down": 2, "start_m": 0.0, "end_m": 2000.0},
                     {"id": 2, "up": 2, "down": 3, "start_m": 0.0, "end_m": 4000.0}],
        "nodes": [{"id": 1, "lon": -121.00, "lat": 38.0}, {"id": 2, "lon": -121.02, "lat": 38.0},
                  {"id": 3, "lon": -121.06, "lat": 38.0, "kind": "stage_boundary"}],
        "lines": [[[-121.00, 38.0], [-121.02, 38.0]], [[-121.02, 38.0], [-121.06, 38.0]]],
        "pools": [], "links": [],
    }
    (pub / "geometry" / "net.json").write_text(json.dumps(geo))
    names = []
    for d in range(days):
        a = T0 + d * DAY
        t = a + STEP * np.arange(DAY // STEP)
        amp = amplitude(t)
        level = amp * np.cos(2 * np.pi * (t - T0) / M2)
        u = 0.1 * amp * np.sin(2 * np.pi * (t - T0) / M2)
        q = np.repeat((10.0 * u)[:, None], 2, axis=1)
        name = f"2026-11-{20 + d:02d}"
        names.append(name)
        fdmr_py.write_field_file(str(pub / "net" / f"{name}.fdf"), "net", 1, 2, 1, len(t), int(a), STEP, [
            ("flow_up", "m3/s", True, q.ravel().tolist()), ("flow_down", "m3/s", True, q.ravel().tolist()),
            ("area", "m2", True, np.full((len(t), 2), 10.0).ravel().tolist()),
            ("level", "m", True, np.repeat(level[:, None], 2, axis=1).ravel().tolist())])
        z = np.zeros((len(t), 3)).ravel().tolist()
        fdmr_py.write_field_file(str(pub / "net" / f"{name}.nodes.fdf"), "net:nodes", 1, 3, 1, len(t), int(a), STEP, [
            ("inflow", "m3/s", True, z), ("export", "m3/s", True, z), ("withdrawal", "m3/s", True, z),
            ("volume", "m3", True, np.full((len(t), 3), np.nan).ravel().tolist())])
    end = T0 + days * DAY - STEP
    now = datetime_utc(end)
    (pub / "reach.json").write_text(json.dumps({"id": "net", "now": now, "time": {"days": names}}))
    return pub


def datetime_utc(t):
    from datetime import datetime, timezone

    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


CFG = {"reach": "net", "spacing_m": 500.0, "per_point": 8, "min_days": 2.0, "dispersion_m2s": 1.0,
       "areas": [{"name": "the upper channel", "polygon": [[-121.02, 37.9], [-121.02, 38.1], [-120.9, 38.1], [-120.9, 37.9]]}]}


def test_spring_and_neap_are_the_high_waters_of_the_largest_and_smallest_tidal_day():
    t = T0 + STEP * np.arange(10 * DAY // STEP)
    level = amplitude(t) * np.cos(2 * np.pi * (t - T0) / M2)
    hw = nt.high_waters(t, level)
    assert len(hw) == pytest.approx(10 * DAY / M2, abs=1)
    assert all(b - a > 8 * 3600 for a, b in itertools.pairwise(hw))
    tides = nt.pick_tides(t, level, float(t[-1]), 2.0)
    (s_name, s_t, s_r), (n_name, n_t, n_r) = tides
    assert (s_name, n_name) == ("spring", "neap") and s_r > 2.5 and n_r < 1.5
    # The largest range is about the spring-neap cycle's peaks (T0 and T0 + 6 days), the smallest about its trough (T0 + 3 days).
    assert min(abs(s_t - T0 - k * SPRING_NEAP) for k in (0, 1)) < M2
    assert abs(n_t - T0 - SPRING_NEAP / 2) < M2
    # None in the last 2 days, and none whose tidal day runs off the record.
    assert nt.pick_tides(t, level, float(t[-1]), 9.9) == []


def test_water_that_leaves_on_the_ebb_and_comes_back_on_the_flood_is_counted_as_returning(tmp_path):
    pub = publish(tmp_path)
    reach = nt.load_reach(pub / "geometry" / "net.json", pub / "net")
    masks = nt.place_areas(reach, CFG["areas"])
    assert masks.tolist() == [2, 0]  # channel 0 in the area (bit 1), channel 1 not
    pts = nt.seed_points(reach, masks, 500.0)
    assert [(c, round(f, 3)) for c, f, *_ in pts] == [(0, 0.125), (0, 0.375), (0, 0.625), (0, 0.875)]
    assert pts[0][2] == pytest.approx(-121.0025) and pts[0][3] == pytest.approx(38.0)
    out = nt.run(CFG, pub)
    assert out["areas"] == ["the upper channel"] and out["point_fields"][:4] == ["lon", "lat", "residence_median_days",
                                                                               "exposure_median_days"]
    spring, neap = out["tides"]
    assert (spring["tide"], neap["tide"]) == ("spring", "neap")
    assert spring["tidal_day_range_m"] > neap["tidal_day_range_m"]
    assert spring["run_days"] == neap["run_days"] > 2.0  # the same time each, so the maps compare
    for tide in (spring, neap):
        s = tide["areas"][0]["scales"]
        assert tide["parcels"] == 32 and s["parcels"] == 32
        # Water near the lower end leaves on the first ebb and comes back on the flood.
        assert s["returned"] > 0.2 and s["return_coefficient"] > 0.05
        assert s["exposure_days"]["mean"] > s["residence_days"]["mean_at_least"]
        assert len(tide["points"]) == 4 and all(-121.02 < p[0] < -121.0 for p in tide["points"])
    # The point nearest the boundary leaves soonest; its median residence time is known.
    lowest = spring["points"][-1]
    assert lowest[2] is not None and lowest[2] < spring["run_days"]
    # The same seed gives the same maps.
    again = nt.run(CFG, pub)
    assert again["tides"][0]["points"] == spring["points"]
    json.dumps(out, allow_nan=False)


def test_the_cycle_writes_the_file_and_the_next_publish_carries_it(tmp_path):
    region = tmp_path / "region"
    region.mkdir()
    lines = ['reach = "net"', "spacing_m = 1000.0", "per_point = 2", "min_days = 2.0",
             "[[areas]]", 'name = "the upper channel"', f"polygon = {json.dumps(CFG['areas'][0]['polygon'])}"]
    (region / "network_timescales.toml").write_text("\n".join(lines) + "\n")
    publish(tmp_path / "work")
    work = tmp_path / "work"
    assert nt.main([str(region), str(work)]) == 0
    out = json.loads((work / nt.FILE).read_text())
    assert [t["tide"] for t in out["tides"]] == ["spring", "neap"]
    # A publish into work/published copies it beside the reach's day files and names it.
    folder = tmp_path / "next" / "net"
    folder.mkdir(parents=True)
    entry = {}
    nt.carry(work / "published", folder, entry)
    assert entry == {"timescales": "timescales.json"} and json.loads((folder / "timescales.json").read_text()) == out
    nothing = {}
    nt.carry(tmp_path / "elsewhere" / "published", folder, nothing)
    assert nothing == {}
    assert nt.main([str(tmp_path), str(work)]) == 0  # no network_timescales.toml: nothing to do


def test_the_engine_keeps_each_releases_visits_by_channel(tmp_path):
    pub = publish(tmp_path, days=2)
    reach = nt.load_reach(pub / "geometry" / "net.json", pub / "net")
    e = nt.engine(reach, T0, 1, 0.0)
    with pytest.raises(ValueError):
        e.set_place_areas([1, 1, 1])  # two channels, no pools
    e.set_area(1)
    e.set_place_areas([2])
    e.add_release(0, 0.5, float(T0), 1.0, 3, tag=7)
    e.step_to(T0 + 3600.0)
    v = nt.visits(e, 0)
    assert v["tag"].tolist() == [7, 7, 7] and v["open"].all() and v["now"].all()
    assert np.allclose(v["inside_s"], 3600.0, atol=60.0) and np.isnan(v["first_out"]).all()
    w = nt.visits(e, 1)
    assert len(w["tag"]) == 3 and math.isclose(w["first_in"][0], T0 + 60.0)
    assert nt.visits(e, 2)["tag"].tolist() == []
