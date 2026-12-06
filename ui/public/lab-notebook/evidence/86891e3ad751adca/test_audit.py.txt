"""Independent donor-cell witness fixtures and adversarial ownership checks."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A = load("candidate_audit", "audit.py")
T = load("candidate_fixture", "test_score.py")


def fixture(path):
    _, steps = T.fixture_case(path)
    times = np.arange(9) * 5589.
    witnesses = [i for i, row in enumerate(steps)
                 if np.min(abs(times[:-1] - row["t0_s"])) < 1e-7
                 or np.min(abs(times[1:] - row["t0_s"] - row["dt_s"])) < 1e-7]
    meta = json.loads((path / "metadata.json").read_text())
    meta["witness_steps"] = witnesses
    (path / "metadata.json").write_text(json.dumps(meta))
    audit, cells, faces, snaps = [], [], [], []
    volume, n = 5e6, 8
    state = np.zeros((2, n, 2, 3))
    state[..., 0] = volume
    state[..., 1] = volume * 30
    for p, profile in enumerate(A.S.PROFILES):
        state[p, :, :, 2] = A.S.exact_mass(np.arange(n) * 500., (np.arange(n) + 1) * 500., profile, 0.)[:, None]

    def snapshot(t):
        for p, profile in enumerate(A.S.PROFILES):
            for c in range(n):
                for k in (0, 1):
                    snaps.append(dict(time_s=t, profile=profile, cell=c, layer=k,
                                      x_left_m=c * 500., x_right_m=(c + 1) * 500.,
                                      volume_m3=volume, salt_psu_m3=state[p, c, k, 1], dye_kg=state[p, c, k, 2]))
    snapshot(0.)
    for i, step in enumerate(steps):
        water = np.array([step[f"accepted_q{k}_m3s"] * step["dt_s"] for k in (0, 1)])
        for p, profile in enumerate(A.S.PROFILES):
            initial = state[p].copy()
            flux = np.empty_like(initial)
            kept = initial[..., 1:] * (1 - abs(water)[None, :, None] / volume)
            for k in (0, 1):
                donor = initial[:, k, 1:] if water[k] >= 0 else np.roll(initial[:, k, 1:], -1, axis=0)
                flux[:, k, 0] = water[k]
                flux[:, k, 1:] = water[k] * donor / volume
            incoming = np.maximum(np.roll(flux[..., 1:], 1, axis=0), 0) + np.maximum(-flux[..., 1:], 0)
            state[p, ..., 1:] = kept + incoming
            row = dict(step=i, t0_s=step["t0_s"], dt_s=step["dt_s"], profile=profile, cell_layers=16)
            for scalar in ("salt", "dye"):
                row.update({f"{scalar}_{name}": 0 for name in A.NAMES})
            for k in (0, 1):
                row[f"volume{k}_m3"] = volume * n
                row[f"salt{k}_psum3"] = state[p, :, k, 1].sum()
                row[f"dye{k}_kg"] = state[p, :, k, 2].sum()
            row.update(min_salt_psu=state[p, ..., 1].min() / volume,
                       max_salt_psu=state[p, ..., 1].max() / volume,
                       min_dye_kgm3=state[p, ..., 2].min() / volume,
                       max_dye_kgm3=state[p, ..., 2].max() / volume,
                       observer_parity_checked=int(i in witnesses))
            audit.append(row)
            if i not in witnesses:
                continue
            for c in range(n):
                for k in (0, 1):
                    base = dict(step=i, t0_s=step["t0_s"], dt_s=step["dt_s"], profile=profile, layer=k)
                    face = dict(base, face=c, from_cell=c, to_cell=(c + 1) % n,
                                requested_water_m3=water[k], accepted_water_m3=water[k],
                                salt_psum3=flux[c, k, 1], dye_kg=flux[c, k, 2])
                    faces.append(face)
                    cell = dict(base, cell=c, salt_reconstructed=0, dye_reconstructed=0)
                    for name, values, fields in (("initial", initial[c, k], ("volume_m3", "salt_psum3", "dye_kg")),
                                                ("retained", kept[c, k], ("salt_psum3", "dye_kg")),
                                                ("incoming", incoming[c, k], ("salt_psum3", "dye_kg")),
                                                ("horizontal", state[p, c, k], ("volume_m3", "salt_psum3", "dye_kg")),
                                                ("final", state[p, c, k], ("volume_m3", "salt_psum3", "dye_kg"))):
                        cell.update({f"{name}_{f}": value for f, value in zip(fields, values)})
                    cells.append(cell)
        end = step["t0_s"] + step["dt_s"]
        if np.min(abs(times[1:] - end)) < 1e-7:
            snapshot(end)
    for name, rows in (("scalar_audit", audit), ("witness_cells", cells), ("witness_faces", faces), ("snapshots", snaps)):
        T.write_csv(path / (name + ".csv"), rows)
    return audit, cells, faces


def test_nonuniform_rational_strip_oracle_and_reflection():
    values, flag = A.strips([2, 10, 18], [0, 20, 90], [3, 6], True)
    np.testing.assert_allclose(values, [15 / 4, 102 / 7, 47 / 28], rtol=0, atol=4e-15)
    assert flag and abs(values.sum() - 20) < 1e-14
    reflected, _ = A.strips([18, 10, 2], [90, 20, 0], [6, 3], True)
    np.testing.assert_allclose(reflected, values[[1, 0, 2]], rtol=0, atol=4e-15)
    exhausted, _ = A.strips([2, 10, 18], [0, 20, 90], [4, 6], True)
    np.testing.assert_allclose(exhausted, [38 / 7, 102 / 7, 0], atol=4e-15)
    with pytest.raises(A.S.EvidenceError, match="overdrawn"):
        A.strips([2, 10, 18], [0, 20, 90], [5, 6], True)


def test_independent_full_donor_witness_and_score(tmp_path):
    path = tmp_path / "case"
    fixture(path)
    result = A.audit_case(path)
    assert result["status"] == "pass", result["failures"]
    assert result["checks"] > 10000
    assert T.SCORE.score_case(path)["status"] == "pass"


@pytest.mark.parametrize("file,field", [("witness_faces", "dye_kg"), ("witness_cells", "retained_dye_kg"),
                                        ("witness_cells", "incoming_dye_kg")])
def test_booked_owner_amount_tampering_is_refused(tmp_path, file, field):
    path = tmp_path / "case"
    fixture(path)
    rows = A.S.table(path / (file + ".csv"))
    rows[0][field] = float(rows[0][field]) + .1
    T.write_csv(path / (file + ".csv"), rows)
    assert A.audit_case(path)["status"] == "fail"


def test_missing_or_duplicate_witness_and_count_tamper_is_refused(tmp_path):
    path = tmp_path / "case"
    audits, cells, _ = fixture(path)
    T.write_csv(path / "witness_cells.csv", cells[:-1])
    with pytest.raises(A.S.EvidenceError, match="whole-grid"):
        A.audit_case(path)
    T.write_csv(path / "witness_cells.csv", cells + cells[:1])
    with pytest.raises(A.S.EvidenceError, match="duplicate"):
        A.audit_case(path)
    T.write_csv(path / "witness_cells.csv", cells)
    audits[0]["dye_reconstructed"] = 1
    T.write_csv(path / "scalar_audit.csv", audits)
    with pytest.raises(A.S.EvidenceError, match="decision counts"):
        A.audit_case(path)


def test_candidate_donor_difference_is_diagnostic_but_bounds_are_hard(tmp_path):
    path = tmp_path / "case"
    rows, _ = T.fixture_case(path)
    meta = json.loads((path / "metadata.json").read_text())
    meta["scheme"] = "LimitedLinearMinmod"
    (path / "metadata.json").write_text(json.dumps(meta))
    selected = [r for r in rows if r["time_s"] == 44712 and r["profile"] == "hat" and r["layer"] == 0]
    selected[0]["dye_kg"] += .01
    selected[1]["dye_kg"] -= .01
    T.write_csv(path / "snapshots.csv", rows)
    result = T.SCORE.score_case(path)
    assert result["status"] == "pass"
    assert not result["checks"]["different_method_donor_reference"]["hard_gate"]
    selected[0]["dye_kg"] = 25.1
    T.write_csv(path / "snapshots.csv", rows)
    assert "discrete_initial_upper_bound_violation" in T.SCORE.score_case(path)["failed_checks"]
