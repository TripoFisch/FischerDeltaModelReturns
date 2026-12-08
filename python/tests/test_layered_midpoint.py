"""Explicit research bindings; default Layered.advance is a separate method."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pytest

fdmr_py = pytest.importorskip("fdmr_py")
if not hasattr(fdmr_py, "barotropic_midpoint_trial"):
    pytest.skip("fdmr_py built without the hydraulic-midpoint research feature", allow_module_level=True)


def block(widths=(2.0, 3.0), **settings):
    cells = [([-10.0, 2.0], [w, w], [w, w + 24.0], 2.0 + i) for i, w in enumerate(widths)]
    faces = [(-1, 0, 1.0, 0.0, -1, -1)]
    faces += [(i - 1, i, 2.5, 0.0, -1, -1) for i in range(1, len(cells))]
    faces += [(len(cells) - 1, -2, 1.5, 0.0, -1, -1)]
    b = fdmr_py.Layered(cells, faces, 2, layers=1, manning=0.0, interfacial=0.0, **settings)
    b.set_still(0.0, [], [7.0])
    return b


def boundaries(left=0.0, right=0.0):
    return [("level", x, [], [7.0]) for x in (left, right)]


def configure(b, a=None, **options):
    b.configure_midpoint(0.0, 10.0, a or boundaries(), norm_reference_level_m=0.01, **options)


def advance(b, dt, a=None, z=None):
    a = a or boundaries(0.002, -0.001)
    return b.advance_midpoint_transport(dt, a, z or a, (0.0, 0.0), (0.0, 0.0), [[0.2], [0.2]], [[0.2], [0.2]])


def snapshot(b):
    return json.dumps({name: getattr(b, name)() for name in (
        "areas", "levels", "salt_mass", "tracer_mass", "velocities", "flows", "totals",
        "transport_audit", "midpoint_config", "midpoint_audit")}, sort_keys=True, allow_nan=False)


def pure(**changes):
    args = dict(storage_m2=[1.0, 2.0], area_m2=[3.0], distance_m=[4.0], depth_m=[10.0, 10.0],
                edges=[[0, 1]], external_nodes=0, gravity=9.81, eta_m=[0.2, -0.1], velocity_ms=[0.05],
                step_s=0.3, boundary_head_m=[], source_m3s=[0.0, 0.0])
    args.update(changes)
    return fdmr_py.barotropic_midpoint_trial(**args)


def test_pure_binding_matches_independent_dense_two_owner_solution():
    got = pure()
    incidence = np.array([[-1.0, 1.0]])
    storage = np.diag([1.0, 2.0])
    old_eta, old_u, h, gravity = np.array([0.2, -0.1]), np.array([0.05]), 0.3, 9.81
    matrix = storage + h * h * gravity / 4 * (incidence.T @ (3.0 / 4 * incidence))
    middle = np.linalg.solve(matrix, storage @ old_eta + h / 2 * incidence.T @ (3.0 * old_u))
    new_u = old_u - h * gravity / 4 * incidence @ middle
    np.testing.assert_allclose(got["eta_m"], 2 * middle - old_eta, rtol=1e-13, atol=1e-14)
    np.testing.assert_allclose(got["velocity_ms"], new_u, rtol=1e-13, atol=1e-14)
    np.testing.assert_allclose(got["face_amount_m3"], h * 3 * (old_u + new_u) / 2, rtol=1e-13)
    assert abs(got["energy_after"] - got["energy_before"]) < 1e-13


def test_pure_external_owner_water_and_work_signs():
    got = pure(storage_m2=[2.0], depth_m=[10.0], edges=[[1, 0]], external_nodes=1,
               eta_m=[0.1], velocity_ms=[0.2], step_s=0.5, boundary_head_m=[0.3], source_m3s=[0.01])
    amount = got["face_amount_m3"][0]
    assert got["external_amount_m3"] == [-amount]
    np.testing.assert_allclose(2 * (got["eta_m"][0] - 0.1), amount + 0.005, atol=1e-14)
    work = 9.81 * amount * 0.3 + 9.81 * got["midpoint_eta_m"][0] * 0.005
    np.testing.assert_allclose(got["energy_after"] - got["energy_before"], work, atol=1e-13)


@pytest.mark.parametrize("changes", [dict(area_m2=[-1.0]), dict(eta_m=[float("nan"), 0.0]),
                                    dict(step_s=0.0), dict(edges=[[0, 0]]), dict(solver_iterations=0)])
def test_pure_invalid_inputs_refuse(changes):
    with pytest.raises(ValueError):
        pure(**changes)


def test_initializer_fixed_norm_and_configuration_readback():
    b = block()
    b.set_midpoint_cell(0, 20.0002, 7.0)
    b.set_midpoint_velocities([0.01, 0.02, 0.03])
    configure(b)
    c = b.midpoint_config()
    assert c["storage_m2"] == [4.0, 9.0]
    assert c["area_m2"] == [20.0, 25.0, 30.0]
    assert c["active_faces"] == [0, 1, 2] and c["external_ports"] == [0, 1]
    assert c["norm_reference_level_m"] == 0.01
    advance(b, 0.01)
    assert b.midpoint_config()["norm_scale"] == c["norm_scale"]
    b.set_midpoint_cell(0, 20.0, 7.0)
    assert b.midpoint_config() is None


def test_half_step_clock_and_four_part_return_contract():
    b = block((2.0,))
    a, z = boundaries(), boundaries(0.002, 0.0)
    configure(b, a, initial_step_s=0.02, relative_tolerance=100.0)
    report = advance(b, 0.02, a, z)
    assert len(report) == 4 and report[0] == 2 and report[1] == 0
    assert len(report[2]) == 2 and len(report[2][0]) == 6
    assert np.asarray(report[3]).shape == (2, 1, 6)
    audit = b.midpoint_audit()
    assert audit["last_midpoint_head_m"] == [0.0015, 0.0]
    assert audit["last_half_start_s"] == 0.01 and audit["last_half_duration_s"] == 0.01


def test_invalid_binding_arguments_and_cap_preserve_saved_state_and_audits():
    b = block()
    a = boundaries(0.002, -0.001)
    configure(b, a)
    advance(b, 0.01, a)
    b.save()
    before = snapshot(b)
    for wind, dye, end in [((1.0, 0.0), [[0.0], [0.0]], a),
                           ((0.0, 0.0), [[float("nan")], [0.0]], a),
                           ((0.0, 0.0), [[0.0]], a),
                           ((0.0, 0.0), [[0.0], [0.0]], [("closed", 0.0, [], [])] * 2)]:
        with pytest.raises(ValueError):
            b.advance_midpoint_transport(0.1, a, end, wind, (0.0, 0.0), dye, dye)
        assert snapshot(b) == before
    b.restore()
    assert snapshot(b) == before
    configure(b, a, max_trials=1, relative_tolerance=0.0, absolute_tolerance=1e-30, initial_step_s=0.2)
    before = snapshot(b)
    with pytest.raises(ValueError, match="trial budget"):
        advance(b, 0.2, a)
    assert snapshot(b) == before


def test_fork_and_outer_save_slot_survive_successful_private_trials():
    b = block()
    a = boundaries(0.002, -0.001)
    configure(b, a)
    advance(b, 0.07, a)
    b.save()
    saved = snapshot(b)
    fork = b.fork()
    with pytest.raises(ValueError, match="nothing saved"):
        fork.restore()
    report = advance(b, 0.13, a)
    assert report == advance(fork, 0.13, a)
    assert snapshot(b) == snapshot(fork)
    b.restore()
    assert snapshot(b) == saved
    assert advance(b, 0.13, a) == report
    assert snapshot(b) == snapshot(fork)


def test_passive_dye_changes_do_not_change_hydraulic_step_decisions():
    a = block()
    configure(a)
    b = a.fork()
    b.set_tracer([[0.1], [2.0]])
    for _ in range(3):
        advance(a, 0.1)
        advance(b, 0.1)
        for getter in ("areas", "velocities", "flows", "salt_mass", "midpoint_audit", "midpoint_config"):
            assert getattr(a, getter)() == getattr(b, getter)()


def test_finite_column_outer_retry_does_not_lose_rollback_slot():
    path = Path(__file__).resolve().parents[2] / "tools/validation/gate_coupling_prototype/coupling.py"
    spec = importlib.util.spec_from_file_location("midpoint_test_columns", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    class ResearchEntry:
        def __init__(self, native):
            self.native = native

        def __getattr__(self, name):
            return getattr(self.native, name)

        def advance_transport(self, *args):
            return self.native.advance_midpoint_transport(*args)

        def fork(self):
            return ResearchEntry(self.native.fork())

    native = block()
    configure(native)
    native.set_tracer([[0.2], [0.2]])
    columns = [module.Column(1000.0, -10.0, [[10000.0, 70000.0, 2000.0]]) for _ in range(2)]
    tol = {k: 1e-20 for k in ("level_m", "interface_m", "salinity_psu", "dye_kgm3")}
    coupled = module.CoupledColumns(ResearchEntry(native), columns, port_ids=[0, 1], tol=tol, max_iter=1)
    before, before_native = coupled.state_hash(), snapshot(native)
    external = np.zeros((2, 1, 3)); external[0, 0] = [1.0, 7.0, 0.2]
    with pytest.raises(module.CouplingFailure):
        coupled.step(0.1, external)
    assert coupled.state_hash() == before and snapshot(native) == before_native
    native.restore()
    assert snapshot(native) == before_native
    coupled.step(0.1, np.zeros((2, 1, 3)))
    native.restore()
    assert snapshot(native) == before_native
