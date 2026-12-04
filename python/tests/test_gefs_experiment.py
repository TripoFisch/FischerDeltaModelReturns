"""Scientific invariants of the separate reconstructed-weather diagnostic."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

path = Path(__file__).parents[2] / "tools/validation/gefs_weather/run.py"
spec = importlib.util.spec_from_file_location("gefs_weather_experiment", path)
experiment = importlib.util.module_from_spec(spec)
spec.loader.exec_module(experiment)


def test_crps_matches_analytic_two_member_and_deterministic_scores():
    np.testing.assert_allclose(experiment.crps(np.array([[0., 3.], [2., 5.]]), np.array([1., 3.])), [.5, .5])
    np.testing.assert_allclose(experiment.crps(np.array([[0., 3.]]), np.array([1., 1.])), [1., 2.])
    with pytest.raises(ValueError, match="complete matched"):
        experiment.crps(np.array([[np.nan]]), np.array([1.]))


def test_daily_rain_window_uses_native_noon_boundaries_and_rejects_gaps():
    data = {"stage_iv": [
        {"end": 43200, "areas": {"a": {"mm": 24., "selected_cells": 4, "valid_cells": 4}}},
        {"end": 129600, "areas": {"a": {"mm": 48., "selected_cells": 4, "valid_cells": 4}}},
    ]}
    values = experiment.observed_hourly(data, "a", 8 * 3600, 24)
    np.testing.assert_array_equal(values, [1.] * 4 + [2.] * 20)
    data["stage_iv"].pop()
    with pytest.raises(ValueError, match="missing observation"):
        experiment.observed_hourly(data, "a", 8 * 3600, 24)


def test_memberwise_nonlinear_routing_retains_pulse_tail_and_volume():
    parameters = {"curve_number": 77., "area_km2": 842.9, "lag_hours": 7.9}
    q, budgets = experiment.route(np.array([[0.], [30.]]), 0, 1, parameters, 0.)
    assert q[0, 0] == 0 and q[1, 0] > 0
    wet = budgets[1]
    assert wet["full_routed_volume_m3"] == pytest.approx(wet["generated_volume_with_initialization_m3"])
    assert wet["routed_after_forecast_tail_m3"] > wet["routed_during_forecast_m3"]
    mean_rain_q, _ = experiment.route(np.array([[15.]]), 0, 1, parameters, 0.)
    assert q.mean() > mean_rain_q.mean()  # averaging weather before CN loses runoff
