"""Continuous loss/storage must conserve water without inventing parameters."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tools/validation/runoff_storage"


def load(name):
    spec = importlib.util.spec_from_file_location("test_storage_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


model = load("model")
runner = load("run")


def soil(**changes):
    result = {"weight": 1., "depth_mm": 1000., "theta_wilting": .1,
              "theta_field_capacity": .3, "theta_saturation": .5,
              "k_low_mm_h": 1., "k_representative_mm_h": 5., "k_high_mm_h": 10.}
    return {**result, **changes}


def test_wet_dry_sequence_closes_water_and_limits_et_to_stored_water():
    rain = [0, 30, 500, 0, 0, 80]
    pet = [10, 10, 10, 600, 40, 2]
    flux, budget = model.simulate(rain, pet, [soil()], "wilting")
    assert flux["et_mm"][0] == 0 and flux["et_mm"][4] == 0
    assert np.all((flux["stored_mm"] >= 0) & (flux["stored_mm"] <= 400))
    assert budget["runoff_mm"] > 0 and budget["deep_loss_mm"] > 0
    assert budget["residual_mm"] == pytest.approx(0, abs=1e-10)
    assert sum(rain) == pytest.approx(sum(flux["runoff_mm"] + flux["et_mm"] + flux["deep_loss_mm"]) + flux["stored_mm"][-1])


def test_constant_infiltration_uses_only_time_remaining_after_deficit_fills():
    # 50mm deficit,100mm/h rain: half the hour remains at10mm/h conductivity.
    p = soil(depth_mm=250, k_representative_mm_h=10)
    flux, _ = model.simulate([100], [0], [p], "field_capacity")
    assert flux["deep_loss_mm"][0] == pytest.approx(5)
    assert flux["runoff_mm"][0] == pytest.approx(45)


def test_dry_day_does_not_reset_antecedent_soil_storage():
    rain = [150] + [0] * 25 + [100]
    flux, _ = model.simulate(rain, [0] * len(rain), [soil()], "field_capacity")
    assert flux["stored_mm"][25] == pytest.approx(350)
    assert flux["runoff_mm"][-1] > 0


def test_supported_area_is_not_renormalized_and_missing_forcing_fails():
    flux, budget = model.simulate([10], [0], [soil(weight=.4, k_representative_mm_h=0)], "saturation")
    assert flux["runoff_mm"][0] == 4
    assert budget["rain_mm"] == 4 and budget["supported_area_fraction"] == .4
    with pytest.raises(ValueError, match="missing"):
        model.simulate([10, np.nan], [0, 0], [soil()])
    with pytest.raises(ValueError, match="invalid soil"):
        model.simulate([10], [0], [soil(theta_field_capacity=.6)])


def test_explicit_unknown_area_bounds_preserve_water_and_full_routing_tail():
    w = {"rain_mm": [0., 0., 100.], "pet_mm": [0., 0., 0.], "start": 0, "spin_start": 0}
    soils = {"profiles": [soil(weight=.5)], "unsupported_fraction": .5}
    plan = {"baseline_curve_number": 77, "routing_lag_hours": 7.9, "area_km2": 1.}
    flows, budgets, _ = runner.predictions(w, soils, plan, 2.)
    assert len(flows) == 29
    low = budgets['soil_representative_field_capacity_zero']
    high = budgets['soil_representative_field_capacity_allrain']
    assert low['unsupported_retention_or_loss_mm'] == 50
    assert high['unsupported_runoff_mm'] == 50
    assert high['routing']['generated_m3'] - low['routing']['generated_m3'] == pytest.approx(50000)
    assert high['routing']['routed_after_evaluation_m3'] > 0
    assert high['routing']['routing_residual_m3'] == pytest.approx(0, abs=1e-8)


def test_initial_state_and_source_conductivity_uncertainty_are_kept_separate():
    dry, _ = model.simulate([20], [0], [soil()], "wilting", "low")
    wet_low, _ = model.simulate([20], [0], [soil()], "saturation", "low")
    wet_high, _ = model.simulate([20], [0], [soil()], "saturation", "high")
    assert dry['runoff_mm'][0] == 0
    assert wet_low['runoff_mm'][0] == 19
    assert wet_high['runoff_mm'][0] == 10


def test_horizon_units_harmonic_conductivity_and_unknown_area(tmp_path):
    prepare = load("prepare")
    (tmp_path / "summary.json").write_text(json.dumps({"point_count": 2, "mapunits": 1,
        "point_map_rows": [{"point_id": 0, "mukey": "m"}, {"point_id": 1, "mukey": "m"}]}))
    def table(name, rows, columns=None):
        keys = list(rows[0]) if rows else columns
        (tmp_path / name).write_text(json.dumps({"Table": [keys] + [[r[k] for k in keys] for r in rows]}))
    table("components.json", [{"mukey": "m", "cokey": "soil", "compname": "mapped", "comppct_r": 80},
                              {"mukey": "m", "cokey": "rock", "compname": "rock", "comppct_r": 20}])
    common = {"cokey": "soil", "wthirdbar_r": 30, "wfifteenbar_r": 10, "wsatiated_r": 50}
    table("horizons.json", [{**common, "chkey": "a", "hzdept_r": 0, "hzdepb_r": 50,
                             "ksat_l": 1, "ksat_r": 2, "ksat_h": 4},
                            {**common, "chkey": "b", "hzdept_r": 50, "hzdepb_r": 100,
                             "ksat_l": 2, "ksat_r": 4, "ksat_h": 8}])
    table("restrictions.json", [], ["cokey", "reskind", "resdept_r"])
    result = prepare.profiles(tmp_path)
    p = result["profiles"][0]
    assert result["unsupported_fraction"] == pytest.approx(.2)
    assert p["weight"] == .8 and p["depth_mm"] == 1000
    assert p["theta_field_capacity"] == .3
    assert p["k_representative_mm_h"] == pytest.approx(9.6)


def test_future_gauge_values_cannot_change_predictions(tmp_path):
    plan = {"baseline_curve_number": 77, "routing_lag_hours": 7.9, "area_km2": 1., "classification": "test"}
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan))
    start = 24 * 3600
    data = {"plan_sha256": runner.sha(plan_path), "nwm_rows_m3s": [], "limitations": [],
            "soils": {"profiles": [soil()], "unsupported_fraction": 0., "units": "test", "sample_points": 1, "mapunits": 1},
            "gauge_rows_cfs": [{"t": t, "value": 1., "qualifier": None} for t in range(0, start + 6 * 3600, 900)],
            "windows": [{"name": "x", "classification": "test", "start": start, "spin_start": 0,
                         "end": start + 6 * 3600, "requested_end": start + 6 * 3600,
                         "rain_mm": [0.] * 24 + [80.] * 6, "pet_mm": [0.] * 30, "forcing_tail_excluded_hours": 0}]}
    path = tmp_path / "data.json"
    path.write_text(json.dumps(data))
    runner.run(path, plan_path, tmp_path / "first")
    for row in data["gauge_rows_cfs"]:
        if row["t"] >= start:
            row["value"] = 1000.
    path.write_text(json.dumps(data))
    runner.run(path, plan_path, tmp_path / "second")
    with np.load(tmp_path / "first/trajectories.npz") as first, np.load(tmp_path / "second/trajectories.npz") as second:
        assert not np.array_equal(first["x__observed"], second["x__observed"])
        for key in first.files:
            if key != "x__observed":
                np.testing.assert_array_equal(first[key], second[key])
