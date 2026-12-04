import importlib.util
import json
from pathlib import Path
import sqlite3
from types import SimpleNamespace

import numpy as np
import pytest


def audit_module():
    path = Path(__file__).resolve().parents[2] / 'tools/validation/river_budget/run.py'
    spec = importlib.util.spec_from_file_location('river_budget_audit_test', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_same_clock_ledger_conserves_known_flux_and_does_not_attribute_residual():
    audit = audit_module()
    t = np.arange(5) * 900
    series = lambda value: audit.ledger.Series(t, np.full(5, value), 1350)
    result = audit.ledger.covered_volume({'upstream': series(10), 'branch': series(2)},
                                       {'downstream': series(11)}, 0, 3600)
    assert result['covered_hours'] == 1
    assert result['boundary_volume_covered_m3'] == {'upstream': 36000, 'branch': 7200, 'downstream': 39600}
    assert result['unresolved_storage_missing_flux_error_m3'] == 3600
    assert result['unresolved_mean_m3s_on_covered_support'] == 1
    assert result['status'] == 'budget_unresolved'
    assert 'diversion_volume_m3' not in result


def test_ledger_excludes_a_missing_value_from_every_boundary_volume():
    audit = audit_module()
    t = np.arange(6) * 900
    inlet = audit.ledger.Series(t, [10, 10, np.nan, 10, 10, 10], 1350)
    outlet = audit.ledger.Series(t, [10] * 6, 1350)
    result = audit.ledger.covered_volume({'up': inlet}, {'down': outlet}, 0, 4500)
    assert result['covered_hours'] == .75
    assert result['boundary_volume_covered_m3'] == {'up': 27000, 'down': 27000}
    assert result['covered_intervals_utc_seconds'] == [[0., 900.], [2700., 3600.], [3600., 4500.]]


def test_ledger_does_not_bridge_an_absent_native_row_or_unobserved_window_edge():
    audit = audit_module()
    inlet = audit.ledger.Series([0, 900, 2700, 3600], [10] * 4, 1350)
    outlet = audit.ledger.Series([0, 900, 1800, 2700, 3600], [10] * 5, 1350)
    result = audit.ledger.covered_volume({'up': inlet}, {'down': outlet}, -900, 4500)
    assert result['covered_hours'] == .5
    assert result['covered_intervals_utc_seconds'] == [[0., 900.], [2700., 3600.]]


def test_ledger_handles_different_native_cadences_on_common_coverage():
    audit = audit_module()
    inlet = audit.ledger.Series([0, 3600], [10, 20], 5400)
    outlet = audit.ledger.Series(np.arange(5) * 900, [10, 12.5, 15, 17.5, 20], 1350)
    result = audit.ledger.covered_volume({'up': inlet}, {'down': outlet}, 450, 3150)
    assert result['covered_hours'] == .75
    assert result['boundary_volume_covered_m3'] == {'up': 40500, 'down': 40500}
    assert result['unresolved_storage_missing_flux_error_m3'] == 0


def test_absent_ledger_support_is_null_not_a_closed_zero_budget():
    audit = audit_module()
    inlet = audit.ledger.Series([0, 900], [np.nan, np.nan], 1350)
    outlet = audit.ledger.Series([0, 900], [10, 10], 1350)
    result = audit.ledger.covered_volume({'up': inlet}, {'down': outlet}, 0, 900)
    assert result['status'] == 'no_common_covered_interval'
    assert result['boundary_volume_covered_m3'] == {'up': None, 'down': None}
    assert result['unresolved_storage_missing_flux_error_m3'] is None


def test_raw_estimated_qualifier_overrides_database_approval(tmp_path):
    audit = audit_module()
    raw = tmp_path / 'discharge.csv'
    raw.write_text('site,time_utc,qualifier,approval_status\n'
                   'USGS-11425500,2026-04-08T07:00:00Z,Estimated,Approved\n')
    db_path = tmp_path / 'observations.sqlite'
    _database(db_path, [('usgs', '11425500', 'discharge', [audit.ORIGIN, audit.ORIGIN + 900], [10, 20])])
    value, info = audit.read_series(db_path, 'usgs', '11425500', audit.qualifiers([raw]))
    assert np.isnan(value.values[0]) and value.values[1] == 20
    assert info['raw_estimated_values_excluded'] == 1


def test_quality_timestamps_need_timezone_and_required_headers(tmp_path):
    audit = audit_module()
    path = tmp_path / 'flags.csv'
    path.write_text('site,time_utc,qualifier\nUSGS-1,2026-04-08T07:00:00,Estimated\n')
    with pytest.raises(ValueError, match='timezone'):
        audit.qualifiers([path])
    path.write_text('site,time\n1,0\n')
    with pytest.raises(ValueError, match='required fields'):
        audit.qualifiers([path])


def test_baseline_requires_native_coverage_and_excludes_future():
    audit = audit_module()
    t = np.arange(audit.ORIGIN - 3 * audit.DAY, audit.ORIGIN + audit.DAY, 900)
    q = np.where(t < audit.ORIGIN, 10, 10000.)
    assert audit.baseline(audit.ledger.Series(t, q, 1350)) == 10
    q[:100] = np.nan
    with pytest.raises(ValueError, match='80%'):
        audit.baseline(audit.ledger.Series(t, q, 1350))


def _database(path, records):
    path.parent.mkdir(exist_ok=True, parents=True)
    with sqlite3.connect(path) as db:
        db.executescript('CREATE TABLE series(id INTEGER PRIMARY KEY, source TEXT,site TEXT,parameter TEXT);'
                         'CREATE TABLE obs(series_id INTEGER,t REAL,value REAL,qualifier TEXT);')
        for i, (source, site, parameter, times, values) in enumerate(records):
            db.execute('INSERT INTO series VALUES(?,?,?,?)', (i, source, site, parameter))
            db.executemany('INSERT INTO obs VALUES(?,?,?,?)',
                          [(i, float(t), float(q), 'Approved') for t, q in zip(times, values)])


def _fixture(tmp_path, monkeypatch, audit):
    data, region = tmp_path / 'data', tmp_path / 'region'
    data.mkdir()
    region.mkdir()
    for path in (data / 'river_geometry.json', region / 'river.json'):
        path.write_text('{}')
    (region / 'region.toml').write_text('')
    for name in ('input_gaps.json', 'tributary_measurements.json'):
        (data / name).write_text('{}')
    t = np.arange(audit.GEOMETRY_CUTOFF, audit.STOP, 900)
    pulse = np.maximum(0, 1 - np.abs((t - audit.ORIGIN - 2 * audit.DAY) / audit.DAY))
    main_sites = sorted(set(audit.SITES) | {v[4] for v in audit.TRIBUTARIES if v[2] == 'observations.sqlite'})
    _database(data / 'observations.sqlite', [('usgs', site, 'discharge', t, 10 + pulse) for site in main_sites])
    _database(data / 'cdec_observations.sqlite', [('cdec', 'FSB', 'discharge', t, 10 + pulse)])
    _database(data / 'bear/observations.sqlite', [('usgs', '11424000', 'discharge', t, 10 + pulse)])
    _database(data / 'freeport_net/observations.sqlite', [('usgs', '11447650', 'discharge_tidally_filtered', t[::4], 5 + pulse[::4])])
    for name in ('discharge.csv', 'bear/discharge.csv', 'freeport_net/discharge.csv'):
        (data / name).write_text('site,time_utc,qualifier\n')
    plan = tmp_path / 'plan.toml'
    plan.write_text('schema=1\n')
    case = lambda lag: {'source_lag_s': {'feather_below_yuba': lag, 'bear': 2 * lag, 'american': lag}}
    cases = {'zero_transit': case(0), 'historical_proxy_speed_half': case(7200),
             'historical_proxy_speed_one': case(3600), 'historical_proxy_speed_double': case(1800)}
    monkeypatch.setattr(audit, '_module', lambda *a: SimpleNamespace(load_plan=lambda *args: {
        'cases': cases, 'provenance': {'plan_sha256': 'c0b25a1c55dca6a818fa8463717b42646308ecbb7ca4821431df5fcc5b285e48'}}))
    gauges = [SimpleNamespace(site=site, name=site) for site in audit.SITES]
    chain = dict(zip(audit.SITES, [0, 65190, 252448, 292944, 356389, 409244]))
    monkeypatch.setattr(audit, 'mainstem', lambda *args: (gauges, chain, {}, lambda x: x / 5))
    return region, data, plan


def test_runner_retains_common_cohorts_and_ledger_definitions(tmp_path, monkeypatch):
    audit = audit_module()
    region, data, plan = _fixture(tmp_path, monkeypatch, audit)
    report = audit.run(region, data, tmp_path / 'out', plan)
    assert len(report['gauges']) == len(report['ledgers']) == 5
    assert report['transit_plan_sha256'] == audit.sha(plan)
    for site in report['gauges'].values():
        for window in site['windows'].values():
            assert len({row['pairs'] for row in window['hourly_or_quarter_hour'].values()}) == 1
            assert window['change_from_zero_transit']['zero_transit']['rmse_change_m3s'] == 0
    lower = report['ledgers']['wilkins_verona']
    assert lower['measured_lateral_boundaries'] == ['feather_below_yuba', 'bear']
    assert all(row['status'] == 'budget_unresolved' for row in lower['windows'].values())
    assert 'Yuba' not in lower['measured_lateral_boundaries']
    assert json.loads((tmp_path / 'out/results.json').read_text())['schema'] == 1


@pytest.mark.parametrize('component_ablation', [False, True])
def test_mutating_future_mainstem_targets_cannot_change_any_prediction(tmp_path, monkeypatch, component_ablation):
    audit = audit_module()
    region, data, plan = _fixture(tmp_path, monkeypatch, audit)
    audit.run(region, data, tmp_path / 'original', plan, component_ablation=component_ablation)
    with sqlite3.connect(data / 'observations.sqlite') as db:
        db.execute('UPDATE obs SET value=value*2 WHERE t>=? AND series_id IN '
                   '(SELECT id FROM series WHERE site IN (?,?,?,?,?))', (audit.ORIGIN, *audit.SITES[1:]))
    audit.run(region, data, tmp_path / 'changed', plan, component_ablation=component_ablation)
    with np.load(tmp_path / 'original/trajectories.npz') as first, np.load(tmp_path / 'changed/trajectories.npz') as second:
        for name in first.files:
            if '_observed_' in name and '_filtered_' not in name:
                assert not np.array_equal(first[name], second[name], equal_nan=True)
            else:
                np.testing.assert_array_equal(first[name], second[name])


def test_filtered_target_uses_its_own_hourly_baseline(tmp_path, monkeypatch):
    audit = audit_module()
    region, data, plan = _fixture(tmp_path, monkeypatch, audit)
    report = audit.run(region, data, tmp_path / 'out', plan)
    freeport = report['gauges']['11447650']
    assert freeport['pre_origin_baseline_m3s'] == 10
    assert freeport['tidally_filtered_pre_origin_baseline_m3s'] == 5
    assert report['source_quality']['freeport_tidally_filtered']['pre_origin_72h_mean_m3s'] == 5
    for window in freeport['tidally_filtered'].values():
        assert window['hourly_or_quarter_hour']['persistence']['baseline_m3s'] == 5
    with np.load(tmp_path / 'out/trajectories.npz') as arrays:
        np.testing.assert_array_equal(arrays['11447650_filtered_persistence_m3s'], 5)
        np.testing.assert_array_equal(arrays['11447650_persistence_m3s'], 10)


def test_runner_rejects_reuse_and_changed_geography(tmp_path, monkeypatch):
    audit = audit_module()
    region, data, plan = _fixture(tmp_path, monkeypatch, audit)
    output = tmp_path / 'out'
    output.mkdir()
    with pytest.raises(FileExistsError):
        audit.run(region, data, output, plan)
    (region / 'river.json').write_text('{"changed": true}')
    with pytest.raises(ValueError, match='geometry'):
        audit.run(region, data, tmp_path / 'out2', plan)


def test_component_ablation_preserves_primary_predictions_and_matched_scores(tmp_path, monkeypatch):
    audit = audit_module()
    region, data, plan = _fixture(tmp_path, monkeypatch, audit)
    primary = audit.run(region, data, tmp_path / 'primary', plan)
    ablation = audit.run(region, data, tmp_path / 'ablation', plan, component_ablation=True)
    assert primary['analysis_stage'] == 'preregistered_primary'
    assert ablation['analysis_stage'] == 'exploratory_component_ablation_after_phase1'
    cases = ablation['transit_cases']['cases']
    central = cases['historical_proxy_speed_one']['source_lag_s']
    assert cases['central_feather_bear_only']['source_lag_s'] == {**central, 'american': 0}
    assert cases['central_american_only']['source_lag_s'] == {
        'feather_below_yuba': 0, 'bear': 0, 'american': central['american']}
    for site, station in primary['gauges'].items():
        for target in ('windows', 'tidally_filtered'):
            for window, report in station.get(target, {}).items():
                changed = ablation['gauges'][site][target][window]
                assert changed['matched_pairs'] == report['matched_pairs']
                for old_case, values in report['hourly_or_quarter_hour'].items():
                    assert changed['hourly_or_quarter_hour'][old_case] == values
    with np.load(tmp_path / 'primary/trajectories.npz') as p, np.load(tmp_path / 'ablation/trajectories.npz') as a:
        for name in p.files:
            np.testing.assert_array_equal(p[name], a[name])
    assert primary['ledgers'] == ablation['ledgers']
    assert 'network_ledger' not in primary


def test_network_ledger_uses_exterior_boundaries_and_ignores_internal_gauges(tmp_path, monkeypatch):
    audit = audit_module()
    region, data, plan = _fixture(tmp_path, monkeypatch, audit)
    original = audit.run(region, data, tmp_path / 'original', plan, component_ablation=True)
    network = original['network_ledger']
    assert set(network['measured_lateral_boundaries']) == {row[0] for row in audit.TRIBUTARIES}
    assert network['not_a_sum_of_reach_ledgers'] is True
    volume_names = set(network['windows']['release_pulse']['boundary_volume_covered_m3'])
    assert volume_names == {audit.SITES[0], audit.SITES[-1], *network['measured_lateral_boundaries']}
    assert not set(audit.SITES[1:-1]) & volume_names
    with sqlite3.connect(data / 'observations.sqlite') as db:
        db.execute('UPDATE obs SET value=value*2 WHERE t>=? AND series_id IN '
                   '(SELECT id FROM series WHERE site IN (?,?,?,?))', (audit.ORIGIN, *audit.SITES[1:-1]))
    changed = audit.run(region, data, tmp_path / 'changed', plan, component_ablation=True)
    assert changed['network_ledger'] == network
