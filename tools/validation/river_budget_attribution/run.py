"""Reproduce upper-Sacramento boundary attribution without fitted source terms."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'python'))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bypass = load_module('attribution_bypass', HERE.parent / 'river_operations/bypass.py')
causal = load_module('attribution_causal', HERE.parent / 'river_causal/run.py')
base, ledger = bypass.base, bypass.ledger
CASES = {
    'original': {},
    'colusa_big_notch': {'CDR': 1, 'RCS': -1, 'FWB': -1},
    'sutter_upstream_boundary': {'CDR': 1, 'RCS': -1, 'FWB': -1, 'BSL': 1},
}


def validate_cases(cases):
    """No outlet proxy, duplicated catchment or unmaintained rating can sneak in."""
    if cases != CASES:
        raise ValueError('Only the declared independent boundaries are permitted; no residual, outlet proxy, TIS or duplicate tributary')


def compare(series, extra, start, end):
    """Preserve old support and compare every new case on one BSL intersection."""
    if set(extra) != {'CDR', 'RCS', 'FWB', 'BSL'}:
        raise ValueError('Exactly the four verified boundary sources are required')
    prior = bypass.compare(series, extra, CASES['colusa_big_notch'], start, end)
    matched = {name: bypass.compare(series, extra, terms, start, end, support_extra=tuple(extra))
               for name, terms in CASES.items()}
    old = matched['colusa_big_notch']
    new = matched['sutter_upstream_boundary']
    seconds = new['covered_hours'] * 3600
    difference = (new['changed_residual_m3']['wilkins_verona'] - old['changed_residual_m3']['wilkins_verona']) if seconds else None
    bsl_volume = new['boundary_volume_covered_m3']['BSL']
    return {'prior_support_colusa_big_notch': prior, 'all_cases_matched_to_bsl': matched,
        'covered_hours_lost_to_bsl': prior['covered_hours'] - new['covered_hours'],
        'bsl_volume_on_common_support_m3': bsl_volume,
        'bsl_equivalent_mean_m3s': bsl_volume / seconds if seconds else None,
        'attribution_identity_error_m3': difference - bsl_volume if seconds else None,
        'meaning': 'Exactly the added upstream boundary volume; not measured Sutter outlet flow, inferred diversion, forecast improvement or complete storage closure.'}


def stage_series(rows, station, start, end):
    """Strict stage identity/quality, without importing a discharge rating."""
    from fdmr_adapters.cdec import to_utc
    values, conflicts, flags = {}, set(), Counter()
    for row in rows:
        if (row.get('stationId') != station or row.get('SENSOR_NUM') != 1
                or row.get('units') != 'FEET' or row.get('durCode') != 'E'):
            raise ValueError('Stage requires the expected station, sensor1, event duration and feet')
        time = to_utc(row['date'])
        if not start <= time <= end:
            continue
        flag = row.get('dataFlag')
        flags[str(flag)] += 1
        try:
            height = float(row.get('value'))
        except (ValueError, TypeError):
            height = np.nan
        unflagged = flag is None or flag == [] or isinstance(flag, str) and not flag.strip()
        if not unflagged or not np.isfinite(height) or height in (-9999, -9998, -9997):
            height = np.nan
        else:
            height *= .3048
        if time in values and not (values[time] == height or np.isnan(values[time]) and np.isnan(height)):
            conflicts.add(time)
        values[time] = height
    for time in conflicts:
        values[time] = np.nan
    times = np.array(sorted(values), float)
    heights = np.array([values[t] for t in times], float)
    cadence = float(np.median(np.diff(times))) if len(times) > 1 else 900.
    if not len(times):
        times, heights = np.array([start, end]), np.array([np.nan, np.nan])
    return ledger.Series(times, heights, min(1.5 * cadence, 3600.)), {
        'station': station, 'rows': len(values), 'finite_rows': int(np.isfinite(heights).sum()),
        'conflicting_duplicate_times': len(conflicts), 'flags': dict(flags),
        'units': 'm, source station datum', 'no_discharge_or_storage_inferred': True}


def stage_change(series, start, end):
    times = np.unique(np.r_[start, series.times[(series.times > start) & (series.times < end)], end])
    values = ledger.sample(series, times)
    valid = np.isfinite(values[:-1]) & np.isfinite(values[1:]) & (np.diff(times) <= series.max_gap_s)
    delta = np.diff(values)[valid]
    finite = values[np.isfinite(values)]
    return {'covered_hours': float(np.diff(times)[valid].sum() / 3600),
        'signed_sum_of_covered_temporal_changes_m': float(delta.sum()) if len(delta) else None,
        'sum_absolute_covered_temporal_changes_m': float(np.abs(delta).sum()) if len(delta) else None,
        'min_stage_m_own_datum': float(finite.min()) if len(finite) else None,
        'max_stage_m_own_datum': float(finite.max()) if len(finite) else None,
        'interpretation': 'Temporal differences at this station only; gaps excluded, not a whole-window endpoint change or storage volume.'}


def edge_exposure(series, start, end, delays_hours):
    """Prespecified source support/edge sensitivity, never target fitting."""
    if list(delays_hours) != [0, 6, 12, 24, 48, 72]:
        raise ValueError('Preserve every declared delay; none is selected from outcomes')
    shifted = {str(hours): ledger.Series(series.times + hours*3600, series.values, series.max_gap_s)
               for hours in delays_hours}
    common = ledger.covered_volume(shifted, {'unshifted': series}, start, end)
    volumes = common['boundary_volume_covered_m3']
    return {k: common[k] for k in ('covered_hours', 'window_hours', 'covered_intervals_utc_seconds')} | {
        'delays_hours': delays_hours,
        'source_volume_covered_m3': {hours: volumes[hours] for hours in shifted},
        'shifted_minus_unshifted_volume_m3': {hours: volumes[hours] - volumes['unshifted'] if volumes[hours] is not None else None for hours in shifted},
        'meaning': 'All assumed translations share the same source support. These are window-edge exposures, not measured travel bounds, outlet flow or a shifted water ledger.'}


def chord_km(a, b):
    """Great-circle separation: a spatial lower bound, not channel length."""
    lon1, lat1, lon2, lat2 = np.radians([*a, *b])
    h = np.sin((lat2-lat1)/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
    return float(6371.0088 * 2 * np.arcsin(np.sqrt(h)))


def run(april, bypass_observations, observations, output, plan_path=HERE / 'plan.json'):
    april, bypass_observations, observations, output, plan_path = map(Path, (april, bypass_observations, observations, output, plan_path))
    if output.exists():
        raise FileExistsError('Preserve prior evidence; choose a new output directory')
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    validate_cases(plan['primary_cases'])
    if (json.loads((observations / 'declaration.json').read_text())['plan_sha256'] != base.sha(plan_path)
            or base.sha(bypass_observations / 'manifest.json') != plan['prior_bypass_manifest_sha256']
            or base.sha(HERE.parent / 'river_causal/plan.json') != plan['prior_causal_plan_sha256']):
        raise ValueError('Frozen plan/source declaration mismatch')
    original, original_quality, april_hashes = bypass.original_april(april)
    raw, old_manifest = bypass.load_raw(bypass_observations)
    new_raw, manifest = bypass.load_raw(observations)
    reports, quality = {}, {}
    for name, bounds in plan['windows_utc'].items():
        start, end = map(bypass.epoch, bounds)
        period = 'november' if name.startswith('november') else 'april'
        series, source_quality = (original, original_quality) if period == 'april' else causal.raw_period(raw, period, start, end)
        extra, extra_quality = {}, {}
        for station in ('CDR', 'RCS', 'FWB'):
            extra[station], extra_quality[station] = bypass.source_series(raw.get(period + ':' + station, []), 'cdec', station, start, end)
        # Retain all fetch padding for the separately declared translation support check.
        first, last = plan['fetch_periods_cdec_pst'][period]
        padding_start, padding_end = map(bypass.epoch, (first + 'T08:00:00Z', last + 'T08:00:00Z'))
        bsl, extra_quality['BSL'] = bypass.source_series(new_raw.get(period + ':BSL:20', []), 'cdec', 'BSL', padding_start, padding_end)
        extra['BSL'] = bsl
        observed = compare(series, extra, start, end)
        stages = {}
        for station in ('BSL', 'TIS', 'LNB', 'SB1', 'SB2', 'SB3'):
            s, info = stage_series(new_raw.get(period + ':' + station + ':1', []), station, start, end)
            stages[station] = {'quality': info, 'changes': stage_change(s, start, end)}
        tis, tis_quality = bypass.source_series(new_raw.get(period + ':TIS:20', []), 'cdec', 'TIS', start, end)
        reports[name] = {'budget': observed, 'bsl_edge_exposure': edge_exposure(bsl, start, end,
            plan['travel_and_edges']['declared_delay_sensitivities_hours']), 'stage_diagnostics': stages,
            'excluded_tisdale_discharge': {'quality': tis_quality, 'reason': plan['topology']['TIS'],
                                          'numeric_rows_not_used_in_any_ledger': int(np.isfinite(tis.values).sum())}}
        quality[name] = {'original': source_quality, 'extra': extra_quality}
    if april_hashes != {p: base.sha(april / p) for p in base.DATA_FILES}:
        raise ValueError('Frozen April data changed during attribution')
    bypass.load_raw(observations)
    bypass.load_raw(bypass_observations)
    code = [Path(__file__), HERE / 'fetch.py', HERE.parent / 'river_operations/bypass.py',
            HERE.parent / 'river_budget/run.py', HERE.parent / 'river_budget/ledger.py', HERE.parent / 'river_causal/run.py']
    result = {'schema': 1, 'plan': plan, 'plan_sha256': base.sha(plan_path),
        'april_source_sha256': april_hashes, 'prior_bypass_manifest': old_manifest,
        'new_observation_manifest': manifest, 'code_sha256': {str(p.relative_to(ROOT)): base.sha(p) for p in code},
        'source_quality': quality, 'windows': reports,
        'bsl_to_old_outlet_gauge_spatial_lower_bound_km': chord_km(
            plan['travel_and_edges']['bsl_coordinates_lon_lat'], plan['travel_and_edges']['sacramento_slough_outlet_gauge_lon_lat']),
        'minimum_arrival_time_hours': None,
        'arrival_time_reason': 'No independently established maximum material velocity or hydraulic celerity. No zero-transit assumption is made by the expanded-volume ledger.',
        'status': 'unresolved_expanded_budget_no_production_change'}
    output.mkdir(parents=True)
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('april', 'bypass_observations', 'observations', 'output'):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    report = run(args.april, args.bypass_observations, args.observations, args.output)
    print(json.dumps({'output': str(args.output), 'plan_sha256': report['plan_sha256']}))
