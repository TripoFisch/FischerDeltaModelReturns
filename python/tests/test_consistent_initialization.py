"""Causal EC observation analysis on a conservative conductance state."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest
from fdmr_plugins.transport import Network, Transport
from fdmr_plugins.transport.assimilate import snapshot

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/consistent_initialization.py"
SPEC = importlib.util.spec_from_file_location("consistent_initialization", PATH)
consistent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(consistent)
K = consistent.K


def state(ec=500.):
    net = Network(2, [0], [1], [1000.], [0.], cell_length=500.)
    tr = Transport(net, [10000.], conc=float(K.to_kappa(ec)))
    return tr


def analysis(tr, readings, issue=1, window=1, point=250.):
    return consistent.ECAnalysis(tr.net, [("given", 0, point)], np.asarray(readings, dtype=float)[:, None],
        [issue], window, length=10000., ratio=.25, base=100., min_share=.5)


def test_observation_operator_interpolates_kappa_before_inverse():
    tr = state()
    tr.c = K.to_kappa([100., 25000.])
    expected = float(K.to_ec(tr.c.mean()))
    assert consistent.ec_at(tr, 0, 500.) == pytest.approx(expected)
    assert abs(expected - K.to_ec(tr.c).mean()) > 500.


def test_each_modeled_reading_is_inverse_converted_before_temporal_mean():
    tr = state(1000.)
    low = consistent.ec_at(tr, 0, 250.)
    high = float(K.to_ec(K.to_kappa(25000.)))
    a = analysis(tr, [low, high], issue=1, window=2)
    a(0, tr)
    tr.c[:] = K.to_kappa(25000.)
    tr.cn[:] = K.to_kappa(25000.)
    before = tr.c.copy()
    a(1, tr)
    np.testing.assert_array_equal(tr.c, before)
    assert a.log[0]["kappa_volume_added"] == 0.
    assert a.model[0][0] == low and a.model[1][0] == high
    assert abs(float(K.to_ec(np.mean(K.to_kappa([1000., 25000.])))) - (low + high) / 2) > 500.


def test_analysis_keeps_ec_base_and_gain_and_counts_actual_kappa_inventory():
    tr = state(500.)
    prior, prior_ec = K.inventory(tr), K.inventory(tr, K.to_ec)
    a = analysis(tr, [np.nan, 900.])
    a(1, tr)
    # Isolated gauge gain is1/(1+.25); base100 remains an EC quantity.
    expected_ec = 100. + (500. - 100.) * 2.**.8
    assert float(K.to_ec(tr.c[0])) == pytest.approx(expected_ec, abs=1e-7)
    assert tr.added == pytest.approx(K.inventory(tr) - prior)
    assert a.log[0]["kappa_volume_added"] == tr.added
    assert a.log[0]["ec_equivalent_volume_added"] == pytest.approx(K.inventory(tr, K.to_ec) - prior_ec)
    assert a.log[0]["ec_equivalent_volume_added"] != pytest.approx(tr.added, rel=.001)


def test_missing_and_future_observations_do_not_change_origin_state():
    tr = state()
    before = snapshot(tr)
    empty = analysis(tr, [np.nan, np.nan, 1e9])
    empty(1, tr)
    empty(2, tr)
    for field in ("c", "cn", "cp", "v", "vp"):
        np.testing.assert_array_equal(getattr(tr, field), getattr(before, field))
    assert tr.added == 0.
    for future in (0., 1e9):
        candidate = state()
        a = analysis(candidate, [np.nan, 900., future])
        a(1, candidate)
        a(2, candidate)
        if future == 0.:
            expected = candidate.c.copy()
        else:
            np.testing.assert_array_equal(candidate.c, expected)


def test_kappa_transfer_conserves_reordered_remeshed_cells_pools_and_ground():
    from fdmr_plugins.dsm2.shadow_transport import transfer
    from fdmr_plugins.transport import Basin
    from fdmr_plugins.transport.state import State
    from test_shadow_transport import RIVER, grid
    before = grid([1, 2, 3], [10, 20], [0, 1], [1, 2], [200, 200], ["a", "b"])
    warm = Transport(before.net, [20, 50], [3, 4])
    warm.c[:] = K.to_kappa([100., 20000., 500., 10000.])
    warm.cp[:] = K.to_kappa([500., 2500.])
    warm.cn[:] = K.to_kappa([800., 12000., 200.])
    basin = Basin(2, [0], [1], [0], [1])
    after = grid([2, 1, 3, ("river", "creek")], [20, RIVER, 10], [0, 3, 1], [2, 1, 0],
        [200, 200, 300], ["b", "a"], [basin])
    water = State(0, 300, np.zeros((1, 3, 2)), np.array([[50, 8, 40]]), np.array([[2, 6]]),
        np.empty((1, 0)), np.zeros((1, 1)), [np.array([[6, 0]])], [np.zeros((1, 2))])
    joins = consistent.river_joins(before, after)
    assert joins == {"creek": 1}
    new, check = transfer(before, warm, after, water, joins)
    for old_channel, new_channel in ((0, 2), (1, 0)):
        old_slice = slice(before.net.first[old_channel], before.net.last[old_channel] + 1)
        new_slice = slice(after.net.first[new_channel], after.net.last[new_channel] + 1)
        assert np.dot(new.c[new_slice], new.v[new_slice]) == pytest.approx(np.dot(warm.c[old_slice], warm.v[old_slice]))
    np.testing.assert_allclose(new.cp * new.vp, (warm.cp * warm.vp)[::-1])
    assert K.inventory(new) == pytest.approx(K.inventory(warm) + check["river_mass"] + check["ground_mass"])
    assert check["ground_mass"] == pytest.approx(float(K.to_kappa(800.)) * 6)
    assert abs(check["unaccounted"]) < 1e-7


def test_own_warmup_analysis_budget_is_causal_and_kappa_closed():
    from test_forecast_origin import case
    water, src, grid, initial, obs, _, given, held, origin, _last = case()
    initial = K.converted_state(initial)
    src = K.converted_sources(src)
    issue = int(origin // grid.dt)
    observations = np.full_like(obs, 250.)
    a = consistent.ECAnalysis(grid.net, given, observations, [issue], 100, base=100.)
    before, after, check = consistent.origin_pair(water, src, grid, initial, 0, issue, given + held, a)
    assert check["assimilated"] == pytest.approx(a.log[0]["kappa_volume_added"])
    assert after.mass() - before.mass() == pytest.approx(check["assimilated"])
    assert abs(check["unaccounted"]) < 1e-7 * check["mass_end"]
    changed = observations.copy()
    changed[issue + 1:] = 1e9
    other = consistent.ECAnalysis(grid.net, given, changed, [issue], 100, base=100.)
    _, end, _ = consistent.origin_pair(water, src, grid, initial, 0, issue, given + held, other)
    np.testing.assert_array_equal(end.c, after.c)
    assert other.log == a.log
