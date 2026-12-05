"""Scientific support and exact-control safeguards for the matched contest."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location("contest_controls", Path(__file__).with_name("controls.py"))
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def test_fixed_means_preserve_linear_velocity_and_require_adjacent_wet_support():
    t = np.arange(30)*3600.
    values = (np.arange(30)+2j*np.arange(30))[:, None]
    data = {"t": t, "mask": np.ones((30, 1), bool), "model_control_surface2m": values}
    centered = C.common_time(data, "hour_centered")
    preceding = C.common_time(data, "preceding_hour")
    np.testing.assert_allclose(centered["model_control_surface2m"][1:-1], values[1:-1], atol=1e-13)
    np.testing.assert_allclose(preceding["model_control_surface2m"][1:-1], (values[:-2]+values[1:-1])/2, atol=1e-13)
    data["mask"][8] = False
    data["t"][20:] += 3600
    assert not C.common_time(data, "instantaneous")["mask"][[0, 7, 8, 9, 19, 20, 29]].any()


def test_parity_rejects_mask_counts_and_bias_even_when_rmse_matches():
    expected = {"pairs": 30, "scores": {"vector_rmse_mps": .2, "east_bias_mps": .1}}
    with pytest.raises(ValueError, match="Parity"):
        C.compare(expected, {**expected, "pairs": 29})
    with pytest.raises(ValueError, match="Parity"):
        C.compare(expected, {"pairs": 30, "scores": {"vector_rmse_mps": .2, "east_bias_mps": -.1}})


def test_grid_matching_rejects_ambiguity_and_missing_coordinates():
    with pytest.raises(ValueError, match="uniquely"):
        C.unique([1.], [1., 1.+1e-6], 1e-5)
    with pytest.raises(ValueError, match="uniquely"):
        C.unique([1.], [1.001], 1e-5)


def test_missing_exact_prior_day_is_not_nearest_filled():
    t = np.array([0, 3600, 25*3600])
    obs = np.array([1+2j, 3+4j, 5+6j])
    repeated = C.METRICS._model.interpolate_previous(t, obs)
    assert np.isnan(repeated[:2]).all()
    assert repeated[2] == obs[1]


def test_first_model_hour_uses_available_previous_day_outside_model_window():
    radar = {"t": np.arange(-24, 3)*3600., "u": np.arange(27.)[:, None, None], "v": np.zeros((27, 1, 1))}
    obs, previous = C.provider_vectors(radar, np.arange(3)*3600., np.array([0]), np.array([0]))
    np.testing.assert_array_equal(obs[:, 0], [24, 25, 26])
    np.testing.assert_array_equal(previous[:, 0], [0, 1, 2])


def test_candidate_cannot_gain_score_by_censoring_a_supported_row():
    t = np.arange(24)*3600.
    data = {"t": t, "lat": np.array([38.]), "lon": np.array([-123.]),
            "observation": np.ones((24, 1), complex), "repeat24h": np.ones((24, 1), complex),
            "mask": np.ones((24, 1), bool), "model_control": np.ones((24, 1), complex)}
    data["model_control"][3] = np.nan
    plan = {"inputs": {"start_utc": "1970-01-01T00:00:00Z", "end_utc": "1970-01-02T00:00:00Z"},
            "blocks": [], "regions": {"all": [-90, 90, -180, 180]}}
    with pytest.raises(ValueError, match="censor"):
        C.METRICS.panel(data, plan)
