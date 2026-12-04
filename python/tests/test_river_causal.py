"""Independent conservation, support and withheld-target checks for the harness."""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[2] / 'tools/validation/river_causal'
spec = importlib.util.spec_from_file_location('test_river_causal_run', HERE / 'run.py')
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
m = run.model


def series(times, values):
    return SimpleNamespace(times=np.asarray(times, float), values=np.asarray(values, float), max_gap_s=1.5)


def test_exact_linear_inflow_solution_and_independent_volume_conservation():
    t = np.arange(101, dtype=float)
    k = 3.
    out, detail = m.reservoir(t, 1 + 2*t, k, discard_time_constants=0)
    exact = 1 + 2*t - 2*k + 2*k*np.exp(-t/k)
    np.testing.assert_allclose(out, exact, atol=1e-12)
    vin = detail['input_volume_over_valid_intervals_m3']
    vout = detail['exact_output_volume_over_valid_intervals_m3']
    ds = detail['storage_change_over_valid_intervals_m3']
    assert vin - vout == pytest.approx(ds, abs=1e-10)
    assert detail['max_interval_conservation_error_m3'] < 1e-10


def test_coupled_repeated_k_cascade_closes_interfaces_and_matches_analytic_solution():
    t = np.arange(101, dtype=float)
    k = 3.
    q, detail = m.cascade(t, np.column_stack((1 + 2*t, np.zeros(len(t)))),
                          [k, k], discard_time_constants=0)
    first = 1 + 2*t - 2*k + 2*k*np.exp(-t/k)
    second = 1 + 2*(t - 2*k + (t + 2*k)*np.exp(-t/k))
    np.testing.assert_allclose(q[:, 0], first, atol=1e-11)
    np.testing.assert_allclose(q[:, 1], second, atol=1e-11)
    assert detail['stage_input_volume_m3'][1] == detail['stage_output_volume_m3'][0]
    assert max(detail['stage_max_interval_conservation_error_m3']) < 1e-10
    assert detail['max_exterior_interval_conservation_error_m3'] < 1e-10
    # The formerly nonconservative endpoint handoff fails this short exact example.
    _, short = m.cascade(t[:4], np.column_stack((1 + 2*t[:4], np.zeros(4))),
                        [k, k], discard_time_constants=0)
    assert short['stage_input_volume_m3'][1] == pytest.approx(5.378170058914038)


def test_cascade_lateral_inputs_and_whole_chain_storage_close_together():
    t = np.arange(100, dtype=float)
    incoming = np.column_stack((1 + .1*t, 2 + .05*t, np.zeros(len(t)), 3 + .2*t))
    _, detail = m.cascade(t, incoming, [2., 4., 3., 5.], discard_time_constants=0)
    external = float(np.sum(.5 * (incoming[:-1] + incoming[1:])))
    out = detail['stage_output_volume_m3'][-1]
    ds = sum(detail['stage_storage_change_m3'])
    assert external - out == pytest.approx(ds, abs=1e-9)


def test_no_future_input_affects_earlier_reservoir_or_translation():
    t = np.arange(101, dtype=float)
    original = np.sin(t / 10) + 2
    changed = original.copy()
    changed[t > 50] = 1000
    q1, _ = m.reservoir(t, original, 3.)
    q2, _ = m.reservoir(t, changed, 3.)
    np.testing.assert_equal(q1[t <= 50], q2[t <= 50])
    a = m.translation(t, {'source': series(t, original)}, {'source': 2.2})
    b = m.translation(t, {'source': series(t, changed)}, {'source': 2.2})
    np.testing.assert_equal(a[t <= 50], b[t <= 50])


def test_gaps_restart_and_discard_declared_state_memory():
    t = np.arange(30, dtype=float)
    incoming = np.full(30, 4.)
    incoming[12] = np.nan
    out, detail = m.reservoir(t, incoming, 1.)
    assert np.isnan(out[:5]).all()
    assert np.isfinite(out[5:12]).all()
    assert np.isnan(out[12:18]).all()
    assert out[18] == 4 and detail['contiguous_blocks'] == 2
    # An omitted timestamp is also a gap, even when all remaining inputs are finite.
    use = t != 12
    sparse, detail = m.reservoir(t[use], np.full(use.sum(), 4.), 1.)
    assert np.isnan(sparse[(t[use] >= 13) & (t[use] < 18)]).all()
    assert detail['contiguous_blocks'] == 2


def test_area_derivative_integral_and_fixed_subdivision_additivity():
    a = {'area_a': 2., 'area_b': .5}
    b = {'area_a': 6., 'area_b': .5}
    # At Q=4, derivatives are0.5 and1.5m2/(m3/s); mean1 across100m.
    assert m.storage_time(100, a, b, 4) == 100
    assert (m.storage_time(100, a, b, 4, 0, .3)
            + m.storage_time(100, a, b, 4, .3, 1)) == pytest.approx(100)
    with pytest.raises(ValueError):
        m.storage_time(100, a, b, 0)


