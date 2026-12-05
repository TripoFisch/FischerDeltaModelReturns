"""Classify immutable raw support gaps without imputing or scoring a model."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def epoch(text):
    value = datetime.fromisoformat(text.replace('Z', '+00:00'))
    if value.tzinfo is None:
        raise ValueError('UTC or explicit offset required')
    return int(value.timestamp())


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat().replace('+00:00', 'Z')


def classify(row, source, site):
    if source == 'cdec':
        if (row.get('stationId') != site or row.get('SENSOR_NUM') != 20
                or row.get('durCode') != 'E' or row.get('units') != 'CFS'):
            raise ValueError('Unexpected CDEC sensor/units')
        t = int(datetime.strptime(row['date'], '%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp()) + 28800
        flag = row.get('dataFlag')
    else:
        if (row.get('monitoring_location_id') != 'USGS-' + site or row.get('parameter_code') != '00060'
                or row.get('statistic_id') != '00011' or row.get('unit_of_measure') != 'ft^3/s'):
            raise ValueError('Unexpected USGS sensor/units')
        t, flag = epoch(row['time']), row.get('qualifier')
    try:
        value = float(row.get('value'))
    except (ValueError, TypeError):
        value = math.nan
    if not (flag is None or flag == [] or isinstance(flag, str) and not flag.strip()):
        reason = 'rejected_flag:' + str(flag)
    elif not math.isfinite(value):
        reason = 'nonfinite_provider_value'
    elif value in (-9999, -9998, -9997):
        reason = 'provider_sentinel:' + str(int(value))
    else:
        reason = 'finite'
    return t, value, reason


def audit(folder):
    folder = Path(folder)
    index, declaration = read(folder / 'index.json'), read(folder / 'declaration.json')
    if index['plan_sha256'] != declaration['plan_sha256']:
        raise ValueError('Source declaration/index disagree')
    if sha(folder / 'raw_manifest.json') != index['raw_manifest_sha256']:
        raise ValueError('Raw manifest changed')
    manifest = {entry['url']: entry for entry in read(folder / 'raw_manifest.json')}
    plan = declaration['plan']
    start, end = (epoch(plan[k]) for k in ('download_start_utc', 'download_end_utc'))
    result = {'source_index_sha256': sha(folder / 'index.json'),
        'source_manifest_sha256': sha(folder / 'raw_manifest.json'),
        'source_plan_sha256': index['plan_sha256'], 'start_utc': utc(start), 'end_exclusive_utc': utc(end),
        'step_s': 900, 'stations': {}}
    for site in ('FSB', '11425500', '11390500', '11424000'):
        records = [r for r in index['records'] if r['site'] == site]
        by_time, chunks, series_ids = {}, [], set()
        duplicates, conflicts = 0, set()
        for i, record in enumerate(records):
            receipt = manifest[record['url']]
            path = folder / receipt['path']
            if sha(path) != receipt['sha256']:
                raise ValueError('Raw source changed: ' + str(path))
            raw = read(path)
            if record['source'] == 'usgs':
                next_url = next((l['href'] for l in raw.get('links', []) if l.get('rel') == 'next'), None)
                expected = records[i + 1]['url'] if i + 1 < len(records) else None
                if next_url != expected:
                    raise ValueError('USGS pagination receipt is incomplete or differs')
                rows = [f['properties'] for f in raw['features']]
            else:
                rows = raw
            times = []
            for row in rows:
                t, value, reason = classify(row, record['source'], site)
                times.append(t)
                if record['source'] == 'usgs':
                    series_ids.add(row.get('time_series_id'))
                if t in by_time:
                    duplicates += 1
                    previous, previous_reason = by_time[t]
                    if not ((previous == value or math.isnan(previous) and math.isnan(value)) and previous_reason == reason):
                        conflicts.add(t)
                by_time[t] = (value, reason)
            chunks.append({'raw_path': receipt['path'], 'sha256': receipt['sha256'], 'rows': len(rows),
                'minimum_utc': utc(min(times)) if times else None, 'maximum_utc': utc(max(times)) if times else None,
                'url': record['url']})
        if len(series_ids) > 1:
            raise ValueError('Multiple USGS time series require explicit selection')
        counts, runs = Counter(), []
        for t in range(start, end, 900):
            reason = 'conflicting_duplicate' if t in conflicts else by_time.get(t, (None, 'absent_provider_record'))[1]
            counts[reason] += 1
            if reason == 'finite':
                continue
            if runs and runs[-1]['last_epoch'] + 900 == t and runs[-1]['reason'] == reason:
                runs[-1]['last_epoch'] = t
                runs[-1]['knots'] += 1
            else:
                runs.append({'first_epoch': t, 'last_epoch': t, 'reason': reason, 'knots': 1})
        for run in runs:
            run['start_utc'], run['last_missing_knot_utc'] = utc(run.pop('first_epoch')), utc(run.pop('last_epoch'))
            run['unknown_native_knot_hours'] = run['knots'] / 4
        result['stations'][site] = {'native_knot_counts': dict(counts), 'missing_runs': runs,
            'off_grid_raw_timestamps': sum(t % 900 != 0 for t in by_time), 'raw_duplicates': duplicates,
            'conflicting_duplicates': len(conflicts), 'usgs_time_series_ids': sorted(series_ids),
            'raw_chunks': chunks, 'pagination_verified': bool(series_ids),
            'meaning': 'Exact raw-knot support under the unchanged strict quality rule; absence is not proof of a physical sensor outage.'}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observations_root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Preserve prior audit; use a new output')
    report = {'schema': 1, 'audited_at_utc': datetime.now(timezone.utc).isoformat(),
        'code_sha256': sha(__file__), 'cohorts': {name: audit(args.observations_root / name)
            for name in ('independent', 'independent-winter')},
        'limitations': ['No source values changed, imputed or promoted from estimated to measured.',
            'API records are a retrospective provider snapshot; an absent record is not a proven instrument outage.',
            'CDEC clock follows the existing fixed-PST adapter; exact grid checks do not independently verify the absolute clock.',
            'Native raw support is distinct from interpolated/delayed forcing and filtered model support.']}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'sha256': sha(args.output), 'output': str(args.output)}))


if __name__ == '__main__':
    main()
