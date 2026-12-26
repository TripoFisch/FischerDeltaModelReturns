"""Final seam validity and source-supported repair of the real Pacifica gap."""
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("scipy")

from fdmr_plugins import meshjoin  # noqa: E402
from fdmr_plugins.fvcom import mesh as bay_mesh  # noqa: E402
from fdmr_plugins.roms import grid, mesh as coast_mesh  # noqa: E402


def adjacent_meshes():
    x, y = np.array([0., 1., 1., 0.]), np.array([0., 0., 1., 1.])
    tri = np.array([[0, 1, 2], [0, 2, 3]])
    return x, y, tri, np.array([[0, 3]]), x-1., y.copy(), tri.copy()


def test_final_join_has_opposite_connected_receivers_without_snapping():
    args = adjacent_meshes()
    receipt = meshjoin.validate_join(*args)
    assert receipt["shared_edges"] == 1
    assert receipt["relocation_m"] == 0.
    assert 0 < receipt["maximum_probe_m"] <= .01
    moved = list(args)
    moved[4] = moved[4]-1000.
    with pytest.raises(meshjoin.JoinCoverageError, match="boundary of both"):
        meshjoin.validate_join(*moved)


def test_shared_coordinates_do_not_allow_overlapping_or_disconnected_water():
    args = list(adjacent_meshes())
    args[4] = args[0].copy()
    with pytest.raises(meshjoin.JoinCoverageError, match="donor side"):
        meshjoin.validate_join(*args)
    args = list(adjacent_meshes())
    args[4] = np.r_[args[4], -11., -10., -11.]
    args[5] = np.r_[args[5], 0., 0., 1.]
    args[6] = np.vstack([args[6], [4, 5, 6]])
    with pytest.raises(meshjoin.JoinCoverageError, match="disconnected"):
        meshjoin.validate_join(*args)


def test_ownership_growth_only_restores_adjacent_source_triangles_and_is_transactional():
    tri = np.array([[0, 1, 2], [0, 2, 3]])
    initial = np.array([True, False])

    def check(keep):
        if not keep[1]:
            raise meshjoin.JoinCoverageError([(0, 2)], "missing receiver")
        return {"checked": True}

    keep, receipt, history = meshjoin.grow_ownership(tri, initial, check)
    np.testing.assert_array_equal(initial, [True, False])
    np.testing.assert_array_equal(keep, [True, True])
    assert receipt == {"checked": True} and history[0]["restored_triangles"] == [1]

    def impossible(_):
        raise meshjoin.JoinCoverageError([(1, 99)], "outside source coverage")

    with pytest.raises(ValueError, match="no valid coastal seam"):
        meshjoin.grow_ownership(tri, initial, impossible)
    np.testing.assert_array_equal(initial, [True, False])


def frozen_geometry():
    with np.load(Path(__file__).parent/"fixtures/nearshore_join.npz") as saved:
        values = {k: saved[k] for k in saved.files}
    data = {k.removeprefix("bay_"): v for k, v in values.items() if k.startswith("bay_") and k != "bay_open"}
    data.update(el_owner=np.array([], int), node_owner=np.array([], int), el_area=np.array([]), node_area=np.array([]))
    c = bay_mesh.Coarse(**data)
    g = grid.Grid(**{k.removeprefix("coast_"): v for k, v in values.items() if k.startswith("coast_")})
    return c, g, {"open": values["bay_open"].tolist()}


def test_frozen_pacifica_old_cut_fails_instead_of_silently_losing_three_edges():
    c, g, edges = frozen_geometry()
    keep = meshjoin.cut_inside(c.x, c.y, c.tri, edges["open"], 7500.)
    cut, used = bay_mesh.subset(c, keep)
    remap = np.full(len(c.x), -1)
    remap[used] = np.arange(len(used))
    partner = bay_mesh.geometry(cut, "bay", {})
    partner["join"] = remap[meshjoin.join_edges(c.tri, keep)].tolist()
    assert keep.sum() == 12651 and len(partner["join"]) == 65
    with pytest.raises(meshjoin.JoinCoverageError) as failed:
        coast_mesh.build(g, partner)
    assert set(failed.value.edges) == {(3705, 7776), (7457, 7463), (7457, 7776)}


