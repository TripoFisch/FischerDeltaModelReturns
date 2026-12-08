"""Analytic fixtures and deliberately corrupted evidence; no native solver."""
import copy
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

_spec = importlib.util.spec_from_file_location("independent_block_auditor", Path(__file__).with_name("audit_block.py"))
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)


def mode_fixture():
    dx, dt, n = 500, 30, 8
    graph = {"storage_m2": [500 * dx] * n, "area_m2": [20000] * (n - 1), "distance_m": [dx] * (n - 1),
             "depth_m": [40] * n, "edges": [[i, i + 1] for i in range(n - 1)], "external_nodes": 0, "gravity": 9.81, "forcing": "zero"}
    t = np.arange(0., 601., dt)
    # Single-mode closed form, without using the auditor's cosine transform.
    shape = np.cos(np.pi * (n - 1) * (np.arange(n) + .5) / n)
    omega = 2 * np.sqrt(9.81 * 40) / dx * np.sin(np.pi * (n - 1) / (2 * n))
    eta = 1e-4 * np.cos(omega * t[:, None]) * shape
    u = -9.81 / dx * 1e-4 * np.sin(omega * t[:, None]) / omega * np.diff(shape)
    velocities = np.pad(u, ((0, 0), (1, 1)))
    energy = .5 * (9.81 * 500 * dx * np.sum(eta**2, axis=1) + 20000 * dx * np.sum(u**2, axis=1))
    arrays = {"time_s": t, "eta_m": eta, "velocity_ms": velocities, "reference_eta_m": eta.copy(),
              "reference_velocity_ms": u.copy(), "relative_error": np.zeros(len(t)), "energy": energy}
    result = {"dx_m": dx, "exchange_s": dt, "method": "default", "status": "complete", "accepted_until_s": 600,
              "failures": [], "maximum_relative_error": 0., "maximum_relative_energy_drift": float(np.max(np.abs(energy / energy[0] - 1)))}
    declaration = {"method": "default", "duration_s": 600, "exchange_s": dt, "graph": graph, "configuration": None}
    return declaration, arrays, result


def dye_fixture(identity="still", refused=False):
    e = audit.expected_dye(identity)
    n = 4000 // e["dx"]
    t = np.array([0., 60.]) if refused else np.arange(0., e["duration"] + 1, 60.)
    case = {"id": identity, "layers": 1, "dt_s": e["interval"], "duration_s": e["duration"],
            "laws": audit.LAWS.copy(), "tol": audit.LIMITS.copy(),
            "iteration": {"max_iter": 40, "relax": .7, "carry": 0, "failure": "restore all owners; retain failed case; no hidden retry"},
            "cell_lengths_m": [e["dx"]] * n, "basin_area_m2": [20000000, 80000000], "basin_bed_m": [-40, -40],
            "geometry": {"length_m": 4000, "width_m": 500, "depth_m": 40},
            "family": "still_homogeneous" if identity == "still" else "tide_top", "release_kg": e["release"],
            "constant_tracer_kgm3": e["constant"], "forcing": {"period_s": 44712, "tidal_amplitude_m": .5, "cycles": 2, "temperature_c": 10}}
    gv = np.full((len(t), n, 1), 500 * e["dx"] * 40.)
    bv = np.broadcast_to(np.array([20e6 * 40, 80e6 * 40])[None, :, None], (len(t), 2, 1)).copy()
    ports = np.zeros((len(t) - 1, 2, 1, 6))
    ext = np.zeros((len(t) - 1, 2, 1, 3))
    if identity != "still":
        # No channel motion: external forcing changes the coastal owner only.
        for i in range(len(t) - 1):
            dv = 80e6 * .5 * (np.sin(2 * np.pi * t[i + 1] / 44712) - np.sin(2 * np.pi * t[i] / 44712))
            ext[i, 1, 0] = (dv, 30 * dv, e["constant"] * dv)
            bv[i + 1, 1] = bv[i, 1] + dv
    a = {"time_s": t, "gate_volume_m3": gv, "gate_salt_psum3": gv * 30, "gate_dye_kg": gv * e["constant"],
         "basin_volume_m3": bv, "basin_salt_psum3": bv * 30, "basin_dye_kg": bv * e["constant"],
         "gate_face_velocity_ms": np.zeros((len(t), n + 1, 1)), "gate_face_flow_m3s": np.zeros((len(t), n + 1, 1)),
         "port_amounts": ports, "external_amounts": ext, "coupling_residual": np.zeros((len(t) - 1, 4)),
         "iterations": np.ones(len(t) - 1), "substeps": np.ones(len(t) - 1), "guess_retractions": np.zeros(len(t) - 1)}
    a["native_totals"] = np.stack([a["gate_" + k].sum(axis=(1, 2)) for k in audit.STATE_KEYS], axis=-1)
    result = {"id": identity, "method": "default", "status": "refused" if refused else "complete", "accepted_until_s": t[-1],
              "accepted_exchanges": len(t) - 1, "failures": []}
    if refused:
        result["failures"] = [{"time_s": t[-1], "state_unchanged": True, "config_unchanged": True, "audit_unchanged": True}]
    return {"case": case, "method": "default", "configuration": None}, a, result, [], [[] for _ in range(len(t) - 1)]


