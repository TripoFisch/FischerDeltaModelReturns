"""The selectable solver reach, read as the viewer reads its geometry and fields."""

import json
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins import flooded
from fdmr_plugins.transport import Basin, Network, state
from fdmr_runner import backtrace, writer

DAY = 86400


def example(tmp):
    # Original channel, a river starting partway down its mapped line, and a
    # bank into two connected cells. Grid cell 0 is land and has no field.
    b = flooded.Block(3, 1, 50, [np.nan, 0, 2], [0.04] * 3,
                      [(42, [(1, flooded.WEST)], [1])], 0, 1, [])
    basin = Basin(2, [0], [1], [0], [1])
    net = Network(3, [1, 2], [0, 1], [100, 1111.95], [3, 6], 1,
                  [(0, 0)], [0], basins=[basin])
    g = SimpleNamespace(net=net, node_ids=[43, 42, ("river", "brook")],
                        channel_ids=[20, ("river", "brook", 42)], pool_names=["lake"],
                        qext_names=["pumps", "brook"], qext_pool=np.array([True, False]),
                        qext_at=np.array([0, 2]))
    river = {"reach": "brook", "node": 42, "manning": .04, "length_m": 1111.95,
             "reaches": [{"length_m": 1111.95, "to": None,
                          "points": [{"at_m": 0}, {"at_m": 1111.95}]}]}
    (tmp / "brook.json").write_text(json.dumps({"coords": [[0, 0], [.01, 0], [.015, 0], [.02, 0]]}))
    base = {"reach": "delta", "network": True, "dims": 1,
            "elements": [{"id": 20, "up": 42, "down": 43, "end_m": 100, "bank": "mud"}],
            "nodes": [{"id": 42, "lon": .02, "lat": 0, "kind": "flow_boundary"},
                      {"id": 43, "lon": .021, "lat": 0, "kind": "stage_boundary"}],
            "lines": [[[.02, 0], [.021, 0]]],
            "pools": [{"id": "LAKE", "nodes": [43], "area_m2": 500, "points": [[.022, 0]]}],
            "gates": [], "exports": [{"name": "pumps", "label": "Pumps", "pool": "LAKE"}]}
    folder = tmp / "reference"
    (folder / "geometry").mkdir(parents=True)
    (folder / "geometry/delta.json").write_text(json.dumps(base))
    (folder / "reach.json").write_text(json.dumps({
        "id": "delta", "time": {"start": writer.utc(DAY - 1800), "step_s": 900,
                                "days": ["1970-01-01", "1970-01-02"]},
        "now": writer.utc(DAY), "certainty": [.9, .8, .7, .6], "sediment_checks": [{"old": 1}],
        "quality_fields": ["temperature", "ri_e"], "timescales": "timescales.json"}))
    # The solver starts between quarters. Its initial EC sample precedes the
    # first aligned sample. The final sample lies past the reference end.
    times = np.array([DAY - 1200, DAY - 900, DAY, DAY + 900, DAY + 1800])
    rec = np.arange(11)
    water = state.State(DAY - 1200, 300, np.broadcast_to(rec[:, None, None], (11, 2, 2)),
                        np.tile(net.length, (11, 1)), np.ones((11, 1)), np.ones((11, 1)),
                        np.tile([-2, 5], (11, 1)), [np.tile([0, 10], (11, 1))],
                        [np.tile([3, 4], (11, 1))])
    ec = np.arange(10).reshape(5, 2) * 100.
    result = SimpleNamespace(water=water, times=times, channel_ec=ec, channel_level=ec / 100 - 6, pool_ec=ec[:, :1] + 1000,
                             basin_ec=[ec + 2000], grid=g, checks={"unaccounted": 0})
    solver = SimpleNamespace(flooded_names=["bank"])
    return base, folder, g, solver, result, [river], [("bank", b)]


def test_solver_geometry_preserves_tracer_column_order_and_map_positions(tmp_path):
    from fdmr_runner import solver_publish

    base, _, g, solver, _, rivers, ground = example(tmp_path)
    geo = solver_publish.geometry(base, tmp_path, g, solver, rivers, ground)
    path = tmp_path / "geometry.json"
    path.write_text(json.dumps(geo))
    tracer = backtrace.load_reach(path, tmp_path)
    assert tracer.up == [1, 2] and tracer.down == [0, 1]
    assert tracer.sea == [0] and tracer.link_pool == [0, 1, 2, 1]
    assert tracer.link_node == [0, 3, 3, 1]
    assert [n["id"] for n in geo["nodes"][:2]] == [43, 42]
    assert geo["elements"][0]["id"] == 20 and geo["elements"][0]["bank"] == "mud"
    assert geo["elements"][1]["river"] == "brook"
    assert np.asarray(geo["lines"][1]) == pytest.approx(np.array([[.01, 0], [.015, 0], [.02, 0]]))
    assert geo["nodes"][2]["kind"] == "flow_boundary"
    assert geo["nodes"][1].get("kind") != "flow_boundary"
    assert geo["pools"][0]["points"] == [[.022, 0]]
    block = ground[0][1]
    assert "floodplain_cell" not in geo["pools"][0]
    for cell in (1, 2):
        assert geo["pools"][cell]["floodplain_cell"] is True
        assert geo["pools"][cell]["points"][0] == pytest.approx(block.where(cell))
    face = geo["nodes"][3]
    assert [face["lon"], face["lat"]] == pytest.approx(np.mean([block.where(1), block.where(2)], axis=0))
    assert geo["exports"] == base["exports"]


