import numpy as np
import pytest


def audit_module():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[2] / 'tools/validation/river_operations/run.py'
    spec = importlib.util.spec_from_file_location('operations_audit', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_operation_baseline_uses_only_pre_origin_observations():
    audit = audit_module()
    t = np.arange(0, 100 * 3600, 3600)
    q = np.where(t < 72 * 3600, 10, 1000)
    assert audit.baseline(t, q, 72 * 3600) == 10


def test_operations_score_uses_identical_pairs_and_does_not_bridge_missing_volume():
    audit = audit_module()
    t = np.array([0, 900, 1800, 9000, 9900])
    observed = np.full(5, 10.)
    forecasts = {'one': np.full(5, 10.), 'two': np.array([10., 10., np.nan, 10., 10.])}
    result = audit.score(t, observed, forecasts, 0, 10000, 0, 900)
    assert result['matched_pairs'] == 4
    assert result['excluded_missing_prediction'] == 1
    for metrics in result['hourly_or_quarter_hour'].values():
        assert metrics['pairs'] == 4
        assert metrics['observed_excess_volume_covered_m3'] == 18000
        assert metrics['volume_covered_hours'] == .5


@pytest.mark.parametrize('target_site', ['11389500', '11447650'])
def test_runner_scores_reconstruction_on_same_native_and_daily_cohort(tmp_path, monkeypatch, target_site):
    import sys
    from dataclasses import dataclass
    from types import SimpleNamespace

    from fdmr_plugins import river_routing
    from fdmr_store import Store

    audit = audit_module()
    data, region_dir = tmp_path / 'data', tmp_path / 'region'
    data.mkdir()
    region_dir.mkdir()
    (data / 'river_geometry.json').write_text('{}')
    (region_dir / 'river.json').write_text('{}')
    (data / 'input_gaps.json').write_text('{}')
    (data / 'discharge.csv').write_text('site,time_utc,qualifier\n')
    Store(data / 'observations.sqlite').close()
    for relative in ['cdec_observations.sqlite', 'bear/observations.sqlite', 'freeport_net/observations.sqlite']:
        path = data / relative
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b'fixture input hash')
    gauges = [SimpleNamespace(site=site, name=site, source='usgs') for site in ['11370500', target_site]]
    @dataclass
    class Shape:
        area: float = 1
    # Only orchestration and scoring are under test; no native hydraulic build.
    fields = SimpleNamespace(__file__=__file__, fit_shapes=lambda *a, **k: {g.site: Shape() for g in gauges}, channel_method=lambda *_: None)
    model = SimpleNamespace(__file__=__file__, GaugeRecord=lambda x, s, q: SimpleNamespace(chainage=x, shape=s, flow=q),
        elements_for=lambda *_: [SimpleNamespace(end=30000, mid=15000)], _waves=lambda *a: (None, None, None, [0]))
    for name, value in [('fields', fields), ('model', model)]:
        monkeypatch.setattr(river_routing, name, value, raising=False)
        monkeypatch.setitem(sys.modules, f'fdmr_plugins.river_routing.{name}', value)
    monkeypatch.setitem(sys.modules, 'fdmr_runner.region', SimpleNamespace(load_region=lambda _: None))
    monkeypatch.setitem(sys.modules, 'fdmr_runner.publish', SimpleNamespace(river_chain=lambda *_: (gauges, {'11370500': 0, target_site: 30000})))
    start, end = audit.stamp('2026-04-01T07:00:00Z'), audit.stamp('2026-04-26T07:00:00Z')
    times = np.arange(start, end, 900)
    def read_fixture(path, source, site, parameter='discharge'):
        flow = np.full(len(times), 10.)
        if parameter == 'discharge_tidally_filtered':
            return times[::4].copy(), flow[::4]
        if site == '11372000':
            # More than 20% of this local day absent in only the tributary route.
            missing = (times >= audit.stamp('2026-04-10T07:00:00Z')) & (times < audit.stamp('2026-04-10T13:00:00Z'))
            flow[missing] = np.nan
        return times.copy(), flow
    monkeypatch.setattr(audit, 'read', read_fixture)
    model.build = lambda *a: SimpleNamespace(flow=np.full((len(times), 1), 10.))
    result = audit.run(region_dir, data, tmp_path / 'out')
    pulse = result['gauges'][0]['windows']['release_pulse']
    rows = pulse['hourly_or_quarter_hour']
    assert 'reconstruction_not_independent' in rows
    assert len({row['pairs'] for row in rows.values()}) == 1
    assert len({row['pairs'] for row in pulse['daily_mean'].values()}) == 1
    assert rows['reconstruction_not_independent']['pairs'] == 960 - 24
    assert pulse['daily_mean']['reconstruction_not_independent']['pairs'] == 9
    assert pulse['predictor_classification']['reconstruction_not_independent'] == 'not_independent_reconstruction'
    if target_site == '11447650':
        filtered = result['gauges'][0]['tidally_filtered']['release_pulse']
        assert 'reconstruction_not_independent' not in filtered['hourly_or_quarter_hour']
        assert 'reconstruction_not_independent' in result['gauges'][0]['tidally_filtered_comparator_exclusions']