def check_dye(fixture, identity="still"):
    return audit.audit_dye(*fixture, identity, "default")


def test_closed_mode_reference_and_velocity_sign():
    d, a, r = mode_fixture()
    report = audit.audit_mode(d, a, r, "mode-dx500-dt30", "default")
    assert report["maximum_relative_error"] < 1e-13
    a["reference_velocity_ms"] *= -1
    with pytest.raises(ValueError, match="reference velocity"):
        audit.audit_mode(d, a, r, "mode-dx500-dt30", "default")


def test_null_mode_and_two_cell_quarter_period():
    omega = np.sqrt(2 * 9.81 * 40) / 500
    t = np.array([0., np.pi / (2 * omega), 2 * np.pi / omega])
    eta, u = audit.chain_reference(np.array([.01, -.01]), t, 500)
    np.testing.assert_allclose(eta[1], 0, atol=1e-17)
    np.testing.assert_allclose(eta[-1], [.01, -.01], atol=1e-16)
    assert u[1, 0] > 0
    eta, u = audit.chain_reference(np.ones(5), np.array([0., 10., 1000.]), 500)
    np.testing.assert_allclose(eta, 1, atol=1e-15)
    np.testing.assert_allclose(u, 0, atol=1e-15)


@pytest.mark.parametrize("tamper", ("nan", "clock", "energy", "complete", "graph"))
def test_mode_adversarial(tamper):
    d, a, r = mode_fixture()
    if tamper == "nan":
        a["velocity_ms"][1, 1] = np.nan
    elif tamper == "clock":
        a["time_s"][1] = 0
    elif tamper == "energy":
        a["energy"][1] += 1
    elif tamper == "complete":
        r["accepted_until_s"] = 599
    else:
        d["graph"]["edges"][0] = [1, 0]
    with pytest.raises(ValueError):
        audit.audit_mode(d, a, r, "mode-dx500-dt30", "default")


def test_still_and_changing_volume_constant_control():
    assert check_dye(dye_fixture())["maximum_closure_residuals"]["dye_kg"]["whole"] == 0
    out = check_dye(dye_fixture("constant", refused=True), "constant")
    assert out["concentration_checks"]["owners_constant_dye_mass_residual_kg"] == 0


@pytest.mark.parametrize("tamper", ("port", "owner", "negative", "nan", "constant", "forcing", "iteration", "rollback", "completion", "shape"))
def test_dye_adversarial(tamper):
    f = dye_fixture("constant", refused=True)
    d, a, r, audits, safeguards = f
    if tamper == "port":
        a["port_amounts"][0, 0, 0, 5] = 1
    elif tamper == "owner":
        a["basin_dye_kg"][1, 0, 0] += 1
    elif tamper == "negative":
        a["gate_dye_kg"][1, 0, 0] = -1
    elif tamper == "nan":
        a["gate_face_flow_m3s"][1, 0, 0] = np.nan
    elif tamper == "constant":
        a["gate_dye_kg"][1, 0, 0] *= .99
    elif tamper == "forcing":
        a["external_amounts"][0, 1, 0, 0] += 10
    elif tamper == "iteration":
        a["coupling_residual"][0, 3] = 2e-13
    elif tamper == "rollback":
        r["failures"][0]["config_unchanged"] = False
    elif tamper == "completion":
        r["status"] = "complete"
    else:
        a["port_amounts"] = np.array([])
    with pytest.raises(ValueError):
        check_dye(f, "constant")


def test_zero_dye_exact_not_tolerance():
    f = dye_fixture("zero", refused=True)
    check_dye(f, "zero")
    f[1]["gate_dye_kg"][1, 1, 0] = 1e-30
    with pytest.raises(ValueError, match="exactly zero"):
        check_dye(f, "zero")


def test_owner_reciprocity_not_only_global_budget():
    f = dye_fixture("zero", refused=True)
    a = f[1]
    # Global sum unchanged; separate finite-owner water/salt budgets must fail.
    a["basin_volume_m3"][1, 0, 0] += 100
    a["basin_volume_m3"][1, 1, 0] -= 100
    a["basin_salt_psum3"] = 30 * a["basin_volume_m3"]
    with pytest.raises(ValueError, match="bay water_m3"):
        check_dye(f, "zero")


