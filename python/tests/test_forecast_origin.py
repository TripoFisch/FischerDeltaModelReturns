"""Causal paired forecasts on expanded own water, including flooded exchange."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.transport import Basin, Network, Transport
from fdmr_plugins.transport.state import State
from fdmr_runner.assimilation import settings

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/forecast_origin.py"
SPEC = importlib.util.spec_from_file_location("forecast_origin", PATH)
experiment = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(experiment)


def case():
    dt, last, issue = 900, 288, 192
    net = Network(3, [0, 1], [1, 2], [1000., 1000.], [0., 0.], pools=1,
                  openings=[(0, 1)], boundary_nodes=[2], cell_length=500.,
                  basins=[Basin(1, [], [], [0], [1])])
    t = np.arange(last + 1) * dt
    vol = np.full((last + 1, 2), 100_000.)
    pv = (1000. + .2 * t)[:, None]
    bv = (1000. + .1 * t)[:, None]
    flow = np.broadcast_to(np.array([[1., 1.], [.7, .7]]), (last + 1, 2, 2)).copy()
    water = State(0, dt, flow, vol, pv, np.full((last + 1, 1), .2),
                  np.ones((last + 1, 1)), [bv], [np.full((last + 1, 1), .1)])
    grid = qd.Grid(net, [101, 102, 103], [("river", "creek", 102), 10], ["pool"], ["river"],
                   np.array([0]), np.array([False]), [], np.array([1000., 1000.]) / .3048, 0, dt)
    src = qd.Sources({"river": np.full(last + 1, 120.)}, {}, [])
    initial = Transport(net, vol[0], pv[0], 200., basin_volume=[bv[0]])
    initial.cb[0][:] = 50.
    obs = np.full((last + 1, 1), 250.)
    verification = np.full((last + 1, 2), 260.)
    given, held = [("given", 0, 500.)], [("held", 1, 500.)]
    return water, src, grid, initial, obs, verification, given, held, issue * dt, last


def test_expanded_pair_is_causal_and_accounts_for_the_analysis_mass():
    water, src, grid, initial, obs, verification, given, held, origin, last = case()
    config = settings({"assimilation": {"base": 100.}})
    before = experiment.state_digest(initial)
    result = experiment.paired(water, src, grid, 0, last, initial, origin, config,
                               given, held, obs, verification)
    assert experiment.state_digest(initial) == before
    assert result["pairing"]["identical_before_analysis"]
    assert result["analysis"][0]["used"] == 1
    check = result["analysis_mass_check"]
    free_check = result["free_mass_check"]
    for item, first in ((free_check, 0), (check, result["pairing"]["branch_record"])):
        assert item["units"] == "uS/cm*m3"
        assert item["quantity"] == "EC * water volume"
        assert item["interval"]["begin_record"] == first
        assert item["interval"]["end_record"] == last
        assert item["interval"]["begin_time"] == grid.t0 + first * grid.dt
        assert item["interval"]["end_time"] == grid.t0 + last * grid.dt
    assert check["interval"]["begin_time"] > free_check["interval"]["begin_time"]
    assert check["assimilated"] > 0
    assert check["assimilated"] == pytest.approx(sum(a["salt_added"] for a in result["analysis"]))
    assert abs(check["unaccounted"]) < 1e-7 * check["mass_end"]
    assert result["held_out_by_station"]["held"]["days"] == 1
    assert result["rows"][0]["available_hours"] == 24
    # Future analysis readings and every withheld verification value cannot affect the forecast.
    obs[origin // grid.dt + 1:] = 1e9
    verification[:, 1] *= 2
    changed = experiment.paired(water, src, grid, 0, last, initial, origin, config,
                                given, held, obs, verification)
    assert changed["prediction_sha256"] == result["prediction_sha256"]
    assert changed["analysis"] == result["analysis"]
    assert changed["held_out_by_station"] != result["held_out_by_station"]


def test_pair_refuses_a_solver_window_without_the_full_analysis_history():
    water, src, grid, initial, obs, verification, given, held, origin, last = case()
    with pytest.raises(ValueError, match="analysis window"):
        experiment.paired(water, src, grid, 100, last, initial, origin, settings({}),
                          given, held, obs, verification)


def test_no_analysis_readings_reproduce_the_entire_free_final_state():
    water, src, grid, initial, obs, verification, given, held, origin, last = case()
    obs[:] = np.nan
    result = experiment.paired(water, src, grid, 0, last, initial, origin, settings({}),
                               given, held, obs, verification)
    assert result["analysis"][0]["used"] == 0
    assert result["prediction_sha256"]["free"] == result["prediction_sha256"]["assimilated"]
    assert result["pairing"]["free_final_state_sha256"] == result["pairing"]["analysis_final_state_sha256"]


def test_partial_lead_day_stays_partial_in_the_aggregate_score():
    water, src, grid, initial, obs, verification, given, held, origin, last = case()
    result = experiment.paired(water, src, grid, 0, last - 16, initial, origin, settings({}),
                               given, held, obs, verification)
    assert result["held_out_by_day"][0]["available_hours"] == 20
    assert result["held_out_by_day"][0]["full_day"] is False


@pytest.mark.parametrize("inflow,outflow,expected", [(2., 3., .2), (0., 0., None)])
def test_budget_normalizes_by_actual_throughput_or_marks_zero_undefined(inflow, outflow, expected):
    raw = {"mass_start": 1000., "mass_end": 1001. + inflow - outflow,
           "in": inflow, "out": outflow, "unaccounted": 1.}
    check = experiment.budget(raw, t0=1000, dt=300, first=2, last=7)
    assert check["unaccounted_over_throughput"] == expected
    assert check["units"] == "uS/cm*m3"
    assert check["normalized_residual_units"] == "1"
    assert check["interval"]["begin_time"] == 1600
    assert check["interval"]["end_time"] == 3100
    assert check["interval"]["time_units"] == "unix_seconds_utc"
    assert {key: check[key] for key in raw} == raw


def test_explicit_window_uses_the_requested_event_and_exact_water_records():
    day = 86400
    t0 = experiment.utc_stamp("2026-08-03T08:00:00Z")
    origin = experiment.utc_stamp("2026-09-03T08:00:00Z")
    first, steps = experiment.own_window(t0, 300, 134 * 288 + 1, 21, origin,
                                        end=origin + 14 * day, warmup_days=7)
    assert t0 + first * 300 == origin - 7 * day
    assert t0 + (first + steps) * 300 == origin + 14 * day
    assert steps == 21 * 288


@pytest.mark.parametrize("origin_offset,end_offset,warmup", [(1, 0, 7), (0, 1, 7), (0, 0, .00001)])
def test_explicit_window_never_rounds_requested_times(origin_offset, end_offset, warmup):
    origin = 30 * 86400
    with pytest.raises(ValueError, match="exact water records"):
        experiment.own_window(0, 300, 100 * 288, 21, origin + origin_offset,
                               end=origin + 14 * 86400 + end_offset, warmup_days=warmup)


def test_default_window_retains_the_archives_final_solver_days():
    first, steps = experiment.own_window(0, 300, 100 * 288 + 1, 21, 86 * 86400)
    assert first == 79 * 288
    assert steps == 21 * 288
    with pytest.raises(ValueError, match="inside the archived run"):
        experiment.own_window(0, 300, 100 * 288 + 1, 21, 2 * 86400,
                               end=16 * 86400, warmup_days=7)


@pytest.mark.parametrize("text", ["2026-09-03T08:00:00", "2026-09-03T08:00:00-07:00",
                                  "2026-09-03T08:00:00.5Z"])
def test_explicit_time_requires_whole_seconds_and_utc(text):
    with pytest.raises(ValueError, match="UTC"):
        experiment.utc_stamp(text)


def test_coverage_retains_empty_stations_and_incomplete_days():
    _, _, grid, _, _, verification, given, held, origin, last = case()
    verification[:, 1] = np.nan
    end = last - 16
    result = experiment.observation_coverage(given + held, verification[:end + 1], grid,
                                              origin, end, 25)
    assert result["held"]["verification_finite"] == 0
    assert result["held"]["verification_samples"] == 80
    assert result["held"]["days"][0] == {"lead_day": 0, "available_samples": 80,
                                          "finite_samples": 0, "expected_full_day_samples": 96}
    assert result["given"]["analysis_window_finite"] == 100
