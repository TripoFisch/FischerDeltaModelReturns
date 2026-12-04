"""Signed observed bypass ablations; no residual-derived flow or calibration."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'python'))
spec = importlib.util.spec_from_file_location('bypass_base', HERE.parent / 'river_budget/run.py')
base = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)
ledger = base.ledger
CFS = .028316846592
NAMES = ('11390500', 'feather_below_yuba', 'bear', '11425500', 'american', '11447650')


def epoch(value):
    date = datetime.fromisoformat(value)
    if date.tzinfo is None:
        raise ValueError('Timezone required')
    return date.timestamp()


def source_series(rows, source, site, start, end, *, sensor=20):
    """Reject flags/sentinels/conflicts without dropping invalid support knots."""
    if source == 'usgs' and len({r.get('time_series_id') for r in rows}) > 1:
        raise ValueError('Multiple USGS sensor series require explicit selection')
    values, flags, statuses = {}, Counter(), Counter()
    invalid, conflicts = 0, set()
    for row in rows:
        if source == 'cdec':
            if row.get('stationId') != site or row.get('SENSOR_NUM') != sensor:
                raise ValueError('Unexpected CDEC station/sensor')
            if row.get('units') != 'CFS' or row.get('durCode') != 'E':
                raise ValueError('CDEC event flow in CFS required')
            from fdmr_adapters.cdec import to_utc
            t = to_utc(row['date'])
            flag, status = row.get('dataFlag'), None
        elif source == 'usgs':
            if (row.get('monitoring_location_id') != 'USGS-' + site
                    or row.get('parameter_code') != '00060'
                    or row.get('statistic_id') != '00011'
                    or row.get('unit_of_measure') != 'ft^3/s'):
                raise ValueError('Unexpected USGS discharge identity/units/statistic')
            t = epoch(row['time'])
            flag, status = row.get('qualifier'), row.get('approval_status')
        else:
            raise ValueError('Unknown source')
        if not start <= t <= end:
            continue
        flags[str(flag)] += 1
        statuses[str(status)] += 1
        raw = row.get('value')
        try:
            q = float(raw)
        except (ValueError, TypeError):
            q = np.nan
        valid_flag = flag is None or flag == [] or (isinstance(flag, str) and not flag.strip())
        if not valid_flag or not np.isfinite(q) or q in (-9999, -9998, -9997):
            q = np.nan
            invalid += 1
        else:
            q *= CFS
        if t in values and not (values[t] == q or (np.isnan(values[t]) and np.isnan(q))):
            conflicts.add(t)
        values[t] = q
    for t in conflicts:
        values[t] = np.nan
    times = np.array(sorted(values), dtype=float)
    q = np.array([values[t] for t in times], dtype=float)
    spacing = float(np.median(np.diff(times))) if len(times) > 1 else 900.
    gap = min(spacing * 1.5, 3600.)
    if not len(times):
        times, q = np.array([start, end]), np.array([np.nan, np.nan])
    result = ledger.Series(times, q, gap)
    return result, {'source': source, 'site': site, 'raw_rows_in_window': sum(flags.values()),
        'flags': dict(flags), 'approval_status': dict(statuses), 'invalid_rows': invalid,
        'conflicting_duplicate_times': len(conflicts), 'finite_rows': int(np.isfinite(q).sum()),
        'signed_negative_rows': int((q < 0).sum()), 'native_median_spacing_s': spacing,
        'max_interpolation_gap_s': gap, 'finite_min_m3s': float(np.nanmin(q)) if np.isfinite(q).any() else None,
        'finite_max_m3s': float(np.nanmax(q)) if np.isfinite(q).any() else None}


def compare(series, extra, coefficients, start, end, *, support_extra=()):
    """Compare both boundary definitions on the exact same covered intervals.

    Verona is internal to the exterior volume and cancels algebraically. Extra
    fluxes all concern the upper reach. CDR/RCS expand its control volume rather
    than claiming a direct KLG observation.
    """
    if any(k not in extra or v not in (-1, 1) for k, v in coefficients.items()):
        raise ValueError('Known boundaries and unit signed coefficients required')
    selected = set(coefficients) | set(support_extra)
    if any(k not in extra for k in selected):
        raise ValueError('Unknown support boundary')
    common = ledger.covered_volume({**{n: series[n] for n in NAMES[:-1]},
                                    **{n: extra[n] for n in sorted(selected)}},
                                   {NAMES[-1]: series[NAMES[-1]]}, start, end)
    seconds = common['covered_hours'] * 3600
    v = common['boundary_volume_covered_m3']
    up = v[NAMES[0]] + v[NAMES[1]] + v[NAMES[2]] - v[NAMES[3]] if seconds else None
    down = v[NAMES[3]] + v[NAMES[4]] - v[NAMES[5]] if seconds else None
    correction = sum(sign * v[name] for name, sign in coefficients.items()) if seconds else None
    old = {'wilkins_verona': up, 'verona_freeport': down,
           'wilkins_freeport': up + down if seconds else None}
    new = {name: value + (correction if name != 'verona_freeport' else 0) if seconds else None
           for name, value in old.items()}
    exterior = (v[NAMES[0]] + v[NAMES[1]] + v[NAMES[2]] + v[NAMES[4]] - v[NAMES[5]]
                + correction) if seconds else None
    return {k: common[k] for k in ('start', 'end', 'covered_hours', 'window_hours', 'coverage_fraction',
                                  'covered_intervals_utc_seconds', 'boundary_volume_covered_m3')} | {
        'additional_boundary_coefficients': coefficients,
        'original_residual_m3': old, 'changed_residual_m3': new,
        'original_mean_residual_m3s': {k: q / seconds if seconds else None for k, q in old.items()},
        'changed_mean_residual_m3s': {k: q / seconds if seconds else None for k, q in new.items()},
        'absolute_mean_residual_reduction_m3s': {k: (abs(old[k]) - abs(new[k])) / seconds
                                               if seconds else None for k in old},
        'internal_boundary_cancellation_error_m3': new['wilkins_verona'] + new['verona_freeport'] - exterior
                                                   if seconds else None,
        'status': 'unresolved_budget' if seconds else 'no_common_coverage',
        'meaning': 'Positive residual = measured inflow minus outflow. Unresolved storage/laterals/error; not forecast error.'}


def load_raw(folder):
    folder = Path(folder)
    manifest = json.loads((folder / 'manifest.json').read_text())
    raw = {}
    for entry in manifest:
        if 'error' in entry:
            continue
        path = folder / entry['path']
        if base.sha(path) != entry['sha256']:
            raise ValueError('Source hash mismatch')
        data = json.loads(path.read_bytes())
        raw.setdefault(entry['logical_name'], []).extend(data if isinstance(data, list)
            else [f['properties'] for f in data.get('features', [])])
    return raw, manifest


def original_april(data):
    data = Path(data)
    reference = json.loads((HERE.parent / 'river_budget/results/primary.json').read_text())
    hashes = {p: base.sha(data / p) for p in base.DATA_FILES}
    if hashes != reference['source_sha256']:
        raise ValueError('April inputs differ from frozen experiment')
    flags = base.qualifiers([data / 'discharge.csv', data / 'bear/discharge.csv'])
    out, quality = {}, {}
    for name in ('11390500', '11425500', '11447650', '11446500'):
        out[name], quality[name] = base.read_series(data / 'observations.sqlite', 'usgs', name, flags)
    out['american'] = out.pop('11446500')
    for name, at, path, source, site in base.TRIBUTARIES:
        if name in ('feather_below_yuba', 'bear'):
            out[name], quality[name] = base.read_series(data / path, source, site, flags)
    return out, quality, hashes


def operations_summary(raw, start, end):
    from fdmr_adapters.cdec import to_utc
    report = {}
    for name, rows in raw.items():
        if ':operations' not in name:
            continue
        for sensor in sorted({r['SENSOR_NUM'] for r in rows}):
            use = [r for r in rows if r['SENSOR_NUM'] == sensor and start <= to_utc(r['date']) < end]
            if not use:
                continue
            values = [float(r['value']) for r in use if r.get('value') not in (None, -9999, -9998, -9997)]
            valid = [q for q in values if np.isfinite(q) and (0 <= q <= 100 if sensor >= 211 else True)]
            report[name + ':' + str(sensor)] = {'rows': len(use), 'physically_valid_values': len(valid),
                'invalid_values': len(use) - len(valid), 'units': sorted({r['units'] for r in use}),
                'min': min(valid, default=None), 'max': max(valid, default=None),
                'unique_valid_values': len(set(valid)),
                'warning': 'Gate positions/stage only, not converted to discharge; flat values may reflect sensor limitations.'}
    return report


def run(april_data, observations, output, plan_path=HERE / 'bypass_plan.json'):
    output, observations, plan_path = map(Path, (output, observations, plan_path))
    if output.exists():
        raise FileExistsError('Retain prior experiment; choose a new output directory')
    plan = json.loads(plan_path.read_text())
    declaration = json.loads((observations / 'declaration.json').read_text())
    if declaration['plan_sha256'] != base.sha(plan_path) or plan['schema'] != 1:
        raise ValueError('Plan changed after source acquisition')
    raw, manifest = load_raw(observations)
    april, april_quality, hashes = original_april(april_data)
    reports, source_quality, operations = {}, {}, {}
    for name, bounds in plan['windows_utc'].items():
        start, end = map(epoch, bounds)
        period = 'november' if name == 'independent_november' else 'april'
        extra, quality = {}, {}
        for station in ('CDR', 'RCS', 'FRE', 'FWB'):
            extra[station], quality[station] = source_series(raw.get(period + ':' + station, []),
                'cdec', station, start, end)
        if period == 'april':
            series = april
        else:
            series = {}
            for key, site in (('11390500', '11390500'), ('11425500', '11425500'),
                              ('11447650', '11447650'), ('bear', '11424000'), ('american', '11446500')):
                rows = [row for logical, rs in raw.items() if logical.startswith(period + ':' + site + ':') for row in rs]
                series[key], quality[key] = source_series(rows, 'usgs', site, start, end)
            series['feather_below_yuba'], quality['feather_below_yuba'] = source_series(
                raw.get('november:FSB', []), 'cdec', 'FSB', start, end)
        pairs = {case: compare(series, extra, terms, start, end)
                 for case, terms in plan['direct_boundary_cases'].items()}
        eligible = [case for case, result in pairs.items() if result['covered_hours'] > 0]
        support = sorted({station for case in eligible for station in plan['direct_boundary_cases'][case]})
        shared = {case: compare(series, extra, plan['direct_boundary_cases'][case], start, end,
                               support_extra=support) for case in eligible}
        reports[name] = {'pairwise_matched_support': pairs, 'all_available_case_common_support': shared,
                         'excluded_no_coverage_cases': sorted(set(pairs) - set(eligible)),
                         'common_support_stations': support}
        source_quality[name] = quality
        operations[name] = operations_summary(raw, start, end)
    report = {'schema': 1, 'plan': plan, 'plan_sha256': base.sha(plan_path), 'declaration': declaration,
        'april_source_sha256': hashes, 'april_source_quality': april_quality,
        'source_manifest': manifest, 'source_quality': source_quality, 'windows': reports,
        'operations_context': operations,
        'sacramento_weir_daily_rows': {p: len(raw.get(p + ':sacramento_weir_daily', [])) for p in ('april', 'november')},
        'code_sha256': {str(p.relative_to(HERE.parent)): base.sha(p) for p in
                       (Path(__file__), HERE / 'bypass_fetch.py', HERE.parent / 'river_budget/ledger.py',
                        HERE.parent / 'river_budget/run.py')},
        'limitations': ['CDR minus RCS is an expanded control volume, never direct measured KLG flow.',
            'FRE and Sacramento Weir missing records are not zero; no inferred zero from gate positions or river stage.',
            'Sutter/Natomas inflows, withdrawals/returns, expanded drain and river storage remain unidentified.',
            'FWB values below500cfs are explicitly uncertain in provider metadata; retain rather than calibrate them.',
            'Retrospective observations and observed future boundaries: no forecast or travel-time skill conclusion.',
            'Old1987-1998 Gridley geometry remains unpromoted; no physics or production routing change.']}
    output.mkdir(parents=True)
    (output / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('april_data', type=Path)
    parser.add_argument('observations', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = run(args.april_data, args.observations, args.output)
    print(json.dumps({'plan_sha256': result['plan_sha256'], 'windows': list(result['windows'])}))
