import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3

import numpy as np
import pytest


def module():
    path = Path(__file__).resolve().parents[2] / 'tools/validation/river_budget/transit.py'
    spec = importlib.util.spec_from_file_location('river_transit_audit', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def integral(t, q):
    return np.sum(np.diff(t) * (q[1:] + q[:-1]) / 2)


def centroid(t, q):
    first_moment = np.sum(np.diff(t) * ((2 * t[:-1] + t[1:]) * q[:-1]
                                       + (t[:-1] + 2 * t[1:]) * q[1:]) / 6)
    return first_moment / integral(t, q)


def fixture(tmp_path):
    transit = module()
    data = tmp_path / 'data'
    data.mkdir()
    (data / 'river_geometry.json').write_text('{}')
    stations = {}
    for name, site in transit.STATIONS.items():
        first = 631152000 if name == 'gridley_historical' else 1735689600
        rows = [[first + n * 86400, float(n + 1), float(2 * (n + 1)**0.5)] for n in range(12)]
        stations[name] = {'source': 'usgs', 'site': site, 'measurements': rows,
                          'provenance': {'fixture': True}}
    for name, relative in [('bear', 'bear/observations.sqlite'), ('american', 'observations.sqlite')]:
        path = data / relative
        path.parent.mkdir(exist_ok=True)
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE channel_measurements(source TEXT,site TEXT,t INTEGER,flow REAL,area REAL)')
            db.executemany('INSERT INTO channel_measurements VALUES(?,?,?,?,?)',
                           [('usgs', transit.STATIONS[name], *row) for row in stations[name]['measurements']])
    evidence = {'schema': 1, 'columns': ['t', 'flow_m3s', 'area_m2'],
                'measurement_cutoff': transit.CUTOFF, 'recent_measurement_since': transit.RECENT_SINCE,
                'stations': stations, 'lower_feather_no_local_sections': {'count': 0}}
    artifact = data / 'tributary_measurements.json'
    artifact.write_text(json.dumps(evidence))
    plan = tmp_path / 'plan.toml'
    source = Path(__file__).resolve().parents[2] / 'tools/validation/river_budget/transit_plan.toml'
    text = source.read_text().replace('90d756c6b352b153ba79cc72ae54e32fc67361ecb780c6400a0713c69ae205b4',
                                     hashlib.sha256(artifact.read_bytes()).hexdigest())
    text = text.replace('a5ab6ed857ea34aa53e268bd576b9d422f6989e92502ac40fe39dcaf5471d1bf',
                        hashlib.sha256((data / 'river_geometry.json').read_bytes()).hexdigest())
    plan.write_text(text)
    return transit, data, plan, evidence


def test_plan_composes_bear_only_at_its_confluence_and_reports_extrapolation(tmp_path):
    transit, data, plan, _ = fixture(tmp_path)
    result = transit.load_plan(plan, data, {'feather_below_yuba': 10., 'bear': 5., 'american': 8.})
    assert result['segments']['feather_bear_to_sacramento']['baseline_flow_m3s'] == 15.
    assert result['segments']['feather_fsb_to_bear']['baseline_flow_m3s'] == 10.
    assert result['segments']['feather_bear_to_sacramento']['baseline_flow_outside_measurement_range']
    assert not result['segments']['feather_fsb_to_bear']['baseline_flow_outside_measurement_range']
    one = result['cases']['historical_proxy_speed_one']
    s = one['segment_lag_s']
    assert one['source_lag_s']['feather_below_yuba'] == s['feather_fsb_to_bear'] + s['feather_bear_to_sacramento']
    assert one['source_lag_s']['bear'] == s['bear_gauge_to_feather'] + s['feather_bear_to_sacramento']
    for source, lag in one['source_lag_s'].items():
        assert result['cases']['historical_proxy_speed_half']['source_lag_s'][source] == 2 * lag
        assert result['cases']['historical_proxy_speed_double']['source_lag_s'][source] == lag / 2
        assert result['cases']['zero_transit']['source_lag_s'][source] == 0
    assert result['provenance']['plan_sha256'] == hashlib.sha256(plan.read_bytes()).hexdigest()


def test_yuba_cannot_be_added_to_already_measured_fsb(tmp_path):
    transit, data, plan, _ = fixture(tmp_path)
    with pytest.raises(ValueError, match='already containing Yuba'):
        transit.load_plan(plan, data, {'feather_below_yuba': 10., 'bear': 5., 'american': 8., 'yuba': 3.})


def test_plan_rejects_changed_sensitivity_factors(tmp_path):
    transit, data, plan, _ = fixture(tmp_path)
    plan.write_text(plan.read_text().replace('speed_factor = 0.5', 'speed_factor = 0.72'))
    with pytest.raises(ValueError, match='changed or undeclared'):
        transit.load_plan(plan, data, {'feather_below_yuba': 10., 'bear': 5., 'american': 8.})


def test_plan_rejects_tampered_measurements(tmp_path):
    transit, data, plan, evidence = fixture(tmp_path)
    evidence['stations']['bear']['measurements'][0][1] *= 2
    (data / 'tributary_measurements.json').write_text(json.dumps(evidence))
    with pytest.raises(ValueError, match='hash mismatch'):
        transit.load_plan(plan, data, {'feather_below_yuba': 10., 'bear': 5., 'american': 8.})


def test_plan_rejects_different_frozen_database_sections(tmp_path):
    transit, data, plan, _ = fixture(tmp_path)
    with sqlite3.connect(data / 'bear/observations.sqlite') as db:
        db.execute('UPDATE channel_measurements SET area=area*2')
    with pytest.raises(ValueError, match='does not match the frozen'):
        transit.load_plan(plan, data, {'feather_below_yuba': 10., 'bear': 5., 'american': 8.})


def test_future_sections_do_not_enter_fit(tmp_path):
    transit, data, plan, _ = fixture(tmp_path)
    baseline = {'feather_below_yuba': 10., 'bear': 5., 'american': 8.}
    before = transit.load_plan(plan, data, baseline)
    with sqlite3.connect(data / 'bear/observations.sqlite') as db:
        db.execute('INSERT INTO channel_measurements VALUES(?,?,?,?,?)',
                   ('usgs', '11424000', transit.CUTOFF, 1e8, 1e12))
    after = transit.load_plan(plan, data, baseline)
    assert before == after
    station = {'source': 'usgs', 'site': '11424000', 'provenance': {'fixture': True},
               'measurements': [[transit.CUTOFF + n, n + 1, n + 1] for n in range(8)]}
    with pytest.raises(ValueError, match='pre-event'):
        transit._rows(station, 'bear')


def test_translation_preserves_full_pulse_volume_centroid_and_tail():
    transit = module()
    t = np.array([0., 1., 2., 4., 7., 20.])
    q = np.array([0., 1., 3., 1., .1, 0.])
    shifted, values = transit.translated_hydrograph(t, q, 17.37)
    np.testing.assert_array_equal(values, q)
    np.testing.assert_allclose(shifted - t, 17.37, rtol=0, atol=1e-14)
    assert integral(shifted, values) == pytest.approx(integral(t, q), abs=1e-13)
    assert centroid(shifted, values) - centroid(t, q) == pytest.approx(17.37, abs=1e-13)
    assert shifted[-1] - shifted[0] == pytest.approx(t[-1] - t[0], abs=1e-13)


def test_feather_pulses_arrive_via_distinct_branches_without_volume_loss():
    transit = module()
    t = np.arange(-100., 101.)
    fsb = np.maximum(1 - np.abs(t), 0)
    bear = np.maximum(2 - 2 * np.abs(t - 10), 0)
    case = {'segment_lag_s': {'feather_fsb_to_bear': 3., 'bear_gauge_to_feather': 7.,
                             'feather_bear_to_sacramento': 5., 'american_gauge_to_sacramento': 9.}}
    targets = np.arange(-50., 61.)
    output = transit.route_feather(t, fsb, t, bear, targets, case, fsb_max_gap_s=1.5, bear_max_gap_s=1.5)
    assert output[np.flatnonzero(targets == 8)[0]] == 1.
    assert output[np.flatnonzero(targets == 22)[0]] == 2.
    assert integral(targets, output) == integral(t, fsb) + integral(t, bear)


def test_route_does_not_bridge_source_gaps_or_use_future_endpoints():
    transit = module()
    case = {'segment_lag_s': {name: 0. for name in transit.SEGMENTS}}
    t = np.array([0., 1., 4., 5.])
    values = np.ones(4)
    result = transit.route_feather(t, values, t, values, [0., .5, 1., 2., 4., 5.], case,
                                  fsb_max_gap_s=1.5, bear_max_gap_s=1.5)
    assert np.isnan(result[1])  # zero lag must not use the source endpoint at t=1 before it exists
    assert np.isnan(result[3])  # missing sample interval remains missing
    np.testing.assert_array_equal(result[[0, 2, 4, 5]], [2., 2., 2., 2.])


@pytest.mark.parametrize('bad', [0, -1, float('nan'), float('inf'), True])
def test_invalid_pre_origin_flow_fails_closed(tmp_path, bad):
    transit, data, plan, _ = fixture(tmp_path)
    with pytest.raises(ValueError, match='positive and finite'):
        transit.load_plan(plan, data, {'feather_below_yuba': bad, 'bear': 5., 'american': 8.})
