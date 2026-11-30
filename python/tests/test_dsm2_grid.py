import json

import pytest

import fdmr_geo
from fdmr_plugins.dsm2 import grid
from fdmr_runner.publish import add_reach


def test_utm_round_trip_and_central_meridian():
    # The forward series is fdmr_geo's, on WGS84; GRS80's flattening differs
    # from it by 2e-11, a tenth of a millimetre here.
    assert grid.utm_to_lonlat(500_000.0, 4_200_000.0, 10)[0] == pytest.approx(-123.0, abs=1e-12)
    for lon, lat in [(-121.5, 38.05), (-122.4, 37.8), (-120.9, 39.0)]:
        x, y = fdmr_geo.utm(lon, lat, 10)
        back = grid.utm_to_lonlat(float(x), float(y), 10)
        assert back[0] == pytest.approx(lon, abs=1e-8) and back[1] == pytest.approx(lat, abs=1e-8)


def test_utm_scale_is_right():
    # One degree of latitude near 38 N is about 111 km.
    _, lat0 = grid.utm_to_lonlat(500_000.0, 4_150_000.0, 10)
    _, lat1 = grid.utm_to_lonlat(500_000.0, 4_150_000.0 + 0.9996 * 111_000, 10)
    assert 111_000 / 111_100 < lat1 - lat0 < 111_000 / 110_900


def test_lines_run_from_the_upstream_junction_and_meet_both():
    line = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)]
    # Drawn the other way round, and stopping short of both junctions.
    assert grid.orient(line, (2.1, 0.0), (-0.1, 0.0)) == [(2.1, 0.0), (2.0, 0.0), (1.0, 0.0), (0.0, 0.0), (-0.1, 0.0)]
    assert grid.orient(line, (0.0, 0.0), (2.0, 0.0)) == line


def test_geometry_lists_elements_nodes_and_lines():
    ch = [grid.Channel(1, 10, 11, 1000.0, [(0.0, 0.0), (0.01, 0.0)]), grid.Channel(2, 11, 12, 500.0, [(0.01, 0.0), (0.02, 0.0)])]
    g = grid.geometry("net", ch, {10: (0.0, 0.0), 11: (0.01, 0.0), 12: (0.02, 0.0)})
    assert g["network"] and g["elements"][1] == {"id": 2, "up": 11, "down": 12, "start_m": 0.0, "end_m": 500.0}
    assert [n["id"] for n in g["nodes"]] == [10, 11, 12] and len(g["lines"]) == 2


def test_add_reach_links_files_and_extends_the_index(tmp_path):
    src = tmp_path / "run"
    (src / "net").mkdir(parents=True)
    (src / "geometry").mkdir()
    (src / "net" / "2026-11-25.fdf").write_bytes(b"FDF1")
    (src / "geometry" / "net.json").write_text("{}")
    (src / "reach.json").write_text(json.dumps({"id": "net", "time": {"start": "x"}}))
    cdir = tmp_path / "cycle"
    cdir.mkdir()
    index = {"format_version": [1, 0], "reaches": [{"id": "river"}]}
    add_reach(cdir, src, index)
    assert (cdir / "net" / "2026-11-25.fdf").read_bytes() == b"FDF1" and not (cdir / "reach.json").exists()
    # The version is worked out at publish from what was written (#80), not here.
    assert [r["id"] for r in index["reaches"]] == ["river", "net"]


def test_width_at_a_wetted_area_is_read_between_the_tabulated_levels():
    areas, widths = [0.0, 100.0, 300.0], [10.0, 20.0, 40.0]
    assert grid.width_at(200.0, areas, widths) == pytest.approx(30.0)
    assert grid.width_at(-5.0, areas, widths) == 10.0
    assert grid.width_at(900.0, areas, widths) == 40.0
    assert grid.width_at(100.0, list(reversed(areas)), list(reversed(widths))) == pytest.approx(20.0)


def test_geometry_carries_channel_widths_when_given():
    ch = [grid.Channel(1, 10, 11, 1000.0, [(0.0, 0.0), (0.01, 0.0)])]
    g = grid.geometry("net", ch, {10: (0.0, 0.0), 11: (0.01, 0.0)}, widths=[123.44])
    assert g["elements"][0]["width_m"] == 123.4