def test_publish_uses_the_solver_and_reference_overlap_on_utc_quarters(tmp_path):
    from fdmr_runner import solver_publish

    _, folder, _, _, result, _, _ = example(tmp_path)
    base = json.loads((folder / "reach.json").read_text())
    times, water_rows, quality_rows, certainty = solver_publish.window(base, result)
    assert list(times) == [DAY - 900, DAY, DAY + 900]
    assert list(water_rows) == [1, 4, 7]
    assert list(quality_rows) == [1, 2, 3]
    assert list(certainty) == [.8, .7, .6]
    result.times[2] += 300
    with pytest.raises(ValueError, match="sample"):
        solver_publish.window(base, result)


@pytest.mark.parametrize("wanted", [("temperature",), ("ssc",), ("temperature", "ssc")])
def test_operated_layers(tmp_path, wanted):
    native = pytest.importorskip("fdmr_py")
    from fdmr_plugins.dsm2.operated_quality import Layer, LAYERS
    from fdmr_runner import solver_publish

    _, folder, _, solver, result, rivers, ground = example(tmp_path)
    args = {"reach": "delta"}, tmp_path, tmp_path / "run", folder, result, solver, rivers, ground, tmp_path / "ours"
    control = solver_publish.publish(*args)
    result.quality = {
        name: Layer(np.arange(10).reshape(5, 2) + j * 10., np.arange(15).reshape(5, 3) + j * 20., LAYERS[name][1])
        for j, name in enumerate(wanted)
    }
    pub = solver_publish.publish(*args)
    entry = json.loads((pub / "reach.json").read_text())
    assert entry["quality_fields"] == ["ec", "salinity", *wanted]
    assert ("sediment" in entry["maths_chosen"]) == ("ssc" in wanted)
    assert ("temperature" in entry["maths_chosen"]) == ("temperature" in wanted)
    assert "sediment" not in entry

    def read(root, day, kind):
        *_, m, _, count, _, _, fields = native.read_field_file(str(root / "delta" / f"{day}.{kind}.fdf"))
        return {k: (unit, np.reshape(v, (count, m))) for k, unit, v in fields}

    for day, rows in [("1970-01-01", [1]), ("1970-01-02", [2, 3])]:
        for kind in ("quality", "nodes"):
            fields = read(pub, day, kind)
            for name, (_, values) in read(control, day, kind).items():
                np.testing.assert_array_equal(fields[name][1], values)
            for name, layer in result.quality.items():
                unit, got = fields[name]
                assert unit == layer.unit
                if kind == "nodes":
                    assert np.isnan(got[:, :4]).all()
                    np.testing.assert_allclose(got[:, 4:], layer.pools[rows], atol=.002)
                else:
                    np.testing.assert_allclose(got, layer.channels[rows], atol=.002)
    result.quality[wanted[0]].channels[0, 0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        solver_publish.publish(*args)
    assert (tmp_path / "ours/latest").resolve() == pub


def test_sediment_pairs_keep_reference_clock_and_channel_mean(tmp_path):
    pytest.importorskip("fdmr_py")
    from fdmr_plugins.dsm2.operated_quality import Layer, Sensor
    from fdmr_runner import solver_publish

    _, folder, _, solver, result, rivers, ground = example(tmp_path)
    point = Sensor("test", "source", "turbidity_fnu", 20, 0, 50., 0, 1, .5, np.arange(5) + 12.)
    result.quality = {"ssc": Layer(np.arange(10).reshape(5, 2), np.zeros((5, 3)), "mg/L", [point])}
    pub = solver_publish.publish({"reach": "delta"}, tmp_path, tmp_path / "run", folder, result,
                                 solver, rivers, ground, tmp_path / "ours")
    entry = json.loads((pub / "reach.json").read_text())
    assert entry["sediment_diagnostic"] == "delta/sediment-pairs.json"
    data = json.loads((pub / entry["sediment_diagnostic"]).read_text())
    assert data["issue"] == writer.utc(DAY)
    assert data["start"] == writer.utc(DAY - 900)
    assert data["step_s"] == 900 and data["unit"] == "mg/L"
    site, = data["stations"]
    assert site["point"] == [13, 14, 15]
    assert site["mean"] == [2, 4, 6]
    assert site["observed_parameter"] == "turbidity_fnu"


def test_published_day_files_and_failed_replacement(tmp_path, monkeypatch):
    native = pytest.importorskip("fdmr_py")
    from fdmr_runner import solver_publish

    _, folder, _, solver, result, rivers, ground = example(tmp_path)
    out = tmp_path / "ours"
    cfg = {"reach": "delta", "exports": {"pumps": "Pumps"}}
    result.checks["salt_start"] = {"gauges": [{"site": "input-1", "difference": 20.},
                                               {"site": "input-2", "skipped": "stale"}]}
    args = cfg, tmp_path, tmp_path / "run", folder, result, solver, rivers, ground, out
    pub = solver_publish.publish(*args)
    reach = json.loads((pub / "reach.json").read_text())
    assert (out / "latest").resolve() == pub
    assert reach["time"] == {"start": writer.utc(DAY - 900), "step_s": 900, "days": ["1970-01-01", "1970-01-02"]}
    assert reach["certainty"] == [.8, .7, .6]
    assert reach["maths_chosen"]["salinity"] == "network-advection-dispersion"
    note = next(a["how"] for a in reach["assumptions"] if a["input"] == "starting conductivity")
    assert "input-1" in note and "input-2" not in note
    assert reach["transport_checks"]["salt_start"] == result.checks["salt_start"]
    assert reach["quality_fields"] == ["ec", "salinity"]
    assert reach["fields"] == ["flow_up", "flow_down", "area", "level"]
    assert "sediment_checks" not in reach and "timescales" not in reach
    for day, n, t in [("1970-01-01", 1, DAY - 900), ("1970-01-02", 2, DAY)]:
        for kind, width in [("", 2), (".quality", 2), (".nodes", 7), (".links", 4)]:
            _, _, m, _, count, start, step, fields = native.read_field_file(str(pub / "delta" / f"{day}{kind}.fdf"))
            assert (m, count, start, step) == (width, n, t, 900)
            data = {k: np.reshape(v, (n, m)) for k, _, v in fields}
            if t != DAY:
                continue
            if not kind:
                np.testing.assert_allclose(data["level"], [[-2., -1.], [0., 1.]], atol=.001)
                assert data["flow_up"][:, 1] == pytest.approx([4, 7])
            if kind == ".quality":
                assert data["ec"][:, 1] == pytest.approx([500, 700], abs=.005)
            if kind == ".nodes":
                assert data["export"][:, 4] == pytest.approx([2, 2])
                assert data["volume"][0, 4:] == pytest.approx([1, 0, 10])
                assert data["ec"][0, 4:] == pytest.approx([1400, 2400, 2500], abs=.03)
                assert np.isnan(data["ec"][:, :4]).all() and np.isnan(data["salinity"][:, :4]).all()
                assert data["salinity"][0, 4:] == pytest.approx(native.practical_salinity([1400, 2400, 2500]), abs=.0001)
            if kind == ".links":
                assert data["flow"][0] == pytest.approx([-1, 3, -3, -4])

    replacement = solver_publish.publish(*args)
    assert replacement != pub and (out / "latest").resolve() == replacement

    def fail(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(native, "write_field_file", fail)
    with pytest.raises(OSError, match="disk full"):
        solver_publish.publish(*args)
    assert (out / "latest").resolve() == replacement
    assert sorted(p for p in out.iterdir() if p.is_dir() and not p.is_symlink()) == sorted([pub, replacement])


def test_network_without_pool_openings_has_no_zero_width_link_file(tmp_path):
    native = pytest.importorskip("fdmr_py")
    from fdmr_plugins.transport import reach

    n = 3
    net = Network(2, [0], [1], [100], [1])
    water = state.State(DAY, 900, np.ones((n, 1, 2)), np.full((n, 1), 100),
                        np.empty((n, 0)), np.empty((n, 0)), np.empty((n, 0)))
    layout = reach.write(net, water, tmp_path, [], [])
    assert not list(tmp_path.glob("*.links.fdf"))
    assert native.read_field_file(str(tmp_path / "1970-01-02.nodes.fdf"))[2] == 2
    engine = reach.tracer(layout, tmp_path, DAY, seed=7, dispersion=0)
    engine.add_release(0, .5, DAY, 1., 1)
    engine.step_to(DAY + 10)
    assert engine.parcels()[1] == pytest.approx([.6])
