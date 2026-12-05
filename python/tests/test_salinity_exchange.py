"""Scoring must not benefit from missing candidate/observation support."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[2] / "tools/validation/salinity_exchange/score.py"
spec = importlib.util.spec_from_file_location("salinity_exchange_score", PATH)
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def test_common_daily_support_and_zero_observation_relative_error():
    t = np.arange(1, 193)*900
    observed = np.full((192, 2), 10.)
    observed[:, 1] = 0.
    observed[0, 0] = -1  # invalid measured EC
    a, b = observed.copy(), observed.copy()
    a[:, 0] = 14.
    b[:, 0] = 6.
    b[1, 0] = np.nan  # both candidates must lose exactly this sample
    # Below minimum for day two station 0, without hiding that window/station.
    observed[96:145, 0] = np.nan
    result, mask = score.score_event(t, observed, {"a": a, "b": b}, ["river", "fresh"], 0, 172800)
    assert mask[:, 0].sum() == 94 + 47
    assert not mask[:2, 0].any()
    river = result["stations"]["river"]
    assert river["days"][0]["accepted"]
    assert not river["days"][1]["accepted"]
    assert river["days"][1]["common_samples"] == 47
    assert river["days"][0]["branches"]["a"]["absolute_error"] == 4.
    assert river["days"][0]["branches"]["b"]["absolute_error"] == 4.
    assert result["summary"]["a"]["daily_mean"]["n"] == 3
    assert result["summary"]["a"]["daily_relative_n"] == 1
    assert result["stations"]["fresh"]["days"][0]["branches"]["a"]["relative_absolute_error"] is None


def test_combined_ledger_keeps_own_sources_and_assimilation_separate():
    # Channel gains4, land gains9. Exterior net5, own3 and analysis5 close13.
    check = dict(mass_start=100., mass_end=104., **{"in": 25., "out": 26.}, assimilated=5.,
        unaccounted=0., land_salt_held_start=50., land_salt_held_end=59.,
        land_salt_taken=16., land_salt_returned=10., land_salt_added=3.,
        land_salt_unaccounted=0., land_network_taken=16., land_network_returned=10.,
        external_in_excluding_land=15., external_out_excluding_land=10., combined_unaccounted=0.)
    result = score.residuals(check)
    assert all(row["relative_absolute_residual"] == 0 for row in result.values())
    check["combined_unaccounted"] = 5.
    with pytest.raises(ValueError, match="raw ledger"):
        score.residuals(check)


def test_old_mode_parity_requires_final_inventory_not_just_station_samples():
    a = dict(samples=np.array([[1.]]), land_s=np.array([5.]), state_c=np.array([1.]))
    b = {key: values.copy() for key, values in a.items()}
    b["land_s"][0] += .125
    result = score.exact_parity(a, b)
    assert result["samples"]["exact"]
    assert not result["land_s"]["exact"]
    assert result["land_s"]["max_absolute_difference"] == .125