def _tidefile(path):
    """A tidefile's channel table, bed, and gate table, as HYDRO echoes them: channels in HYDRO's order 7, 3."""
    import h5py
    import numpy as np

    ch = np.array([(3, 1000.0, 0.025, 1200.0, 20, 21), (7, 500.0, 0.032, 800.0, 21, 22)],
                  dtype=[("chan_no", "i4"), ("length", "f8"), ("manning", "f8"), ("dispersion", "f8"), ("upnode", "i4"), ("downnode", "i4")])
    gate = np.array([(b"delta_cross_channel", b"channel", b"7", 21), (b"clifton_court_gate", b"reservoir", b"CLIFTON_COURT", 72)],
                    dtype=[("name", "S32"), ("from_obj", "S16"), ("from_identifier", "S32"), ("to_node", "i4")])
    with h5py.File(path, "w") as f:
        f.create_dataset("hydro/input/channel", data=ch)
        f.create_dataset("hydro/geometry/channel_number", data=np.array([7, 3]))
        f.create_dataset("hydro/geometry/channel_bottom", data=np.array([[-10.0, -4.0], [-12.0, -6.0]]))  # (2, channels), ft
        f.create_dataset("hydro/input/gate", data=gate)


def test_each_channel_carries_its_own_manning_dispersion_and_bed(tmp_path):
    _tidefile(tmp_path / "hydro.h5")
    p = grid.read_params(tmp_path / "hydro.h5")
    # HYDRO's order, channel 7 first; dispersion and bed from feet.
    assert p[0] == {"manning": 0.032, "dispersion_m": 243.8, "bottom_m": [-3.05, -3.66]}
    assert p[1] == {"manning": 0.025, "dispersion_m": 365.8, "bottom_m": [-1.22, -1.83]}
    ch = [grid.Channel(7, 21, 22, 152.4, [(0.0, 0.0), (0.01, 0.0)])]
    g = grid.geometry("net", ch, {21: (0.0, 0.0), 22: (0.01, 0.0)}, params=p[:1])
    assert g["elements"][0]["manning"] == 0.032 and g["elements"][0]["bottom_m"] == [-3.05, -3.66]


def test_gates_are_listed_at_their_junctions(tmp_path):
    _tidefile(tmp_path / "hydro.h5")
    assert grid.read_gates(tmp_path / "hydro.h5") == [
        {"name": "delta_cross_channel", "node": 21, "channel": 7},
        {"name": "clifton_court_gate", "node": 72, "pool": "clifton_court"},
    ]
    ex = grid.Extras(pools=[], links=[], stage_nodes=[], flow_nodes=[], external=[], gates=grid.read_gates(tmp_path / "hydro.h5"))
    ch = [grid.Channel(7, 21, 22, 152.4, [(0.0, 0.0), (0.01, 0.0)])]
    nodes = {21: (0.0, 0.0), 22: (0.01, 0.0)}
    assert grid.add_extras(grid.geometry("net", ch, nodes), ex, nodes, {})["gates"][0]["channel"] == 7


def test_a_pool_carries_its_centre_when_given():
    ex = grid.Extras(pools=[{"id": "fore", "area_m2": 1e6, "bottom_m": -2.0}], links=[{"pool": "fore", "node": 10}],
                     stage_nodes=[], flow_nodes=[], external=[])
    ch = [grid.Channel(1, 10, 11, 1000.0, [(0.0, 0.0), (0.01, 0.0)])]
    nodes = {10: (0.0, 0.0), 11: (0.01, 0.0)}
    g = grid.add_extras(grid.geometry("net", ch, nodes), ex, nodes, {}, centres={"fore": {"lon": 0.005, "lat": 0.002}})
    assert g["pools"][0]["lon"] == 0.005 and g["pools"][0]["lat"] == 0.002
    assert "lon" not in grid.add_extras(grid.geometry("net", ch, nodes), ex, nodes, {})["pools"][0]
