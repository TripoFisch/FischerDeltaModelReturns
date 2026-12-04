"""Fixed salinity sensitivities preserve causality, paired states and reference scores."""
import importlib.util
from pathlib import Path

import numpy as np

from fdmr_runner.assimilation import settings
from test_forecast_origin import case, experiment

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/storm_diagnosis.py"
SPEC = importlib.util.spec_from_file_location("storm_diagnosis", PATH)
diagnosis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diagnosis)

VARIANTS = [{"name": "standard", "window_h": 25., "error_ratio": .25},
            {"name": "weaker", "window_h": 25., "error_ratio": 1.},
            {"name": "tidal_cycle", "window_h": 12.5, "error_ratio": .25},
            {"name": "weaker_tidal_cycle", "window_h": 12.5, "error_ratio": 1.}]


def test_error_decomposition_separates_wrong_sign_from_overshoot():
    def row(free, corrected):
        return {"measured": 100., "free": free, "assimilated": corrected}
    assert diagnosis.decomposition(row(80., 60.))["classification"] == "reinforces_free_error"
    assert diagnosis.decomposition(row(120., 160.))["classification"] == "reinforces_free_error"
    assert diagnosis.decomposition(row(120., 70.))["classification"] == "overshoot"
    assert diagnosis.decomposition(row(120., 90.))["classification"] == "improved"
    assert diagnosis.decomposition(row(120., 80.))["classification"] == "unchanged"


def test_common_branch_reproduces_reference_and_cannot_use_future_or_withheld_observations():
    water, src, grid, initial, obs, verification, given, held, origin, last = case()
    config = settings({"assimilation": {"base": 100.}})
    before = experiment.state_digest(initial)
    result, arrays = diagnosis.compare(water, src, grid, 0, last, initial, origin, config,
                                       VARIANTS, given, held, obs, verification)
    baseline = experiment.paired(water, src, grid, 0, last, initial, origin, config,
                                 given, held, obs, verification)
    assert result["variants"]["standard"]["prediction_sha256"] == baseline["prediction_sha256"]["assimilated"]
    assert result["variants"]["standard"]["held_out_by_day"] == [
        {k: v for k, v in row.items() if k not in ("available_hours", "full_day")}
        for row in baseline["held_out_by_day"]]
    assert result["pairing"]["branch_state_sha256"] == baseline["pairing"]["branch_state_sha256"]
    assert result["pairing"]["identical_before_analysis"]
    assert experiment.state_digest(initial) == before
    assert set(arrays) >= {"free", "verification", "branch_records", "standard", "weaker", "tidal_cycle"}
    for variant in result["variants"].values():
        assert abs(variant["mass_check"]["unaccounted_over_mass"]) < 1e-7
    obs[origin // grid.dt + 1:] = 1e9
    verification[:, 1] *= 10
    changed, changed_arrays = diagnosis.compare(water, src, grid, 0, last, initial, origin, config,
                                                VARIANTS, given, held, obs, verification)
    for variant in result["variants"]:
        assert result["variants"][variant]["prediction_sha256"] == changed["variants"][variant]["prediction_sha256"]
        assert np.array_equal(arrays[variant], changed_arrays[variant])
    assert result["variants"]["standard"]["aggregate"] != changed["variants"]["standard"]["aggregate"]
