"""Operations topology, strict observed support, and continuous water accounting."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[2] / 'tools/validation/runoff_closure'


def load(name):
    spec = importlib.util.spec_from_file_location('test_closure_' + name, HERE / (name + '.py'))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


ledger = load('ledger')
runner = load('run')


def measured(value, start=0, end=3600):
    return {'value': value, 'unit': 'm3', 'status': 'observed', 'source': 'synthetic test meter',
            'start': start, 'end': end, 'complete': True}


def complete_period():
    result = {'start': 0, 'end': 3600, 'transfers': {name: measured(0.) for name in ledger.EDGES},
        'storage': {node: {end: {'value': 0., 'unit': 'm3', 'status': 'observed',
            'source': 'synthetic storage', 'time': t} for end, t in [('initial', 0), ('final', 3600)]}
            for node in ledger.NODES}}
    result['transfers']['main36_total_meter']['meter_scope'] = 'upstream_of_resort_branch'
    result['transfers']['main36_net_irrigation_delivery']['meter_scope'] = 'net_delivery_after_resort_branch'
    return result


def test_main_parent_and_resort_branch_are_not_counted_as_two_reservoir_withdrawals():
    p = complete_period()
    for name, value in {'catchment_inflow': 100., 'main36_total_meter': 100.,
        'main36_net_irrigation_delivery': 80., 'resort_branch_withdrawal': 20.,
        'resort_fishfarm_return': 20., 'gauge_outflow': 20.}.items():
        p['transfers'][name]['value'] = value
    for nodes in [['reservoir'], ['main36'], ['creek'], ledger.NODES]:
        assert ledger.budget(p, nodes)['residual_m3'] == 0
    all_nodes = ledger.budget(p, ledger.NODES)
    assert 'resort_branch_withdrawal' in all_nodes['internally_canceled_transfers']
    assert 'main36_total_meter' not in all_nodes['known_terms']


def test_unknown_internal_transfer_cancels_but_missing_external_flux_does_not():
    p = complete_period()
    del p['transfers']['weir']
    assert ledger.budget(p, ledger.NODES)['residual_m3'] == 0
    assert ledger.budget(p, ['reservoir'])['residual_m3'] is None
    del p['transfers']['pardee_import']
    result = ledger.budget(p, ledger.NODES)
    assert result['residual_m3'] is None
    assert result['unknown_terms']['pardee_import']['coefficient'] == 1


def test_total_weir_and_complete_constituents_are_alternatives_not_addends():
    components = {name: measured(2.) for name in ['generator1', 'generator2', 'generator3', 'generator4', 'cone_valve']}
    assert ledger.resolve_weir(measured(12.), components, 0, 3600)['value'] == 12.
    assert ledger.resolve_weir(None, components, 0, 3600)['value'] == 10.
    del components['generator2']
    assert ledger.resolve_weir(None, components, 0, 3600)['status'] == 'missing'


def test_incomplete_flux_flags_different_storage_endpoint_and_ambiguous_meter_stay_unknown():
    p = complete_period()
    p['transfers']['lake_evaporation']['complete'] = False
    p['transfers']['pardee_import']['qualifier'] = 'estimated'
    p['storage']['reservoir']['initial']['time'] = -86400
    del p['transfers']['main36_total_meter']['meter_scope']
    result = ledger.budget(p, ['reservoir'])
    assert result['residual_m3'] is None
    assert set(result['unknown_terms']) == {'lake_evaporation', 'pardee_import', 'reservoir_initial_storage', 'main36_total_meter'}


def test_signed_channel_exchange_and_storage_change_are_conservative():
    p = complete_period()
    p['transfers']['channel_exchange_loss']['value'] = -10.
    p['storage']['creek']['final']['value'] = 10.
    assert ledger.budget(p, ['creek'])['residual_m3'] == 0
    p['transfers']['gauge_outflow']['value'] = -2.
    with pytest.raises(ValueError, match='directed'):
        ledger.budget(p, ['creek'])


def test_unknown_transfer_cannot_be_silently_dropped():
    p = complete_period()
    p['transfers']['extra_loss'] = measured(1.)
    with pytest.raises(ValueError, match='unknown transfer'):
        ledger.budget(p, ledger.NODES)


def test_possible_emergency_kreth_export_is_unknown_not_winter_zero():
    p = complete_period()
    del p['transfers']['emergency_lake_to_kreth_export']
    for nodes in [['reservoir'], ledger.NODES]:
        result = ledger.budget(p, nodes)
        assert result['residual_m3'] is None
        assert result['unknown_terms']['emergency_lake_to_kreth_export']['coefficient'] == -1
    assert ledger.budget(p, ['creek'])['residual_m3'] == 0


def sample_windows():
    rain = [0.] * 12 + [30.] * 12 + [0.] * 30 + [10.] * 24 + [0.] * 18
    def window(start, end):
        return {'start': start * 3600, 'end': end * 3600, 'spin_start': 0,
                'rain_mm': rain[:end], 'pet_mm': [.1] * end}
    return [window(24, 48), window(72, 96)]


def sample_soils():
    return {'profiles': [{'weight': .8, 'depth_mm': 1000., 'theta_wilting': .1, 'theta_field_capacity': .3,
            'theta_saturation': .5, 'k_representative_mm_h': 5.}], 'unsupported_fraction': .2}


def test_continuous_budget_keeps_between_event_hours_and_carries_state_without_reset():
    windows = sample_windows()
    plan = {'area_km2': 10., 'routing_lag_hours': 2., 'curve_number': 77., 'daily_recession_k': .95}
    c = runner.continuous(windows, sample_soils(), plan, 1.)
    assert c['budgets']['continuous_return_zero_spin']['start'] == 0
    assert c['budgets']['continuous_return_first_origin']['start'] == 24 * 3600
    assert c['end'] == 96 * 3600
    assert len(c['predictions']['continuous_return_first_origin'][1]) == 72
    for budget in c['budgets'].values():
        assert abs(budget['residual_mm']) < 1e-10
        assert budget['groundwater']['residual_mm'] == pytest.approx(0., abs=1e-10)
    full = {**windows[-1], 'start': 24 * 3600}
    other = runner.continuous([full], sample_soils(), plan, 1.)
    for name in c['predictions']:
        np.testing.assert_array_equal(c['predictions'][name][1], other['predictions'][name][1])


def test_inconsistent_overlap_and_missing_forcing_are_rejected():
    windows = sample_windows()
    windows[1]['rain_mm'][30] = 3.
    with pytest.raises(ValueError, match='inconsistent overlapping'):
        runner.stitch(windows)
    windows = sample_windows()
    windows[1]['rain_mm'][70] = np.nan
    with pytest.raises(ValueError, match='invalid or incomplete'):
        runner.stitch(windows)


def test_daily_scores_require_all_twenty_four_matched_hours():
    gauge = {t * 3600: 1. for t in range(48)}
    predictions = {'a': [2.] * 48, 'b': [1.] * 48}
    del gauge[5 * 3600]
    result = runner.daily_scores(gauge, predictions, 0, 48 * 3600, 0)
    assert result['matched_days'] == 1 and result['matched_day_starts'] == [86400]
    assert result['observed_covered_volume_m3'] == 86400.
    assert result['models']['a']['covered_volume_m3'] == 172800.
    predictions['b'][25] = None
    assert runner.daily_scores(gauge, predictions, 0, 48 * 3600, 0)['matched_days'] == 0


def test_baseline_never_reads_target_or_future_flow():
    gauge = {t * 3600: 2. for t in range(48)}
    before = runner.initial_baseline(gauge, 24 * 3600)
    for t in range(24, 48):
        gauge[t * 3600] = 1000.
    assert runner.initial_baseline(gauge, 24 * 3600) == before
