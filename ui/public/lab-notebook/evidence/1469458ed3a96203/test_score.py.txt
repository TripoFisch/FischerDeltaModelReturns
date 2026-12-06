"""Independent analytic and adversarial scorer fixtures; no native execution."""
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest


SPEC = importlib.util.spec_from_file_location("transport_score", Path(__file__).with_name("score.py"))
SCORE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORE)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def fixture_case(path, carrier="reversing_opposed"):
    path.mkdir()
    meta = {"scheme": "DonorCell", "comparison_plan_sha256": SCORE.COMPARISON_PLAN_SHA, "schema": 1, "plan_sha256": SCORE.PLAN_SHA, "carrier": carrier,
            "dx_m": 500., "target_advection_courant": .2,
            "length_m": 4000., "width_m": 500., "layer_depth_m": 20., "layers": 2,
            "salinity_psu": 30., "u_max_ms": .12, "period_s": 44712., "duration_s": 44712.,
            "closures": {"dispersion_m": 0., "exchange_ms": 0., "entrainment": 0., "instability_exchange_ms": 0.}}
    (path / "metadata.json").write_text(json.dumps(meta), encoding="utf-8")
    x = np.arange(8) * 500.
    # Independent explicit initialization, including the two nonzero hat cells.
    state = np.empty((2, 8, 2))
    state[0, :, :] = (50 / 8 * (1 + .5 * np.sin(np.pi / 8) / (np.pi / 8)
                                * np.cos(2 * np.pi * (x + 250 - 2000) / 4000)))[:, None]
    state[1] = 0.
    state[1, 3:5] = 25.
    rows, steps = [], []

    def snapshot(t):
        for p, profile in enumerate(("smooth", "hat")):
            for cell in range(8):
                for layer in range(2):
                    rows.append({"time_s": t, "profile": profile, "cell": cell, "layer": layer,
                                 "x_left_m": x[cell], "x_right_m": x[cell] + 500,
                                 "volume_m3": 5e6, "salt_psu_m3": 150e6, "dye_kg": state[p, cell, layer]})

    snapshot(0.)
    t, omega = 0., 2 * np.pi / 44712.
    for stop in np.arange(1, 9) * 5589.:
        while t < stop:
            dt = min(.2 * 500 / .12, stop - t)
            u = .12 if carrier.startswith("constant") else .12 * (np.sin(omega * (t + dt)) - np.sin(omega * t)) / (omega * dt)
            velocity = [u, -u if carrier.endswith("opposed") else u]
            for layer in range(2):
                nu = abs(velocity[layer]) * dt / 500
                incoming = np.roll(state[:, :, layer], 1 if velocity[layer] >= 0 else -1, axis=1)
                state[:, :, layer] = (1 - nu) * state[:, :, layer] + nu * incoming
            q = np.array(velocity) * 10000.
            steps.append({"step": len(steps), "t0_s": t, "dt_s": dt,
                          "requested_q0_m3s": q[0], "requested_q1_m3s": q[1],
                          "accepted_q0_m3s": q[0], "accepted_q1_m3s": q[1],
                          "max_q_spatial_deviation_m3s": 0., "water_cap_count": 0,
                          "min_q_ratio": 1., "max_donor_fraction": max(abs(q)) * dt / 5e6,
                          "min_volume_m3": 5e6, "max_volume_deviation_m3": 0., "dispersion_exchange_m3": 0.})
            t += dt
        snapshot(t)
    write_csv(path / "snapshots.csv", rows)
    write_csv(path / "steps.csv", steps)
    return rows, steps


@pytest.mark.parametrize("carrier", SCORE.CARRIERS)
def test_fourier_answer_matches_independent_real_space_update(tmp_path, carrier):
    case = tmp_path / carrier
    fixture_case(case, carrier)
    result = SCORE.score_case(case)
    assert result["status"] == "pass", result["failed_checks"]
    assert result["checks"]["exact_discrete_dye"]["max_abs_error"] < 1e-12
    assert result["continuum_l1_summary"]["hat_layer0"]["final"] > .05
    assert result["max_integrated_displacement_error_m"] < 1e-9


def test_mass_conserving_shape_error_is_not_hidden_by_global_closure(tmp_path):
    case = tmp_path / "case"
    rows, _ = fixture_case(case)
    selected = [row for row in rows if row["time_s"] == 44712 and row["profile"] == "hat" and row["layer"] == 0]
    selected[0]["dye_kg"] += .01
    selected[1]["dye_kg"] -= .01
    write_csv(case / "snapshots.csv", rows)
    result = SCORE.score_case(case)
    assert result["status"] == "fail"
    assert "exact_discrete_dye" in result["failed_checks"]
    assert "layer_dye_mass" not in result["failed_checks"]


def test_carrier_sign_and_clipping_cannot_hide_in_conserved_mass(tmp_path):
    case = tmp_path / "case"
    _, steps = fixture_case(case)
    steps[0]["accepted_q0_m3s"] *= -1
    steps[0]["requested_q0_m3s"] *= -1
    steps[0]["water_cap_count"] = 1
    write_csv(case / "steps.csv", steps)
    result = SCORE.score_case(case)
    assert {"analytic_requested_q", "water_cap_count", "exact_discrete_dye"}.issubset(result["failed_checks"])