def test_pairing_exact_clocks_and_unit_separation():
    a = dye_fixture()[1]
    b = copy.deepcopy(a)
    b["basin_dye_kg"][:, 0] += np.arange(len(b["time_s"]))[:, None]
    out = audit.compare_dye(a, b)
    assert out["owners"]["dye_kg"]["bay"]["final_signed"] == 60
    assert out["owners"]["water_m3"]["bay"]["maximum_absolute"] == 0
    assert set(out["cumulative_ports"]) == set(audit.QUANTITIES)
    b["time_s"][1] = 0
    with pytest.raises(ValueError, match="unique"):
        audit.compare_dye(a, b)


def test_cohort_missing_duplicate_and_failure_coverage(tmp_path):
    for name in audit.MODE_IDS:
        (tmp_path / name).mkdir()
    rows = [{"id": name} for name in audit.MODE_IDS]
    (tmp_path / "results.json").write_text(json.dumps(rows))
    assert len(audit.cohort(tmp_path, audit.MODE_IDS)) == 6
    rows[1] = rows[0]
    (tmp_path / "results.json").write_text(json.dumps(rows))
    with pytest.raises(ValueError, match="duplicate"):
        audit.cohort(tmp_path, audit.MODE_IDS)
    roots = {(f, m): tmp_path / f / m for f in ("mode", "dye") for m in ("default", "midpoint")}
    result = audit.audit_all(roots)
    assert not result["passed"] and len(result["cases"]) == 28
    assert len(result["method_pairs"]) == 8 and len(result["all_primary_sensitivity_pairs"]) == 20
    assert all("unavailable" in p for p in result["method_pairs"])


def test_finite_close_cannot_pass_nan_or_shape_broadcast():
    with pytest.raises(ValueError):
        audit.close([np.nan], [0], "nan")
    with pytest.raises(ValueError):
        audit.close([[0]], [0], "shape")


def native_fixture():
    d, a, r, _, safeguards = dye_fixture("still", refused=True)
    n, dx = 8, 500
    norm = np.sqrt(9.81 * 500 * 4000) * .5
    config = {"reference_level_m": 0., "horizon_s": 3600., "relative_tolerance": .02, "absolute_tolerance": 1e-12,
              "norm_reference_level_m": .5, "initial_step_s": .5, "minimum_step_s": 1e-10, "max_trials": 100000,
              "solver_tolerance": 1e-13, "solver_iterations": 512, "elapsed_s": 0., "estimated_error_used": 0., "trials_used": 0,
              "active_faces": list(range(n + 1)), "external_ports": [0, 1], "storage_m2": [500 * dx] * n,
              "area_m2": [20000] * (n + 1), "distance_m": [dx / 2] + [dx] * (n - 1) + [dx / 2], "depth_m": [40] * n,
              "gravity": 9.81, "external_nodes": 2, "edges": [[n, 0]] + [[i, i + 1] for i in range(n - 1)] + [[n - 1, n + 1]],
              "norm_scale": norm, "total_error_budget": .02 * norm + 1e-12}
    row = {"start_s": 0., "end_s": 60., "trials": 1, "accepted_half_steps": 2,
           "rejected_error": 0, "rejected_depth": 0, "rejected_donor": 0, "linear_solves": 3,
           "successful_linear_iterations": 0, "estimated_error": 0., "total_estimated_error": 0., "backward_error_max": 0.,
           "water_residual_max_m3": 0., "momentum_residual_max_ms": 0., "energy_work_residual_max": 0.,
           "face_amount_m3": [0.] * (n + 1), "face_positive_m3": [0.] * (n + 1), "face_negative_m3": [0.] * (n + 1),
           "last_half_start_s": 30., "last_half_duration_s": 30., "last_midpoint_head_m": [0., 0.],
           "energy_before": 0., "energy_after": 0., "work": 0.}
    a["substeps"][:] = 2
    return a, config, row


@pytest.mark.parametrize("tamper", (None, "count", "amount", "budget", "head", "energy", "clock", "geometry"))
def test_native_audit_booking_and_frozen_controller(tamper):
    a, config, row = native_fixture()
    if tamper == "count":
        row["trials"] += 1
    elif tamper == "amount":
        row["face_positive_m3"][0] = 1
    elif tamper == "budget":
        row["estimated_error"] = row["total_estimated_error"] = config["total_error_budget"] * 2
    elif tamper == "head":
        row["last_midpoint_head_m"][0] = 1e-7
    elif tamper == "energy":
        row["energy_after"] = 1
    elif tamper == "clock":
        row["end_s"] = 59
    elif tamper == "geometry":
        config["area_m2"][0] *= 2
    if tamper is None:
        assert audit.audit_native([row], config, a, a["time_s"], 8)["maximum_cell_water_residual_m3"] == 0
    else:
        with pytest.raises(ValueError):
            audit.audit_native([row], config, a, a["time_s"], 8)