def test_frozen_nearshore_repair_preserves_source_fields_and_final_rounded_seam():
    pytest.importorskip("fdmr_py")
    from fdmr_runner import bay

    c, g, edges = frozen_geometry()
    n = len(c.x)
    velocity = np.arange(n, dtype=float)/n
    layers = np.vstack([velocity, 2*velocity])
    hours = {0: {"u": velocity, "v": -velocity, "level": velocity/10, "layers": layers, "scalar": 7.}}
    old_triangles = c.tri.copy()
    cut, edge_sets, data, receipt = bay.cut_for_coast(c, edges, hours,
        {"inside_m": 7500., "partner": "bay", "to": "coast"}, g)
    source_index = {int(v): i for i, v in enumerate(c.fine_node)}
    used = np.array([source_index[int(v)] for v in cut.fine_node])
    np.testing.assert_array_equal(data[0]["u"], velocity[used])
    np.testing.assert_array_equal(data[0]["v"], -velocity[used])
    np.testing.assert_array_equal(data[0]["layers"], layers[:, used])
    np.testing.assert_array_equal(c.tri, old_triangles)
    np.testing.assert_array_equal(hours[0]["u"], velocity)
    assert data[0]["scalar"] == 7.
    repair = receipt["ownership_repair"]
    assert repair["restored_triangles"] == [934, 1718, 1720, 2847, 2848]
    assert repair["additional_source_nodes"] == [3743, 3748, 7855, 7965]
    assert repair["restored_area_m2"] == pytest.approx(1568789.576171875)
    assert len(cut.tri) == 12656 and len(cut.x) == 8170
    assert receipt["seam_validation"]["shared_edges"] == 66
    published = bay_mesh.geometry(cut, "bay", edge_sets)
    published["join"] = edge_sets["coast"]
    outer = coast_mesh.build(g, published)
    coast = coast_mesh.geometry(outer, "coast", coast_mesh.edges(outer, "bay"))
    checked = meshjoin.validate_join(published["x"], published["y"], published["triangles"], published["join"],
                                    coast["x"], coast["y"], coast["triangles"])
    assert checked["shared_edges"] == 66 and checked["relocation_m"] == 0.


def test_joined_bay_refuses_missing_coastal_grid_before_any_fetch(monkeypatch, tmp_path):
    pytest.importorskip("fdmr_py")
    from fdmr_runner import bay

    monkeypatch.setattr(bay, "load", lambda _: {"ofs": "test"})
    monkeypatch.setattr(bay, "coast_join", lambda _: {"inside_m": 7500., "to": "coast"})
    monkeypatch.setattr(bay.noaa_ofs, "latest_cycle", lambda *a, **k: pytest.fail("must fail before any fetch"))
    with pytest.raises(ValueError, match="coastal grid preflight"):
        bay.main([str(tmp_path), str(tmp_path/"work")])


def test_joined_bay_rejects_stale_grid_settings_before_any_fetch(monkeypatch, tmp_path):
    pytest.importorskip("fdmr_py")
    from fdmr_runner import bay

    monkeypatch.setattr(bay, "load", lambda _: {"ofs": "test"})
    monkeypatch.setattr(bay, "coast_join", lambda _: {"inside_m": 7500., "to": "coast"})
    monkeypatch.setattr(bay.noaa_ofs, "latest_cycle", lambda *a, **k: pytest.fail("must fail before any fetch"))
    (tmp_path / "grid.npz").write_bytes(b"stale cache must not even be loaded")
    (tmp_path / "grid.settings.json").write_text('{"ofs":"old","box":[1,2,3,4]}', encoding="utf-8")
    with pytest.raises(ValueError, match="coast.toml"):
        bay.main([str(tmp_path), str(tmp_path/"work"), "--coast-grid", str(tmp_path/"grid.npz")])
    (tmp_path / "coast.toml").write_text('ofs = "wcofs"\nbox = [1, 2, 3, 4]\n', encoding="utf-8")
    with pytest.raises(ValueError, match="settings do not match"):
        bay.main([str(tmp_path), str(tmp_path/"work"), "--coast-grid", str(tmp_path/"grid.npz")])
