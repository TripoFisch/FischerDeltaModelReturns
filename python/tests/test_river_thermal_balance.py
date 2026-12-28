"""Conservation at confluences and station information at the forecast cutoff."""
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.river_routing import heat
from fdmr_plugins.river_routing.model import Element, FlowField


def weather(shape):
    return {k: np.full(shape, v) for k, v in (
        ("air_temperature", 15.), ("dew_point", 12.), ("wind_speed", 2.), ("sunlight", 100.)
    )}


@pytest.mark.parametrize("step", [60, 900, 1800])
def test_heat_flux_at_each_junction_is_counted_once(monkeypatch, step):
    monkeypatch.setattr(heat, "net_flux", lambda *args: 0.)
    n = 20
    ones = np.ones((n, 3))
    # At the first confluence, 50 upstream + 40 warm + 10 cool. The
    # second receives another 25. Compare total change with open faces.
    q = ones * [50, 100, 125]
    area = 100 * ones
    initial = np.array([11., 12., 13.])
    side = [(e, np.full(n, v), np.full(n, t))
            for e, v, t in [(1, 40., 20.), (1, 10., 8.), (2, 25., 7.)]]
    args = ([1000.] * 3, q / area, 2 * ones, q, area, step, np.full(n, 10.),
            initial, weather(ones.shape))
    actual = heat.run(*args, side)
    assert np.array_equal(actual, heat.run(*args, side[::-1]))
    assert np.all((actual >= 7.) & (actual <= 20.))
    assert np.array_equal(q, ones * [50, 100, 125])
    if step == 60:
        net_in = 50 * 10 + 40 * 20 + 10 * 8 + 25 * 7 - 125 * actual[:-1, -1]
        np.testing.assert_allclose(np.diff(actual.sum(axis=1)) * 100000, net_in * step, atol=1e-8)


def test_dominant_side_inflow_keeps_mixed_temperature_bounded(monkeypatch):
    monkeypatch.setattr(heat, "net_flux", lambda *args: 0.)
    flow = np.ones((3, 1), dtype=int)
    actual = heat.run([1000], flow, flow, flow * 100, flow * 100, 900,
                      np.full(3, 10.), [12.], weather(flow.shape),
                      [(0, np.full(3, 350.), np.full(3, 18.))])
    assert actual[1, 0] == pytest.approx(18 - 6 * (1 - 3.15 / 4) ** 4)
    assert np.all((actual >= 12) & (actual <= 18))


def test_thermometer_does_not_move_a_matching_linear_gradient():
    x = np.array([100., 600., 1700., 3000.])
    times = np.arange(6) * 900
    field = 10 + 0.001 * x + 0.0001 * times[:, None]
    m = 10.8 + 0.0001 * times
    np.testing.assert_allclose(heat.correct(field, x, times, [(800., m)]), field)
    assert np.array_equal(heat.correct(field, x, times, []), field)


def calculated(stations):
    n = 10
    one = np.ones((n, 3))
    field = FlowField([Element(i*1000, (i+1)*1000) for i in range(3)], 0, 900,
                      50*one, 100*one, 0.5*one)
    sections = [SimpleNamespace(width=lambda q: np.full_like(q, 50.))] * 3
    return heat.reach_temperature(field, sections, 900, np.full(n, 12.),
                                  weather(one.shape), [], stations,
                                  [str(x) for x, _ in stations], np.arange(n)*900, 5)


def test_held_out_station_is_absent_from_initial_state_and_correction():
    m = np.array([17., 16., 15.] + [np.nan] * 7)
    other = (500., np.arange(10) + 9.)
    _, checks = calculated([other, (1500., m)])
    single, _ = calculated([other])
    err = m[:3] - single[:3, 1]
    assert checks[1]["left_out_mean"] == round(float(err.mean()), 2)
    assert checks[1]["left_out_rms"] == round(float(np.mean(err**2)**0.5), 2)


def test_reach_correction_ignores_post_issue_observations():
    ok = np.array([11., 12., 13.] + [np.nan] * 7)
    spoiled = ok.copy()
    spoiled[6:] = 70.
    reference, checks = calculated([(1500., ok)])
    trial, new = calculated([(1500., spoiled)])
    assert checks == new and np.array_equal(reference, trial)
    assert spoiled[-1] == 70.
