"""Covered Sacramento budgets and prespecified tributary timing comparisons.

This uses observed future releases/tributaries. It is a conditional physical
diagnostic, never an as-issued operations or weather forecast.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import tomllib

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STEP = 900
DAY = 86400
ORIGIN = 1775631600
GEOMETRY_CUTOFF = 1775026800
STOP = 1777186800
WINDOWS = {'release_pulse': (ORIGIN, 1776495600), 'later_storm': (1776668400, STOP)}
SITES = ('11370500', '11377100', '11389500', '11390500', '11425500', '11447650')
TRIBUTARIES = (
    ('clear', 19618.4, 'observations.sqlite', 'usgs', '11372000'),
    ('cow', 33722.3, 'observations.sqlite', 'usgs', '11374000'),
    ('cottonwood', 44660.0, 'observations.sqlite', 'usgs', '11376000'),
    ('battle', 47939.4, 'observations.sqlite', 'usgs', '11376550'),
    ('deer', 132012.7, 'observations.sqlite', 'usgs', '11383500'),
    ('feather_below_yuba', 353997.1, 'cdec_observations.sqlite', 'cdec', 'FSB'),
    ('bear', 353997.1, 'bear/observations.sqlite', 'usgs', '11424000'),
    ('american', 385813.1, 'observations.sqlite', 'usgs', '11446500'),
)
DATA_FILES = ('observations.sqlite', 'discharge.csv', 'cdec_observations.sqlite',
              'bear/observations.sqlite', 'bear/discharge.csv', 'freeport_net/observations.sqlite',
              'freeport_net/discharge.csv', 'river_geometry.json', 'input_gaps.json',
              'tributary_measurements.json')
MISSING = {
    'keswick_bend': ['Below-gauge withdrawals/returns, local runoff and tributary/mainstem storage'],
    'bend_colusa': ['Mill Creek: measured but unresolved diversion branches; not inserted at an unreviewed mouth',
                    'Red Bluff/Tehama-Colusa/Corning and GCID withdrawals, other settlement withdrawals/returns',
                    'Elder/Thomes/Stony and smaller inflows; flood/bank storage and bypass exchanges'],
    'colusa_wilkins': ['Irrigation withdrawals/returns and storage; Colusa/Tisdale weir exchange'],
    'wilkins_verona': ['Colusa Basin Drain/Knights Landing outfall, Sutter Bypass/Natomas Cross Canal',
                      'Fremont/Yolo exchange, diversions/returns and mainstem/tributary backwater storage'],
    'verona_freeport': ['Sacramento Weir outflow, municipal/agricultural withdrawals/returns',
                       'Local runoff, tidal and American/mainstem storage'],
}


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


ledger = _module('river_budget_ledger', HERE / 'ledger.py')
old = _module('river_budget_old_diagnostic', HERE.parent / 'river_operations/run.py')


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def qualifiers(paths):
    excluded = {}
    for path in paths:
        with Path(path).open(newline='', encoding='utf-8') as stream:
            reader = csv.DictReader(stream)
            if not {'site', 'time_utc', 'qualifier'} <= set(reader.fieldnames or ()):
                raise ValueError(f'Raw quality CSV lacks required fields: {path.name}')
            for row in reader:
                if 'ESTIMAT' not in row['qualifier'].upper():
                    continue
                date = datetime.fromisoformat(row['time_utc'].replace('Z', '+00:00'))
                if date.tzinfo is None:
                    raise ValueError('Raw quality timestamps require an explicit timezone')
                site = row['site'].removeprefix('USGS-')
                excluded.setdefault(site, set()).add(date.timestamp())
    return excluded


def read_series(path, source, site, estimated, *, parameter='discharge', cadence=STEP):
    with sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro&immutable=1', uri=True) as db:
        rows = db.execute('SELECT o.t,o.value FROM obs o JOIN series s ON s.id=o.series_id '
            'WHERE s.source=? AND s.site=? AND s.parameter=? ORDER BY o.t', (source, site, parameter)).fetchall()
    if not rows:
        raise ValueError(f'Missing source {source}:{site}:{parameter}')
    times, values = np.asarray(rows, dtype=float).T
    flagged = np.isin(times, list(estimated.get(site, ()))) if source == 'usgs' else np.zeros(len(times), bool)
    values[flagged] = np.nan
    series = ledger.Series(times, values, cadence * 1.5)
    return series, {'source': source, 'site': site, 'parameter': parameter, 'native_cadence_s': cadence,
                    'rows': len(times), 'raw_estimated_values_excluded': int(flagged.sum()),
                    'finite_rows': int(np.isfinite(values).sum()), 'max_interpolation_gap_s': cadence * 1.5}


def baseline(series, origin=ORIGIN, cadence=STEP):
    if not np.isfinite(cadence) or cadence <= 0:
        raise ValueError('Positive finite native cadence required')
    use = ((series.times >= origin - 3 * DAY) & (series.times < origin) & np.isfinite(series.values))
    if use.sum() < .8 * 3 * DAY / cadence:
        raise ValueError('Fewer than 80% of native pre-origin baseline samples are available')
    return float(series.values[use].mean())


def mainstem(region_dir, data, baselines, element_m):
    from fdmr_plugins.river_routing import fields, model
    from fdmr_runner.publish import river_chain
    from fdmr_runner.region import load_region
    from fdmr_store import ChannelMeasurement

    region = load_region(region_dir)
    gauges, chainage = river_chain(region_dir, 'river')
    if tuple(g.site for g in gauges) != SITES:
        raise ValueError('This diagnostic requires the fixed six-station April mainstem chain')
    with sqlite3.connect((data / 'observations.sqlite').resolve().as_uri() + '?mode=ro&immutable=1', uri=True) as db:
        def measurements(site):
            return [ChannelMeasurement(*r) for r in db.execute(
                'SELECT t,flow,area,width,velocity FROM channel_measurements '
                'WHERE source=? AND site=? AND t<? ORDER BY t', ('usgs', site, GEOMETRY_CUTOFF))]
        shapes = fields.fit_shapes(gauges, chainage, measurements,
            fields.channel_method(region, 'river'), now=GEOMETRY_CUTOFF)
    records = [model.GaugeRecord(chainage[g.site], shapes[g.site], [baselines[g.site]]) for g in gauges]
    elements = model.elements_for(max(chainage.values()), element_m)
    _, _, _, travel = model._waves(elements, records, [list(r.flow) for r in records],
                                  [1.] * (len(records) - 1), [1.] * (len(records) - 1))
    def lag(x):
        return float(np.interp(x, [0, *[e.end for e in elements]], [0, *travel]))
    return gauges, chainage, {site: asdict(shape) for site, shape in shapes.items()}, lag


def predictions(times, base, x, lag, release, release_base, tributaries, cases):
    from fdmr_plugins.river_routing.causal import delayed

    rt, rq = release.times, release.values - release_base
    result = {'persistence': np.full(len(times), base),
              'release_no_lag': base + delayed(rt, rq, times, 0, release.max_gap_s),
              'release_physical_lag': base + delayed(rt, rq, times, lag(x), release.max_gap_s)}
    for case_name, case in cases.items():
        total = delayed(rt, rq, times, lag(x), release.max_gap_s)
        for name, at, series, initial in tributaries:
            if at <= x:
                extra = case['source_lag_s'].get(name, 0.)
                delay = lag(x) - lag(at) + extra
                if delay < -1e-9:
                    raise ValueError('Mainstem cumulative delay must be nondecreasing')
                total = total + delayed(series.times, series.values - initial, times,
                                        max(0., delay), series.max_gap_s)
        result[case_name] = base + total
    return result


def comparisons(scored):
    rows = scored['hourly_or_quarter_hour']
    anchor = rows['zero_transit']
    output = {}
    for name, row in rows.items():
        if not row.get('pairs'):
            output[name] = {'status': 'no_common_samples'}
            continue
        def delta(key, absolute=False):
            a, b = row.get(key), anchor.get(key)
            if a is None or b is None:
                return None
            return (abs(a) - abs(b)) if absolute else (a - b)
        output[name] = {
            'rmse_change_m3s': delta('rmse_m3s'), 'mae_change_m3s': delta('mae_m3s'),
            'absolute_bias_change_m3s': delta('bias_m3s', True), 'nse_change': delta('nse'),
            'absolute_peak_error_change_hours': delta('peak_error_hours', True),
            'absolute_recession_error_change_hours': delta('recession_half_error_hours', True),
            'sign': 'Negative error changes improve; positive NSE changes improve; null timing is unidentifiable.',
        }
    return output


def component_cases(plan):
    """Add only the declared post-primary composition tests, with no new lags."""
    path = HERE / 'component_ablation.toml'
    with path.open('rb') as stream:
        declaration = tomllib.load(stream)
    expected = {
        'central_feather_bear_only': {'feather_below_yuba': 'historical_proxy_speed_one',
                                     'bear': 'historical_proxy_speed_one', 'american': 'zero_transit'},
        'central_american_only': {'feather_below_yuba': 'zero_transit', 'bear': 'zero_transit',
                                 'american': 'historical_proxy_speed_one'},
    }
    if (declaration.get('schema') != 1
            or declaration.get('analysis_stage') != 'exploratory_component_ablation_after_phase1'
            or declaration.get('cases') != expected
            or declaration.get('primary_transit_plan_sha256') != plan['provenance']['plan_sha256']):
        raise ValueError('Changed or unsupported exploratory component declaration')
    new = {}
    for name, composition in expected.items():
        delays = {source: plan['cases'][basis]['source_lag_s'][source] for source, basis in composition.items()}
        new[name] = {'source_lag_s': delays, 'component_basis': composition,
                     'role': 'Post-primary exploratory ablation of fixed central delays; not independent validation.'}
    return {**plan['cases'], **new}, {**declaration, 'declaration_sha256': sha(path)}


def network_ledger(series, tributaries):
    """Direct exterior-boundary ledger; internal gauges do not enter this sum."""
    inputs = {SITES[0]: series[SITES[0]], **{name: values for name, _, values, _ in tributaries}}
    return {
        'analysis_stage': 'diagnostic_addition_after_phase1',
        'upstream_site': SITES[0], 'downstream_site': SITES[-1],
        'measured_lateral_boundaries': [name for name, _, _, _ in tributaries],
        'control_volume': 'Keswick to Freeport plus the eight tributary reaches upstream to their measured gauges; internal mainstem gauges are not boundaries.',
        'composition_rule': 'FSB already contains Yuba/Oroville/Thermalito. Bear is added separately below FSB. Mill Creek remains omitted pending branch topology.',
        'missing_flux_or_storage_terms': list(dict.fromkeys(term for terms in MISSING.values() for term in terms)),
        'windows': {name: ledger.covered_volume(inputs, {SITES[-1]: series[SITES[-1]]}, start, end)
                    for name, (start, end) in WINDOWS.items()},
        'not_a_sum_of_reach_ledgers': True,
    }


def run(region_dir, data, output, transit_plan, element_m=1000, *, component_ablation=False):
    region_dir, data, output, transit_plan = map(Path, (region_dir, data, output, transit_plan))
    if not np.isfinite(element_m) or element_m <= 0:
        raise ValueError('Positive finite element length required')
    if output.exists():
        raise FileExistsError('Use a new result directory')
    if (region_dir / 'river.json').read_bytes() != (data / 'river_geometry.json').read_bytes():
        raise ValueError('Region differs from frozen April geometry')
    before = {name: sha(data / name) for name in DATA_FILES}
    estimated = qualifiers([data / 'discharge.csv', data / 'bear/discharge.csv'])
    filtered_estimated = qualifiers([data / 'freeport_net/discharge.csv'])
    series, source_info = {}, {}
    for site in SITES:
        series[site], source_info[site] = read_series(data / 'observations.sqlite', 'usgs', site, estimated)
    tribs = []
    for name, at, path, source, site in TRIBUTARIES:
        values, source_info[name] = read_series(data / path, source, site, estimated)
        series[name] = values
        tribs.append((name, at, values, baseline(values)))
    means = {name: baseline(values) for name, values in series.items()}
    for name, info in source_info.items():
        info['pre_origin_72h_mean_m3s'] = means[name]
    transit = _module('river_budget_transit', HERE / 'transit.py')
    plan = transit.load_plan(transit_plan, data, {name: means[name] for name in ('feather_below_yuba', 'bear', 'american')})
    cases = plan['cases']
    if 'zero_transit' not in cases:
        raise ValueError('A zero_transit comparator is required')
    component_declaration = None
    if component_ablation:
        cases, component_declaration = component_cases(plan)
        plan = {**plan, 'cases': cases}
    gauges, chainage, shapes, lag = mainstem(region_dir, data, means, element_m)
    results, arrays = {}, {}
    for gauge in gauges[1:]:
        site, target = gauge.site, series[gauge.site]
        predicted = predictions(target.times, means[site], chainage[site], lag,
                                series[SITES[0]], means[SITES[0]], tribs, cases)
        result = {'site': site, 'name': gauge.name, 'chainage_m': chainage[site],
                  'mainstem_wave_lag_hours': lag(chainage[site]) / 3600,
                  'pre_origin_baseline_m3s': means[site], 'windows': {}}
        for name, (start, end) in WINDOWS.items():
            score = old.score(target.times, target.values, predicted, start, end, means[site], STEP)
            score['change_from_zero_transit'] = comparisons(score)
            result['windows'][name] = score
        arrays[site + '_times'] = target.times
        arrays[site + '_observed_m3s'] = target.values
        for name, values in predicted.items():
            arrays[f'{site}_{name}_m3s'] = values
        if site == '11447650':
            filtered, source_info['freeport_tidally_filtered'] = read_series(
                data / 'freeport_net/observations.sqlite', 'usgs', site, filtered_estimated,
                parameter='discharge_tidally_filtered', cadence=3600)
            filtered_base = baseline(filtered, cadence=3600)
            source_info['freeport_tidally_filtered']['pre_origin_72h_mean_m3s'] = filtered_base
            result['tidally_filtered_pre_origin_baseline_m3s'] = filtered_base
            # These routes have no tidal forcing. This remains a separate target
            # statistic, not a claim to reproduce the provider's tidal filter.
            f_pred = predictions(filtered.times, filtered_base, chainage[site], lag,
                                 series[SITES[0]], means[SITES[0]], tribs, cases)
            result['tidally_filtered'] = {}
            for name, (start, end) in WINDOWS.items():
                score = old.score(filtered.times, filtered.values, f_pred, start, end, filtered_base, 3600)
                score['change_from_zero_transit'] = comparisons(score)
                result['tidally_filtered'][name] = score
            arrays[site + '_filtered_times'] = filtered.times
            arrays[site + '_filtered_observed_m3s'] = filtered.values
            for name, values in f_pred.items():
                arrays[f'{site}_filtered_{name}_m3s'] = values
        results[site] = result
    ledgers = {}
    for reach, upstream, downstream in zip(MISSING, SITES[:-1], SITES[1:]):
        lateral = {name: values for name, at, values, _ in tribs if chainage[upstream] < at <= chainage[downstream]}
        inputs = {upstream: series[upstream], **lateral}
        ledgers[reach] = {'upstream_site': upstream, 'downstream_site': downstream,
            'length_m': chainage[downstream] - chainage[upstream], 'measured_lateral_boundaries': list(lateral),
            'control_volume': 'Mainstem reach plus tributary reaches from their gauged boundaries to the confluences.',
            'missing_flux_or_storage_terms': MISSING[reach],
            'windows': {name: ledger.covered_volume(inputs, {downstream: series[downstream]}, start, end)
                        for name, (start, end) in WINDOWS.items()}}
    after = {name: sha(data / name) for name in DATA_FILES}
    if before != after:
        raise ValueError('Frozen inputs changed during the diagnostic')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    report = {'schema': 1, 'experiment': 'covered-volume river budget and preregistered tributary-transit hindcast',
        'analysis_stage': 'exploratory_component_ablation_after_phase1' if component_ablation else 'preregistered_primary',
        'origin': ORIGIN, 'geometry_cutoff': GEOMETRY_CUTOFF, 'windows': WINDOWS,
        'element_m': element_m, 'source_sha256': before, 'transit_plan_sha256': sha(transit_plan),
        'code_sha256': {str(p.relative_to(ROOT)): sha(p) for p in
                       (Path(__file__), HERE / 'ledger.py', HERE / 'transit.py', HERE.parent / 'river_operations/run.py')},
        'source_quality': source_info, 'transit_cases': plan, 'channel_shapes': shapes,
        'ledgers': ledgers, 'gauges': results,
        'quality_policy': 'Raw USGS estimated flags masked before baselines, forcing and scoring; provisional readings retained; no interpolation across a missing native step (maximum 1.5 cadence). Every predictor shares each scoring cohort.',
        'comparison_to_archived_diagnostic': 'Old benchmark remains unchanged. These stricter quality/gap cohorts are recomputed for every case, so do not subtract archived old scores from new scores.',
        'limitations': [
            'Future measured releases and tributaries are known forcing; this is not an as-issued forecast.',
            'The residual is unresolved storage, missing flux and measurement error, not a fitted diversion or proof of budget closure.',
            'Tributary gauge-to-mouth channels are included in the accounting control volume; all fluxes use the same clock.',
            'Historical Gridley geometry is an old upstream proxy; scenarios are sensitivity assumptions, not calibrated delays or probabilities.',
            'Only Feather, Bear and American transit is varied; other tributary transit remains unmeasured and set to zero in every comparator.',
            'Pure time translation omits attenuation, backwater and variable storage and is not solute travel/dispersion.',
            'Native filtered Freeport observations are a separate verification statistic; the model has no tidal dynamics and no equivalent provider tidal filter is claimed.',
            'Static November geometry postdates the event; channel fits and all baseline forcing remain pre-origin.',
            'Latest revised observations are used; historical real-time receipt and revision provenance is unavailable.',
            'No scenario is selected as best for production from these event outcomes.']}
    if component_ablation:
        report['component_ablation'] = component_declaration
        report['network_ledger'] = network_ledger(series, tribs)
        report['code_sha256']['tools/validation/river_budget/component_ablation.toml'] = sha(HERE / 'component_ablation.toml')
        report['limitations'].append('Component tests and the direct exterior-boundary ledger were added after inspecting the primary results. They diagnose this event and are not independent confirmation or a new calibration.')
    (output / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('region', 'data', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--transit-plan', type=Path, required=True)
    parser.add_argument('--element-m', type=float, default=1000)
    parser.add_argument('--component-ablation', action='store_true')
    args = parser.parse_args()
    report = run(args.region, args.data, args.output, args.transit_plan, args.element_m,
                 component_ablation=args.component_ablation)
    print(json.dumps({'gauges': list(report['gauges']), 'ledgers': list(report['ledgers']),
                      'cases': list(report['transit_cases']['cases'])}))
