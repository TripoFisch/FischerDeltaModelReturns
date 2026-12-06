"""Adversarial gates for coupled support, counts and original-array identity."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location("candidate_coupled_score", Path(__file__).with_name("coupled_score.py"))
S = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(S)


def fixture(path):
    path.mkdir()
    declaration = {"cell_lengths_m": [1., 1.], "layers": 1, "basin_area_m2": [20., 40.],
                   "basin_bed_m": [-1., -1.], "tol": {"level_m": 1e-8, "interface_m": 1e-8, "salinity_psu": 1e-8}}
    (path / "declaration.json").write_text(json.dumps(declaration))
    data = {"time_s": np.array([0., 1.]), "substeps": np.array([3]), "iterations": np.array([4]),
            "port_amounts": np.zeros((1, 2, 1, 6)), "external_amounts": np.zeros((1, 2, 1, 3)),
            "coupling_residual": np.zeros((1, 4)), "gate_face_velocity_ms": np.zeros((2, 3, 1)),
            "gate_face_flow_m3s": np.zeros((2, 3, 1))}
    for owner in ("basin", "gate"):
        data[owner + "_volume_m3"] = np.ones((2, 2, 1)) * 20
        data[owner + "_salt_psum3"] = np.ones((2, 2, 1)) * 40
        data[owner + "_dye_kg"] = np.zeros((2, 2, 1))
    np.savez(path / "witness.npz", **data)
    row = dict(step=0, start_s=0., end_s=1., substeps=3, iterations=4, native_audit_available=1)
    row.update({f"{scalar}_{name}": 0 for scalar in ("salt", "dye") for name in S.NAMES})
    row.update(salt_zero_slope=2, salt_port_fallback=4, dye_reconstructed=2, dye_port_fallback=4)
    return data, row


def write(path, row):
    with (path / "transport-audit.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(row))
        writer.writeheader()
        writer.writerow(row)


def test_decision_counts_are_exclusive_complete_and_clock_bound(tmp_path):
    folder = tmp_path / "case"
    data, row = fixture(folder)
    write(folder, row)
    report = S.decisions(folder, "LimitedLinearMinmod", data)
    assert report["fractions"]["dye"]["eligible"] == 1 / 3
    row["dye_reconstructed"] += 1
    write(folder, row)
    with pytest.raises(ValueError, match="incomplete"):
        S.decisions(folder, "LimitedLinearMinmod", data)
    row["dye_reconstructed"] -= 1
    row["end_s"] = 2
    write(folder, row)
    with pytest.raises(ValueError, match="clock"):
        S.decisions(folder, "LimitedLinearMinmod", data)


def test_untouched_baseline_has_explicitly_unavailable_counts(tmp_path):
    folder = tmp_path / "case"
    data, row = fixture(folder)
    row["native_audit_available"] = 0
    for scalar in ("salt", "dye"):
        for name in S.NAMES:
            row[f"{scalar}_{name}"] = ""
    write(folder, row)
    assert not S.decisions(folder, "DonorCell", data)["available"]
    row["salt_reconstructed"] = 0
    write(folder, row)
    with pytest.raises(ValueError, match="invented"):
        S.decisions(folder, "DonorCell", data)


def test_baseline_scientific_array_parity_requires_verified_original_bytes(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    data, _ = fixture(old)
    fixture(new)
    path = old / "witness.npz"
    receipt = {"matrix": "d", "members": {"matrix-d/results/old/witness.npz":
               {"bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}
    assert S.baseline_parity(new, old, receipt)["pass"]
    data["gate_dye_kg"][1, 0, 0] = 1e-14
    np.savez(new / "witness.npz", **data)
    assert not S.baseline_parity(new, old, receipt)["pass"]
    receipt["members"]["matrix-d/results/old/witness.npz"]["sha256"] = "wrong"
    with pytest.raises(ValueError, match="unverified"):
        S.baseline_parity(new, old, receipt)


def test_passivity_comparison_retains_signed_change_and_tolerance_units(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    fixture(old)
    data, _ = fixture(new)
    data["basin_volume_m3"][1, 0, 0] += 2
    np.savez(new / "witness.npz", **data)
    result = S.comparison(old, new, "test")
    assert result["fields"]["basin_volume_m3"]["mean_signed_by_time"] == [0., 1.]
    assert result["boundary_differences_in_original_tolerance_units"]["level_m"]["maximum_tolerance_units"] == pytest.approx(1e7)
    data["time_s"][:] = 0
    np.savez(new / "witness.npz", **data)
    with pytest.raises(ValueError, match="clock"):
        S.comparison(old, new, "test")


def test_missing_cases_do_not_produce_passing_subset(tmp_path):
    result = S.score(tmp_path, tmp_path)
    assert result["status"] == "fail" and result["counts"]["cases"] == 0
    assert len(result["errors"]) == 49