@pytest.mark.parametrize('days', [1, 2])
def test_daily_mean_metrics_do_not_claim_native_volume_or_coverage(days):
    audit = audit_module()
    start, end = 7 * 3600, 7 * 3600 + days * audit.DAY
    times = np.arange(start, end, 900)
    result = audit.score(times, np.full(len(times), 10.), {'model': np.full(len(times), 20.)}, start, end, 5, 900)
    row = result['daily_mean']['model']
    assert row['pairs'] == days and row['rmse_m3s'] == 10
    assert not any('volume' in key for key in row)
    native = result['hourly_or_quarter_hour']['model']
    assert native['observed_excess_volume_covered_m3'] == 5 * (times[-1] - times[0])


def test_flat_persistence_has_no_peak_or_recession_time():
    audit = audit_module()
    t = np.arange(5) * 3600
    row = audit.metrics(t, [10, 15, 20, 15, 10], np.full(5, 10), 10, 5400)
    assert row['observed_peak_at'] == 7200
    assert row['predicted_peak_at'] is None and row['peak_error_hours'] is None
    assert row['predicted_peak_status'] == 'flat'
    assert row['predicted_recession_half_at'] is None


def test_plateau_midpoint_and_recession_use_each_own_peak_excess():
    audit = audit_module()
    t = np.arange(7) * 3600
    observed = [10, 20, 30, 30, 20, 10, 10]
    predicted = [10, 10, 30, 50, 50, 30, 10]
    row = audit.metrics(t, observed, predicted, 10, 5400)
    assert row['observed_peak_at'] == 2.5 * 3600
    assert row['predicted_peak_at'] == 3.5 * 3600
    assert row['peak_error_hours'] == 1
    assert row['observed_recession_half_at'] == 4 * 3600
    assert row['predicted_recession_half_at'] == 5 * 3600
    assert row['observed_recession_half_m3s'] == 20
    assert row['predicted_recession_half_m3s'] == 30
    assert row['recession_half_error_hours'] == 1


@pytest.mark.parametrize('values,status', [
    ([30, 25, 20, 15, 10], 'boundary_censored'),
    ([10, 15, 20, 25, 30], 'boundary_censored'),
    ([10, 30, 10, 30, 10], 'multiple_equal_peaks'),
])
def test_unidentified_crests_do_not_produce_timing_errors(values, status):
    audit = audit_module()
    row = audit.metrics(np.arange(5) * 3600, values, values, 10, 5400)
    assert row['observed_peak_at'] is None and row['predicted_peak_at'] is None
    assert row['observed_peak_status'] == status
    assert row['peak_error_hours'] is None and row['recession_half_error_hours'] is None


def test_recession_crossing_interpolates_and_is_right_censored_without_support():
    audit = audit_module()
    t = np.arange(5) * 3600
    row = audit.metrics(t, [10, 20, 30, 22, 10], [10, 20, 30, 25, 24], 10, 5400)
    assert row['observed_recession_half_at'] == pytest.approx((3 + 1 / 6) * 3600)
    assert row['predicted_peak_at'] == 7200
    assert row['predicted_recession_half_at'] is None
    assert row['predicted_recession_half_status'] == 'right_censored'
    assert row['recession_half_error_hours'] is None


