"""Boundary topology, covered-volume attribution and raw-source regressions."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[2] / 'tools/validation/river_budget_attribution'
spec = importlib.util.spec_from_file_location('test_attribution_run', HERE / 'run.py')
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
fetch = m.load_module('test_attribution_fetch', HERE / 'fetch.py')


def series(values, times=(0, 900, 1800, 2700)):
    return m.ledger.Series(np.array(times, float), np.array(values, float), 1350.)


def inputs():
    sources = {name: series([q]*4) for name, q in zip(m.bypass.NAMES, (10., 3., 2., 20., 4., 25.), strict=True)}
    extra = {name: series([q]*4) for name, q in {'CDR': 4., 'RCS': -2., 'FWB': 1., 'BSL': 5.}.items()}
    return sources, extra


def test_added_measured_boundary_is_exact_and_internal_verona_cancels():
    sources, extra = inputs()
    report = m.compare(sources, extra, 0, 2700)
    cases = report['all_cases_matched_to_bsl']
    assert report['bsl_volume_on_common_support_m3'] == 5*2700
    assert abs(report['attribution_identity_error_m3']) < 1e-9
    assert cases['sutter_upstream_boundary']['changed_mean_residual_m3s']['wilkins_verona'] == 5
    for row in cases.values():
        assert row['internal_boundary_cancellation_error_m3'] == 0
        assert row['changed_mean_residual_m3s']['verona_freeport'] == -1


def test_added_source_never_inferred_from_downstream_error():
    sources, extra = inputs()
    first = m.compare(sources, extra, 0, 2700)
    sources['11425500'] = series([200]*4)
    sources['11447650'] = series([200]*4)
    changed = m.compare(sources, extra, 0, 2700)
    assert first['bsl_volume_on_common_support_m3'] == changed['bsl_volume_on_common_support_m3']
    assert abs(changed['attribution_identity_error_m3']) < 1e-9


def test_new_gaps_preserve_prior_support_and_force_all_new_cases_to_same_mask():
    sources, extra = inputs()
    extra['BSL'] = series([5, np.nan, 5, 5])
    report = m.compare(sources, extra, 0, 2700)
    assert report['prior_support_colusa_big_notch']['covered_hours'] == .75
    assert report['covered_hours_lost_to_bsl'] == .5
    cases = report['all_cases_matched_to_bsl']
    assert {r['covered_hours'] for r in cases.values()} == {.25}
    assert report['bsl_volume_on_common_support_m3'] == 4500
    assert all(r['covered_intervals_utc_seconds'] == [[1800., 2700.]] for r in cases.values())


def test_reverse_flow_is_not_clipped_and_empty_coverage_is_not_zero():
    sources, extra = inputs()
    extra['BSL'] = series([-5]*4)
    assert m.compare(sources, extra, 0, 2700)['bsl_equivalent_mean_m3s'] == -5
    extra['BSL'] = series([np.nan]*4)
    report = m.compare(sources, extra, 0, 2700)
    assert report['bsl_volume_on_common_support_m3'] is None
    assert report['all_cases_matched_to_bsl']['sutter_upstream_boundary']['covered_hours'] == 0


@pytest.mark.parametrize('invalid', ('FBL', 'TIS', 'Yuba', 'Butte_Creek', 'inferred_residual'))
def test_duplicate_or_unverified_flow_cannot_enter_declared_cases(invalid):
    cases = {name: dict(terms) for name, terms in m.CASES.items()}
    cases['sutter_upstream_boundary'][invalid] = 1
    with pytest.raises(ValueError, match='independent boundaries'):
        m.validate_cases(cases)


def stage_row(date, value, flag=None):
    return {'stationId': 'BSL', 'SENSOR_NUM': 1, 'units': 'FEET', 'durCode': 'E',
            'date': date, 'value': value, 'dataFlag': flag}


def test_stage_screening_preserves_invalid_knots_and_uses_pst_during_dst():
    start = m.bypass.epoch('2026-04-01T08:00:00Z')
    rows = [stage_row('2026-04-01 00:00', 10), stage_row('2026-04-01 00:15', -9998),
            stage_row('2026-04-01 00:30', 12, 'E'), stage_row('2026-04-01 00:45', 13),
            stage_row('2026-04-01 01:00', 14)]
    s, q = m.stage_series(rows, 'BSL', start, start + 3600)
    assert s.times[0] == start
    assert s.values[0] == pytest.approx(3.048)
    assert q['finite_rows'] == 3 and np.isnan(s.values[1:3]).all()
    change = m.stage_change(s, start, start + 3600)
    assert change['covered_hours'] == .25
    assert change['signed_sum_of_covered_temporal_changes_m'] == pytest.approx(.3048)


def test_stage_identity_and_duplicate_conflicts_are_rejected():
    start = m.bypass.epoch('2026-04-01T08:00:00Z')
    a = stage_row('2026-04-01 00:00', 10)
    b = a | {'value': 11}
    s, q = m.stage_series([a, b], 'BSL', start, start + 900)
    assert np.isnan(s.values).all() and q['conflicting_duplicate_times'] == 1
    with pytest.raises(ValueError, match='expected station'):
        m.stage_series([a | {'units': 'CFS'}], 'BSL', start, start + 900)


def test_declared_delay_exposure_uses_one_mask_and_preserves_ramp_window_math():
    hours = np.arange(0, 240, .25)
    s = series(100 + hours, times=hours * 3600)
    report = m.edge_exposure(s, 100*3600, 124*3600, [0, 6, 12, 24, 48, 72])
    assert report['covered_hours'] == 24
    for lag in (0, 6, 12, 24, 48, 72):
        assert report['shifted_minus_unshifted_volume_m3'][str(lag)] == pytest.approx(-lag * 24*3600)
    with pytest.raises(ValueError, match='every declared delay'):
        m.edge_exposure(s, 100*3600, 124*3600, [24])


def test_fetch_declares_before_request_and_replays_verified_bytes(tmp_path):
    folder = tmp_path / 'cache'
    calls = []
    def fake(url, **kwargs):
        assert (folder / 'declaration.json').exists()
        calls.append(url)
        return b'[]'
    first = fetch.fetch(folder, transport=fake)
    assert len(first) == len(calls) == 16
    assert len(fetch.fetch(folder, transport=fake)) == 16 and len(calls) == 16
    (folder / first[0]['path']).write_bytes(b'[{}]')
    with pytest.raises(ValueError, match='source bytes changed'):
        fetch.fetch(folder, transport=fake)
    assert json.loads((folder / 'declaration.json').read_text())['plan_sha256'] == fetch.sha(HERE / 'plan.json')
