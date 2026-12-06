"""Adversarial fixtures for the independent witness auditor (no native solver)."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest


SPEC = importlib.util.spec_from_file_location("gate_inventory_audit", Path(__file__).with_name("audit.py"))
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


def write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def fixture_case(path, zero_steps=False):
    path.mkdir()
    declaration = {
        "classification": "synthetic", "layers": 2, "cell_lengths_m": [10.0],
        "duration_s": 120.0, "dt_s": 60.0,
        "basin_area_m2": [100.0, 100.0], "basin_bed_m": [-2.0, -2.0],
        "tol": {"level_m": 1e-7, "interface_m": 1e-7,
                "salinity_psu": 1e-7, "dye_kgm3": 1e-9},
        "constant_tracer_kgm3": 0.25,
    }
    # Step 1 exchanges two opposing layer amounts at zero net water. An internal
    # two-m3 entrainment moves water/salt/dye between Gate layers; an audit may
    # not incorrectly require the Gate's separate layer inventories to close.
    volume = np.array([[[20., 30.]], [[24., 26.]], [[23., 27.]]])
    salt = np.array([[[20., 90.]], [[28., 78.]], [[28. - 7 / 6, 81.]]])
    basin_volume = np.array([[[100., 100.], [100., 100.]],
                             [[98., 102.], [101., 100.]],
                             [[99., 101.], [100., 100.]]])
    basin_salt = np.array([[[100., 300.], [100., 300.]],
                           [[98., 306.], [101., 300.]],
                           [[98. + 7 / 6, 303.], [100., 300.]]])
    ports = np.zeros((2, 2, 2, 6))
    ports[0, 0, 0] = [2., 0., 2., 0., .5, 0.]
    ports[0, 0, 1] = [0., 2., 0., 6., 0., .5]
    ports[1, 0, 0] = [0., 1., 0., 7 / 6, 0., .25]
    ports[1, 0, 1] = [1., 0., 3., 0., .25, 0.]
    external = np.zeros((2, 2, 2, 3))
    external[0, 1, 0] = [1., 1., .25]
    external[1, 1, 0] = [-1., -1., -.25]
    data = {
        "time_s": np.array([0., 60., 120.]), "gate_volume_m3": volume,
        "gate_salt_psum3": salt, "gate_dye_kg": .25 * volume,
        "basin_volume_m3": basin_volume, "basin_salt_psum3": basin_salt,
        "basin_dye_kg": .25 * basin_volume,
        "native_totals": np.column_stack((volume.sum(axis=(1, 2)),
                                           salt.sum(axis=(1, 2)), .25 * volume.sum(axis=(1, 2)))),
        "gate_face_flow_m3s": np.zeros((3, 2, 2)),
        "gate_face_velocity_ms": np.zeros((3, 2, 2)),
        "port_amounts": ports, "external_amounts": external,
        "coupling_residual": np.zeros((2, 4)),
        "iterations": np.array([2, 3]), "substeps": np.array([7, 9]),
    }
    result = {"status": "completed", "accepted": [
        {"start_s": 0., "end_s": 60., "iterations": 2, "substeps": 7},
        {"start_s": 60., "end_s": 120., "iterations": 3, "substeps": 9}], "rejected": []}
    if zero_steps:
        for name in data:
            data[name] = data[name][:0 if name in (
                "port_amounts", "external_amounts", "coupling_residual", "iterations", "substeps") else 1]
        result = {"status": "truncated", "accepted": [], "failure_status": "nonconverged",
                  "rejected": [{"state_before_sha256": "a" * 64, "state_after_sha256": "a" * 64}]}
    write_json(path / "declaration.json", declaration)
    write_json(path / "results.json", result)
    np.savez_compressed(path / "witness.npz", **data)
    return data, declaration, result


def save_data(path, data):
    np.savez_compressed(path / "witness.npz", **data)


def test_reconstructs_counterflow_external_and_internal_vertical_transfers(tmp_path):
    case = tmp_path / "case"
    fixture_case(case)
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in case.iterdir()}
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "pass"
    assert receipt["accepted_steps"] == 2 and receipt["scalar_checks"] >= 90
    assert receipt["metrics"]["gate_salt_psum3"]["max_abs_residual"] < 1e-12
    assert before == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in case.iterdir()}


def test_layer_error_cannot_hide_in_closed_global_total(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["basin_salt_psum3"][1, 0] += [1., -1.]
    save_data(case, data)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["global_salt_psum3"]["max_excess"] == 0
    assert receipt["metrics"]["basin_layer_salt_psum3"]["max_abs_residual"] == pytest.approx(1.)


def test_scalar_counterflow_cannot_be_replaced_with_net_water_load(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["port_amounts"][0, ..., 2:4] = 0.
    save_data(case, data)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["gate_volume_m3"]["max_excess"] == 0
    assert receipt["metrics"]["gate_salt_psum3"]["max_abs_residual"] == pytest.approx(4.)


def test_raw_native_totals_expose_mass_missing_from_cell_arrays(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["native_totals"][1, 2] += .01
    save_data(case, data)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["native_total_dye_kg"]["max_abs_residual"] == pytest.approx(.01)


@pytest.mark.parametrize("key,bad", [("gate_salt_psum3", -1e-15),
                                    ("basin_dye_kg", np.nan), ("port_amounts", -1e-15)])
def test_negative_or_nonfinite_raw_values_refused(tmp_path, key, bad):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data[key].flat[0] = bad
    save_data(case, data)
    with pytest.raises(AUDIT.AuditError, match="negative|nonfinite"):
        AUDIT.audit_case(case)


def test_shape_and_clock_failures_are_refused(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    original = data["port_amounts"]
    data["port_amounts"] = original[:, :1]
    save_data(case, data)
    with pytest.raises(AUDIT.AuditError, match="shape"):
        AUDIT.audit_case(case)
    data["port_amounts"] = original
    data["time_s"][1] = 0.
    save_data(case, data)
    with pytest.raises(AUDIT.AuditError, match="increase"):
        AUDIT.audit_case(case)


def test_nonconverged_accepted_step_fails_even_when_budgets_close(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["coupling_residual"][1, 3] = 1e-6
    save_data(case, data)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["coupling_dye_kgm3"]["max_excess"] > 0


def test_constant_dye_declaration_is_checked_separately_from_closure(tmp_path):
    case = tmp_path / "case"
    _, declaration, _ = fixture_case(case)
    declaration["constant_tracer_kgm3"] = .5
    write_json(case / "declaration.json", declaration)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["global_dye_kg"]["max_excess"] == 0
    assert receipt["metrics"]["constant_dye_gate"]["max_excess"] > 0


def test_zero_step_failure_is_retained_and_rollback_receipt_must_match(tmp_path):
    case = tmp_path / "case"
    _, _, result = fixture_case(case, zero_steps=True)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "pass" and receipt["case_status"] == "truncated"
    assert receipt["accepted_steps"] == 0 and receipt["rejected_attempts"] == 1
    result["rejected"][0]["state_after_sha256"] = "b" * 64
    write_json(case / "results.json", result)
    with pytest.raises(AUDIT.AuditError, match="rollback"):
        AUDIT.audit_case(case)


def test_checkpoint_replay_requires_all_arrays_exactly_equal(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["gate_face_velocity_ms"][1] = .2
    data["gate_face_velocity_ms"][2] = .1
    data["gate_face_flow_m3s"][1, -1] = 2.
    data["gate_face_flow_m3s"][2, -1] = -1.
    save_data(case, data)
    metadata = {"expected": ["moving", "reversal"], "records": [
        {"name": "moving", "time_s": 60., "velocity_norm": .2, "net_q_before": 0., "net_q_after": 4.},
        {"name": "reversal", "time_s": 120., "velocity_norm": .1, "net_q_before": 4., "net_q_after": -2.}]}
    write_json(case / "checkpoints.json", metadata)
    state_keys = ("time_s", "basin_volume_m3", "basin_salt_psum3", "basin_dye_kg",
                  "gate_volume_m3", "gate_salt_psum3", "gate_dye_kg", "native_totals",
                  "gate_face_flow_m3s", "gate_face_velocity_ms")
    payload = {f"{name}_{key}": data[key][-1].copy() for name in ("moving", "reversal") for key in state_keys}
    np.savez(case / "checkpoint-continuous.npz", **payload)
    np.savez(case / "checkpoint-resumed.npz", **payload)
    assert AUDIT.audit_case(case)["status"] == "pass"
    payload["moving_gate_face_velocity_ms"] = payload["moving_gate_face_velocity_ms"] + 1e-12
    np.savez(case / "checkpoint-resumed.npz", **payload)
    assert AUDIT.audit_case(case)["status"] == "fail"
    metadata["records"][1]["time_s"] = 60.
    write_json(case / "checkpoints.json", metadata)
    receipt = AUDIT.audit_case(case)
    assert receipt["metrics"]["checkpoint_reversal_event"]["max_excess"] > 0


def test_package_hashes_and_missing_case_cannot_be_bypassed(tmp_path):
    case = tmp_path / "case"
    fixture_case(case)
    row = {"path": "case", "status": "completed", **{
        f"{kind}_sha256": AUDIT.digest(case / filename)
        for kind, filename in (("witness", "witness.npz"), ("declaration", "declaration.json"),
                               ("results", "results.json"))}}
    write_json(tmp_path / "results.json", {"cases": [row]})
    assert AUDIT.audit_package(tmp_path)["status"] == "pass"
    fixture_case(tmp_path / "unlisted")
    with pytest.raises(AUDIT.AuditError, match="case set"):
        AUDIT.audit_package(tmp_path)


def test_boundary_sign_mutation_is_detected(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["external_amounts"] *= -1
    save_data(case, data)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["global_volume_m3"]["max_abs_residual"] == pytest.approx(2.)


def test_inventory_tolerance_cannot_be_relaxed_by_declaration(tmp_path):
    case = tmp_path / "case"
    data, declaration, _ = fixture_case(case)
    declaration["tol"]["inventory_abs"] = 1000.
    data["basin_salt_psum3"][1, 0, 0] += .001
    write_json(case / "declaration.json", declaration)
    save_data(case, data)
    assert AUDIT.audit_case(case)["status"] == "fail"


def test_completed_label_cannot_hide_a_shortened_horizon(tmp_path):
    case = tmp_path / "case"
    data, _, _ = fixture_case(case)
    data["time_s"] *= .5
    save_data(case, data)
    with pytest.raises(AUDIT.AuditError, match="declared horizon"):
        AUDIT.audit_case(case)


def test_exchange_step_cannot_exceed_declaration_and_final_partial_is_allowed(tmp_path):
    case = tmp_path / "case"
    data, declaration, result = fixture_case(case)
    data["time_s"][1] = 75.
    save_data(case, data)
    with pytest.raises(AUDIT.AuditError, match="timestep"):
        AUDIT.audit_case(case)
    declaration["dt_s"] = 75.
    write_json(case / "declaration.json", declaration)
    result["accepted"][0]["end_s"] = 75.
    result["accepted"][1]["start_s"] = 75.
    write_json(case / "results.json", result)
    assert AUDIT.audit_case(case)["status"] == "pass"


def test_accepted_clock_record_is_not_assumed_from_its_count(tmp_path):
    case = tmp_path / "case"
    _, _, result = fixture_case(case)
    result["accepted"][1]["start_s"] = 59.
    write_json(case / "results.json", result)
    with pytest.raises(AUDIT.AuditError, match="record times"):
        AUDIT.audit_case(case)


def test_summary_counterflow_requires_opposite_layers_on_same_face(tmp_path):
    case = tmp_path / "case"
    data, declaration, result = fixture_case(case)
    # At t=60 the two faces point in opposite directions, but each face has
    # only one sign. Only the last sample has a genuine opposed-layer face.
    data["gate_face_flow_m3s"][1] = [[1., 1.], [-1., -1.]]
    data["gate_face_flow_m3s"][2] = [[1., -1.], [0., 0.]]
    save_data(case, data)
    declaration["counterflow_threshold_m3s"] = 1e-6
    write_json(case / "declaration.json", declaration)
    result["summary"] = {"final_dye_kg": {"bay": 50., "gate": 12.5, "coast": 50.},
                         "gross_coast_dye_in_kg": 0., "gross_coast_dye_out_kg": 0.,
                         "max_iterations": 3, "max_coupling_residual": [0.] * 4,
                         "simultaneous_counterflow_samples": 1}
    write_json(case / "results.json", result)
    assert AUDIT.audit_case(case)["status"] == "pass"
    result["summary"]["simultaneous_counterflow_samples"] = 2
    write_json(case / "results.json", result)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["summary_counterflow_samples"]["max_abs_residual"] == 1.


def test_optional_guess_retractions_reconcile_witness_records_and_summary(tmp_path):
    case = tmp_path / "case"
    data, declaration, result = fixture_case(case)
    data["guess_retractions"] = np.array([1, 0])
    result["accepted"][0].update(guess_retractions=1, safeguards=[
        {"previous_guess": .7, "new_guess": 0.},
        {"previous_guess": 0., "new_guess": 0.}])
    result["accepted"][1].update(guess_retractions=0, safeguards=[])
    declaration["counterflow_threshold_m3s"] = 1e-6
    result["summary"] = {"final_dye_kg": {"bay": 50., "gate": 12.5, "coast": 50.},
                         "gross_coast_dye_in_kg": 0., "gross_coast_dye_out_kg": 0.,
                         "max_iterations": 3, "max_coupling_residual": [0.] * 4,
                         "simultaneous_counterflow_samples": 0, "boundary_guess_retractions": 1}
    write_json(case / "declaration.json", declaration)
    write_json(case / "results.json", result)
    save_data(case, data)
    assert AUDIT.audit_case(case)["status"] == "pass"
    result["summary"]["boundary_guess_retractions"] = 0
    write_json(case / "results.json", result)
    receipt = AUDIT.audit_case(case)
    assert receipt["status"] == "fail"
    assert receipt["metrics"]["summary_boundary_guess_retractions"]["max_abs_residual"] == 1.
    result["summary"]["boundary_guess_retractions"] = 1
    result["accepted"][0]["safeguards"][0]["new_guess"] = .7
    write_json(case / "results.json", result)
    with pytest.raises(AUDIT.AuditError, match="safeguard changes"):
        AUDIT.audit_case(case)
    result["accepted"][0]["safeguards"][0]["new_guess"] = 0.
    result["accepted"][0]["guess_retractions"] = 0
    write_json(case / "results.json", result)
    with pytest.raises(AUDIT.AuditError, match="accepted guess_retractions"):
        AUDIT.audit_case(case)
    result["accepted"][0]["guess_retractions"] = 1
    write_json(case / "results.json", result)
    for bad in (np.array([-1, 0]), np.array([.5, 0]), np.array([np.nan, 0]), np.array([1])):
        data["guess_retractions"] = bad
        save_data(case, data)
        with pytest.raises(AUDIT.AuditError, match="guess_retractions"):
            AUDIT.audit_case(case)