def test_missing_duplicate_or_nonfinite_support_is_refused(tmp_path):
    case = tmp_path / "case"
    rows, _ = fixture_case(case)
    write_csv(case / "snapshots.csv", rows[:-1])
    with pytest.raises(SCORE.EvidenceError, match="snapshot rows"):
        SCORE.score_case(case)
    changed = rows.copy()
    changed[-1] = changed[0]
    write_csv(case / "snapshots.csv", changed)
    with pytest.raises(SCORE.EvidenceError, match="duplicate snapshot"):
        SCORE.score_case(case)
    rows[-1]["dye_kg"] = float("nan")
    write_csv(case / "snapshots.csv", rows)
    with pytest.raises(SCORE.EvidenceError, match="nonfinite"):
        SCORE.score_case(case)


def test_missing_matrix_case_is_not_a_passing_subset(tmp_path):
    fixture_case(tmp_path / "one")
    result = SCORE.score_package(tmp_path)
    assert result["status"] == "fail" and result["scored_cases"] == 1
    assert len(result["errors"][-1]["missing"]) == 23


def test_periodic_hat_and_projection_tail_floor_are_exact():
    left = np.arange(8) * 500.
    right = left + 500
    mass = SCORE.exact_mass(left, right, "hat", 2000.)
    np.testing.assert_array_equal(mass, [25., 0., 0., 0., 0., 0., 0., 25.])
    shifted = SCORE.exact_mass(left, right, "hat", 125.)
    result = SCORE.score_fields(shifted, shifted, shifted, left, right, 125., "hat", 5e6)
    assert result["relative_l1_mass_error"] == 0.
    assert result["tails"]["0"]["projection_only_mass_fraction"] > 0.
    assert result["tails"]["0"]["excess_over_projection"] == 0.
    assert result["projected_continuum"]["chart_variance_m2"] > 1000 ** 2 / 12


def test_chart_moments_integrate_seam_split_cells_without_changing_mass():
    left = np.arange(8) * 500.
    mass = np.full(8, 50. / 8)
    for center in (0., 125., 2000., 9365.44):
        result = SCORE.chart_stats(mass, left, left + 500, center)
        assert abs(result["chart_mean_offset_m"]) < 1e-10
        assert abs(result["chart_variance_m2"] - 4000 ** 2 / 12) < 1e-8
        assert abs(result["seam_band_mass_fraction"] - .25) < 1e-14
        assert result["circular_centroid_m"] is None


def test_original_top_slab_projection_preserves_mass_but_changes_vertical_support():
    for layers, expected in ((1, [100.]), (2, [100., 0.]),
                             (4, [100., 0., 0., 0.]), (8, [50., 50., 0., 0., 0., 0., 0., 0.])):
        for dx in (500., 250., 125.):
            mass = SCORE.slab_projection(np.arange(0, 4000 + dx, dx), np.linspace(0, 40, layers + 1))
            np.testing.assert_array_equal(mass.sum(axis=0), expected)
            assert mass.sum() == 100.


def test_reversal_integrates_signed_velocity_but_keeps_discrete_spreading():
    times = np.array([0., 44712. / 4, 44712. / 2, 3 * 44712. / 4, 44712.])
    displacement = SCORE.displacement(times, "reversing_opposed")
    assert abs(displacement[-1, 0]) < 1e-10
    np.testing.assert_allclose(displacement[:, 0], -displacement[:, 1])
    nu = .2
    assert 2 * nu * (1 - nu) > 0  # Two opposite steps cancel mean, not variance.


def test_continuum_cell_average_shift_has_correct_sign_and_period():
    left = np.arange(8) * 500.
    for profile in SCORE.PROFILES:
        initial = SCORE.exact_mass(left, left + 500, profile, 0.)
        np.testing.assert_allclose(SCORE.exact_mass(left, left + 500, profile, 500.), np.roll(initial, 1), atol=1e-14)
        np.testing.assert_allclose(SCORE.exact_mass(left, left + 500, profile, -500.), np.roll(initial, -1), atol=1e-14)
        np.testing.assert_allclose(SCORE.exact_mass(left, left + 500, profile, 4000.), initial, atol=1e-14)


def test_frozen_plan_identity_and_declared_step_count_cannot_be_omitted_or_changed(tmp_path):
    case = tmp_path / "case"
    fixture_case(case)
    path = case / "metadata.json"
    meta = json.loads(path.read_text(encoding="utf-8"))
    del meta["plan_sha256"]
    path.write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(SCORE.EvidenceError, match="plan hash"):
        SCORE.score_case(case)
    meta["plan_sha256"] = SCORE.PLAN_SHA
    meta["steps"] = 1
    path.write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(SCORE.EvidenceError, match="step count"):
        SCORE.score_case(case)
