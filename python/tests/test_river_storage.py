"""Storage accounting fixtures independent of the Sacramento event outcomes."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[2] / 'tools/validation/river_storage/model.py'
spec = importlib.util.spec_from_file_location('test_storage_model', PATH)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def series(values, times=(0, 900, 1800, 2700)):
    return m.ledger.Series(np.array(times), np.array(values), 1350.)


def flows():
    return {name: series([q] * 4) for name, q in zip(
        (*m.bypass.NAMES, 'CDR', 'RCS', 'FWB'), (10, 3, 2, 20, 4, 25, 4, -2, 1), strict=True)}


def stages(offsets=(0, 0, 0)):
    return {site: series(np.arange(4) * .1 + offset) for site, offset in zip(m.SITES, offsets, strict=True)}


def evaluate(hs, intervals=((0, 900), (900, 1800), (1800, 2700))):
    return m.analyze(intervals, flows(), hs, {'test_width': dict.fromkeys(m.SITES, 10.)},
                     dict.fromkeys(m.REACHES, 1000.))


def test_exact_rectangular_and_linear_product_storage():
    assert m.tangent_storage(1000, 20, 20, 1., 1.) == 20000
    # Integrate (2+4x)*(3+6x) on [0,1]:6+12+8=26, times100m.
    assert m.tangent_storage(100, 2, 6, 3., 9.) == 2600
    np.testing.assert_allclose(m.tangent_storage(100, 2, 6, [3, -3], [9, -9]), [2600, -2600])
    with pytest.raises(ValueError):
        m.tangent_storage(100, 0, 6, 3., 9.)


def test_constant_station_datum_offsets_cancel_without_absolute_interpolation():
    a, b = evaluate(stages()), evaluate(stages((-1.28 * .3048, -.9 * .3048, 100 * .3048)))
    for reach in (*m.REACHES, 'wilkins_freeport'):
        assert a['cases']['test_width']['storage_change_m3'][reach] == pytest.approx(
            b['cases']['test_width']['storage_change_m3'][reach], abs=1e-8)


def test_storage_consumes_net_inflow_and_adjacent_reaches_close():
    r = evaluate(stages())
    base, case = r['cases']['zero_storage'], r['cases']['test_width']
    assert case['storage_change_m3']['wilkins_freeport'] == pytest.approx(6000)
    for reach in (*m.REACHES, 'wilkins_freeport'):
        assert case['unresolved_residual_m3']['expanded'][reach] == pytest.approx(
            base['unresolved_residual_m3']['expanded'][reach] - case['storage_change_m3'][reach])
    assert abs(case['internal_boundary_cancellation_error_m3']) < 1e-8


def test_gaps_sum_only_covered_endpoints_and_all_cases_use_same_cohort():
    hs = {site: series([0, 1, 100, 102]) for site in m.SITES}
    r = evaluate(hs, ((0, 900), (1800, 2700)))
    assert r['covered_hours'] == .5 and r['continuous_blocks'] == 2
    assert r['covered_stage_changes_m'][m.SITES[0]]['signed_sum'] == 3
    assert r['cases']['test_width']['storage_change_m3']['wilkins_verona'] == 30000
    assert r['cases']['zero_storage']['unresolved_mean_m3s']['expanded']['wilkins_verona'] == 0
    assert r['covered_intervals_utc_seconds'] == [[0, 900], [1800, 2700]]


def test_invalid_internal_knot_and_sparse_endpoint_gap_cannot_bridge():
    hs = stages()
    hs[m.SITES[0]] = series([0, np.nan, .1, .2, .3], times=(0, 450, 900, 1800, 2700))
    r = evaluate(hs)
    assert r['covered_intervals_utc_seconds'] == [[900, 1800], [1800, 2700]]
    hs[m.SITES[0]] = series([0, .3], times=(0, 2700))
    assert evaluate(hs)['status'] == 'no_common_support'


def stage_row(value, minute='00', **overrides):
    return {'monitoring_location_id': 'USGS-11390500', 'parameter_code': '63160',
        'time_series_id': 'a', 'statistic_id': '00011', 'unit_of_measure': 'ft',
        'time': '2026-04-08T08:' + minute + ':00Z', 'value': value, 'qualifier': None,
        'approval_status': 'Provisional', **overrides}


def test_stage_sensor_clock_units_flags_and_conflicting_duplicates():
    start = m.bypass.epoch(stage_row(0)['time'])
    source = {'parameter_code': '63160', 'time_series_id': 'a'}
    rows = [stage_row('10'), stage_row('11', '15'), stage_row('12', '15'),
            stage_row('13', '30', qualifier=['ESTIMATED']), stage_row(None, '45')]
    s, q = m.stage_series(rows, '11390500', source, start, start + 2700)
    assert s.values[0] == 3.048 and np.isnan(s.values[1:]).all()
    assert q['conflicting_duplicate_times'] == 1 and q['invalid_rows'] == 2
    for changed in ({'unit_of_measure': 'm'}, {'time_series_id': 'b'}, {'parameter_code': '00065'}):
        with pytest.raises(ValueError, match='identity/units/statistic'):
            m.stage_series([stage_row(10, **changed)], '11390500', source, start, start + 2700)


def test_nonfinite_or_overlapping_prior_intervals_are_rejected():
    for intervals in (((0, 900), (450, 1800)), ((0, np.inf),)):
        with pytest.raises(ValueError, match='Ordered disjoint'):
            evaluate(stages(), intervals)
