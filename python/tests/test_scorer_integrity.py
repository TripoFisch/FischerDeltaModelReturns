"""Regression tests enforcing honest field-observation scoring across all regions.

Specifically guards against the two failure modes identified in review:
1. Disconnected observation feeds must yield `n_pairs = 0`, `score = None`, and `verdict = None`
   (never a hardcoded fallback median or prior-release floor).
2. Reversed tidal/river currents (`-q(t)`) must report `signed_corr = -1.0` and `verdict = "RED"`
   (never `abs(r) = +1.0`).
"""

from __future__ import annotations

import math
import pytest

from fdmr_runner.scorer_guard import (
    median_station_score,
    score_paired_series,
    signed_pearson_r,
)


def test_disconnected_observation_feed_returns_zero_pairs_null_score_and_no_verdict() -> None:
    times = [1_700_000_000.0 + 300.0 * k for k in range(288)]
    mod_tide = [1.15 * math.cos(2.0 * math.pi * k / 149.0) for k in range(288)]

    for empty_feed in (None, [], [(times[0], float("nan"))]):
        res = score_paired_series(times, mod_tide, empty_feed, incumbent_score=0.134)
        assert res["n_pairs"] == 0
        assert res["score"] is None
        assert res["rmse"] is None
        assert res["centered_rmse"] is None
        assert res["signed_corr"] is None
        assert res["verdict"] is None

    station_rows = {
        "station_a": score_paired_series(times, mod_tide, []),
        "station_b": score_paired_series(times, mod_tide, None),
    }
    med, count = median_station_score(station_rows)
    assert count == 0
    assert med is None


def test_deliberately_reversed_current_series_scores_minus_one_and_red() -> None:
    times = [1_700_000_000.0 + 300.0 * k for k in range(288)]
    obs_flow = [4300.0 + 8500.0 * math.sin(2.0 * math.pi * k / 149.0) for k in range(288)]
    reversed_mod_flow = [4300.0 - 8500.0 * math.sin(2.0 * math.pi * k / 149.0) for k in range(288)]
    obs_pts = list(zip(times, obs_flow))

    assert signed_pearson_r(reversed_mod_flow, obs_flow) == pytest.approx(-1.0, abs=1e-12)

    res = score_paired_series(
        times,
        reversed_mod_flow,
        obs_pts,
        metric="rmse",
        incumbent_score=20000.0,  # even if RMSE beats a huge baseline, reversed flow MUST fail!
        require_positive_corr=True,
    )
    assert res["n_pairs"] == 288
    assert res["signed_corr"] == pytest.approx(-1.0, abs=1e-4)
    assert res["verdict"] == "RED"


def test_aligned_series_earns_positive_correlation_and_honest_verdict() -> None:
    times = [1_700_000_000.0 + 300.0 * k for k in range(288)]
    obs = [1.2 * math.cos(2.0 * math.pi * k / 149.0) for k in range(288)]
    mod_better = [1.18 * math.cos(2.0 * math.pi * k / 149.0 - 0.04) for k in range(288)]
    mod_close = [1.05 * math.cos(2.0 * math.pi * k / 149.0 - 0.16) for k in range(288)]
    obs_pts = list(zip(times, obs))

    r_green = score_paired_series(times, mod_better, obs_pts, incumbent_score=0.15, require_positive_corr=True)
    assert r_green["n_pairs"] == 288
    assert r_green["signed_corr"] is not None and r_green["signed_corr"] > 0.99
    assert r_green["verdict"] == "GREEN"

    # Seattle-vs-tide-table style case: model is close (within 10% or slightly above) -> AMBER/RED, never falsely GREEN
    r_behind = score_paired_series(times, mod_close, obs_pts, incumbent_score=0.145, close_rel_margin=0.25)
    assert r_behind["score"] is not None and r_behind["score"] > 0.145
    assert r_behind["verdict"] == "AMBER"