def setup_network():
    t = np.arange(1000, dtype=float)
    vals = {'11390500': 10., 'feather_below_yuba': 3., 'bear': 2., 'american': 4.,
            '11425500': 20., '11447650': 30.}
    sources = {n: series(t, np.full(len(t), v)) for n, v in vals.items()}
    zero = {'verona': {n: 0. for n in ('11390500', 'feather_below_yuba', 'bear')},
            'freeport': {n: 0. for n in ('11390500', 'feather_below_yuba', 'bear', 'american')},
            'freeport_local': {'11425500': 0., 'american': 0.}}
    pars = {'storage_segment_k_s': dict.fromkeys(('wilkins_feather', 'feather_verona', 'verona_american', 'american_freeport'), 2.),
            'tributary_lag_s': dict.fromkeys(('feather_below_yuba', 'bear', 'american'), 0.),
            'existing_delay_s': zero, 'translation_delay_s': zero}
    return t, sources, vals, pars


def test_network_composition_and_target_observation_withholding():
    t, sources, means, pars = setup_network()
    before, _ = m.predict(t, sources, means, pars)
    assert before['verona']['upstream_storage_absolute'][-1] == pytest.approx(15.)
    assert before['freeport']['upstream_storage_absolute'][-1] == pytest.approx(19.)
    assert before['freeport']['existing_zero_transit_anchored'][-1] == 30.
    sources['11425500'].values[t >= 100] = 9999
    sources['11447650'].values[t >= 100] = -9999
    after, _ = m.predict(t, sources, means, pars)
    for target in before:
        for candidate in before[target]:
            np.testing.assert_equal(before[target][candidate], after[target][candidate])
    local, _ = m.predict(t, sources, means, pars, local=True)
    assert local['freeport_local']['upstream_storage_absolute'][-1] == pytest.approx(10003.)


def test_new_geometry_parameters_do_not_use_downstream_reference_discharge():
    fit = {'area_a': 2., 'area_b': .5, 'measured_flow_min_m3s': 1., 'measured_flow_max_m3s': 1000.}
    fits = dict.fromkeys(run.STATIONS, fit)
    tribs = dict.fromkeys(('gridley_historical', 'bear', 'american'), fit)
    _, _, means, pars = setup_network()
    positions = dict(zip(run.STATIONS, (292943.6, 356388.1, 409243.1), strict=True))
    first = run.parameters(fits, positions, means, tribs, pars['existing_delay_s'])
    changed = means | {'11425500': 999., '11447650': 999.}
    second = run.parameters(fits, positions, changed, tribs, pars['existing_delay_s'])
    assert first == second


def test_matching_never_rewards_selective_missing_predictions():
    t = np.arange(8, dtype=float) * 900
    obs = np.arange(8, dtype=float)
    prediction = {'complete': obs + 1, 'gapped': obs.copy()}
    prediction['gapped'][3] = np.nan
    report = m.matched_metrics(t, obs, prediction, 0, 7200, 0, run.base.old.metrics)
    assert report['common_samples'] == 7
    assert report['candidate_available_samples'] == {'complete': 8, 'gapped': 7}
    assert {row['pairs'] for row in report['scores'].values()} == {7}
    assert report['common_covered_hours'] == 1.25
    assert report['scores']['complete']['observed_peak_status'] == 'gapped_window'
    assert report['scores']['complete']['peak_error_hours'] is None


def test_empty_storage_support_is_reported_without_fabricating_a_score():
    t = np.arange(8, dtype=float) * 900
    report = m.matched_metrics(t, np.ones(8), {'empty': np.full(8, np.nan)},
                               0, 7200, 1, run.base.old.metrics)
    assert report['common_samples'] == 0
    assert report['scores']['empty'] == {'pairs': 0}


def test_half_step_quadrature_never_uses_inputs_after_exposed_output_time():
    t, sources, means, pars = setup_network()
    fine = np.arange(0, t[-1], .5)
    a, _ = m.predict(fine, run.refine_forcing(sources, fine), means, pars)
    sources['11390500'].values[t > 100] = 100000
    b, _ = m.predict(fine, run.refine_forcing(sources, fine), means, pars)
    exposed = (fine <= 100) & (fine % 1 == 0)
    for target in a:
        np.testing.assert_equal(a[target]['upstream_storage_absolute'][exposed],
                                b[target]['upstream_storage_absolute'][exposed])


def test_fine_step_rejects_off_grid_native_knots_instead_of_looking_ahead():
    grid = np.arange(0, 3600, 450.)
    source = series([0, 800, 1800, 2700], [1, 2, 3, 4])
    with pytest.raises(ValueError, match='native knots aligned'):
        run.refine_forcing({'off_grid': source}, grid)