def test_common_gap_or_missing_window_edge_censors_event_timing():
    audit = audit_module()
    t = np.arange(7) * 3600
    observed = np.array([10, 20, 30, 30, 20, 10, 10.])
    predicted = observed.copy()
    predicted[1] = np.nan
    row = audit.score(t, observed, {'model': predicted}, 0, 7 * 3600, 10, 3600)['hourly_or_quarter_hour']['model']
    assert row['observed_peak_at'] is None and row['peak_error_hours'] is None
    assert row['observed_peak_status'] == 'gapped_window'
    assert row['observed_recession_half_at'] is None
    row = audit.score(t[1:], observed[1:], {'model': observed[1:]}, 0, 7 * 3600, 10, 3600)['hourly_or_quarter_hour']['model']
    assert row['observed_peak_at'] is None
    assert row['observed_peak_status'] == 'window_censored'


def test_delay_preserves_full_pulse_volume_and_centroid():
    from fdmr_plugins.river_routing.causal import delayed

    times = np.arange(0, 20_001, 100)
    flow = np.maximum(0, 10 - np.abs(times - 5000) / 100)
    targets = np.arange(0, 24_001, 100)
    routed = delayed(times, flow, targets, 2350, 100)
    good = np.isfinite(routed)
    volume = np.trapezoid(routed[good], targets[good])
    assert volume == pytest.approx(np.trapezoid(flow, times), rel=1e-12)
    centroid = np.trapezoid(routed[good] * targets[good], targets[good]) / volume
    assert centroid == pytest.approx(7350, abs=1e-8)
    assert np.isnan(routed[targets < 2350]).all()
    assert np.isnan(routed[targets > 22350]).all()


def test_missing_intervals_and_components_remain_unknown():
    from fdmr_plugins.river_routing.causal import Component, delayed, route

    times = [0, 100, 400, 500]
    values = [10, 10, 10, 10]
    targets = np.arange(0, 701, 100)
    result = delayed(times, values, targets, 100, 100)
    assert np.isnan(result[[0, 3, 4, 7]]).all()
    assert result[1] == result[2] == result[5] == result[6] == 10
    complete = Component('release', targets, np.full(len(targets), 20), 0)
    gap = Component('tributary', times, values, 0)
    combined = route([complete, gap], targets, 100)
    # An unknown tributary never becomes a measured zero.
    assert np.isnan(combined[2:4]).all()
    np.testing.assert_allclose(combined[[0, 1, 4, 5]], 30)


def test_future_forcing_changes_cannot_change_past_targets():
    from fdmr_plugins.river_routing.causal import delayed

    times = np.arange(0, 1001, 100)
    before = np.ones(len(times))
    after = before.copy()
    after[times > 500] = 1000
    targets = times[times <= 500]
    a = delayed(times, before, targets, 50, 100)
    b = delayed(times, after, targets, 50, 100)
    np.testing.assert_equal(a, b)


@pytest.mark.parametrize('lag', [0, 25])
def test_off_grid_short_delay_never_uses_support_after_target(lag):
    from fdmr_plugins.river_routing.causal import delayed

    targets = np.array([50, 75, 100])
    a = delayed([0, 100], [0, 10], targets, lag, 100)
    b = delayed([0, 100], [0, 1000], targets, lag, 100)
    assert np.isnan(a[:2]).all()
    np.testing.assert_equal(a[:2], b[:2])
    assert a[2] == pytest.approx((100 - lag) / 10)
    # An exact past source point remains usable without any future endpoint.
    assert delayed([0, 100], [3, 999], [lag], lag, 100)[0] == 3


def test_signed_independent_contributions_and_fractional_delays():
    from fdmr_plugins.river_routing.causal import Component, route

    times = np.arange(0, 1001, 100)
    components = [Component('release', times, np.full(len(times), 20), 50),
                  Component('tributary', times, np.full(len(times), 4), 100),
                  Component('withdrawal', times, np.full(len(times), -3), 0)]
    result = route(components, times, 100)
    np.testing.assert_allclose(result[1:], 21)
    assert np.isnan(result[0])


@pytest.mark.parametrize('times,values,lag,gap', [([0, 1], [1, 2], -1, 1),
    ([1, 0], [1, 2], 0, 1), ([0, 0], [1, 2], 0, 1),
    ([0, 1], [1, float('inf')], 0, 1), ([0, 1], [1], 0, 1),
    ([0, 1], [1, 2], 0, 0)])
def test_invalid_forcing_is_rejected(times, values, lag, gap):
    from fdmr_plugins.river_routing.causal import delayed

    with pytest.raises(ValueError):
        delayed(times, values, [0, 1], lag, gap)
