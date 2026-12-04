"""Signed boundary and missing-support regressions for the bypass experiment."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[2] / 'tools/validation/river_operations/bypass.py'
spec = importlib.util.spec_from_file_location('test_bypass_module', PATH)
bypass = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bypass)


def series(values, times=(0, 900, 1800)):
    return bypass.ledger.Series(np.array(times), np.array(values), 1350)


def boundaries():
    return {name: series([q] * 3) for name, q in zip(bypass.NAMES, [10, 3, 2, 20, 4, 25], strict=True)}


def row(value, minute='00', flag=' '):
    return {'stationId': 'RCS', 'SENSOR_NUM': 20, 'units': 'CFS', 'durCode': 'E',
            'date': '2026-04-08 00:' + minute, 'value': value, 'dataFlag': flag}


def test_signed_expanded_boundary_and_verona_cancel():
    extra = {'CDR': series([4] * 3), 'RCS': series([-2] * 3), 'FWB': series([1] * 3)}
    result = bypass.compare(boundaries(), extra, {'CDR': 1, 'RCS': -1, 'FWB': -1}, 0, 1800)
    assert result['original_mean_residual_m3s'] == {'wilkins_verona': -5, 'verona_freeport': -1, 'wilkins_freeport': -6}
    assert result['changed_mean_residual_m3s'] == {'wilkins_verona': 0, 'verona_freeport': -1, 'wilkins_freeport': -1}
    assert result['internal_boundary_cancellation_error_m3'] == 0
    # Reverse RidgeCut inflow is retained, not clipped away.
    assert result['boundary_volume_covered_m3']['RCS'] == -3600


def test_shared_mask_prevents_false_improvement_from_missing_interval():
    baseline = boundaries()
    baseline['11425500'] = series([20, 30, 60])
    extra = {'CDR': series([0, 0, np.nan])}
    result = bypass.compare(baseline, extra, {'CDR': 1}, 0, 1800)
    assert result['covered_hours'] == .25
    assert result['original_mean_residual_m3s'] == result['changed_mean_residual_m3s']
    assert result['original_mean_residual_m3s']['wilkins_verona'] == -10


def test_all_case_support_is_identical_and_never_bridges_gap():
    extra = {'CDR': series([3, 3, 3]), 'RCS': series([1, 1], times=(0, 1800))}
    result = bypass.compare(boundaries(), extra, {'CDR': 1}, 0, 1800, support_extra=['RCS'])
    assert result['covered_hours'] == 0
    assert result['changed_residual_m3'] == dict.fromkeys(('wilkins_verona', 'verona_freeport', 'wilkins_freeport'))


def test_empty_or_below_rating_flow_is_unknown_not_zero():
    start = bypass.epoch('2026-04-08T08:00:00Z')
    flow, quality = bypass.source_series([row(-9998), row(-9999, '15')], 'cdec', 'RCS', start, start + 1800)
    assert np.isnan(flow.values).all()
    assert quality['finite_rows'] == 0
    empty, _ = bypass.source_series([], 'cdec', 'RCS', 0, 1800)
    result = bypass.compare(boundaries(), {'RCS': empty}, {'RCS': -1}, 0, 1800)
    assert result['status'] == 'no_common_coverage'


def test_cdec_pst_clock_negative_flow_and_quality():
    start = bypass.epoch('2026-04-08T08:00:00Z')
    flow, quality = bypass.source_series([row(-25), row(0, '15'), row(10, '30', 'E')],
                                         'cdec', 'RCS', start, start + 1800)
    np.testing.assert_array_equal(flow.times, start + np.array([0, 900, 1800]))
    np.testing.assert_allclose(flow.values[:2], [-25 * bypass.CFS, 0])
    assert np.isnan(flow.values[2]) and quality['signed_negative_rows'] == 1


def test_duplicate_conflict_retains_invalid_knot_and_wrong_unit_rejects():
    start = bypass.epoch('2026-04-08T08:00:00Z')
    flow, quality = bypass.source_series([row(1), row(2), row(3, '15')], 'cdec', 'RCS', start, start + 1800)
    assert np.isnan(flow.values[0]) and quality['conflicting_duplicate_times'] == 1
    with pytest.raises(ValueError, match='CFS'):
        bypass.source_series([{**row(1), 'units': 'FEET'}], 'cdec', 'RCS', start, start + 1800)


def test_usgs_estimated_and_multiple_sensor_records_cannot_enter():
    r = {'monitoring_location_id': 'USGS-11390500', 'parameter_code': '00060',
         'statistic_id': '00011', 'unit_of_measure': 'ft^3/s', 'time_series_id': 'x',
         'time': '2026-04-08T08:00:00Z', 'value': '100', 'qualifier': ['ESTIMATED'],
         'approval_status': 'Provisional'}
    start = bypass.epoch(r['time'])
    flow, quality = bypass.source_series([r], 'usgs', '11390500', start, start + 1800)
    assert np.isnan(flow.values).all() and quality['invalid_rows'] == 1
    with pytest.raises(ValueError, match='Multiple USGS'):
        bypass.source_series([r, {**r, 'time_series_id': 'y'}], 'usgs', '11390500', start, start + 1800)
