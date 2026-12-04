"""Freeze additional February observations and audited soil categories, before scoring."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'python'))
from fdmr_adapters import http  # noqa: E402


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


old = module(HERE.parent / 'runoff_storage/prepare.py', 'drainage_source_prepare')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(data, source):
    groups = Counter()
    names = Counter()
    for row in data['soils']['unsupported']:
        name = row['component']
        category = ('exposed_rock' if name in ('Rock outcrop', 'Rock land', 'Limestone rock land', 'Serpentine rock land') else
                    'water' if name == 'Water' else 'mined_land' if name == 'Mined land' else
                    'riverwash' if name == 'Riverwash' else 'unnamed' if name == 'Unnamed' else 'named_soil_missing_profile')
        groups[category] += row['weight']
        names[name] += row['weight']
    components = old.table(source / 'ssurgo/components.json')
    horizons = old.table(source / 'ssurgo/horizons.json')
    horizon_keys = {r['cokey'] for r in horizons}
    summary = json.loads((source / 'ssurgo/summary.json').read_bytes())
    points = Counter(r['mukey'] for r in summary['point_map_rows'])
    # Names can repeat within a mapunit. Component keys, not names, identify
    # horizon ownership; every component without horizons is unsupported.
    missing_horizons = sum(points[r['mukey']] / summary['point_count'] * float(r['comppct_r'] or 0) / 100
                           for r in components if r['cokey'] not in horizon_keys)
    return {'total_fraction': sum(groups.values()), 'categories_fraction': dict(groups),
            'components_fraction': dict(names), 'unsupported_area_without_horizon_rows_fraction': missing_horizons,
            'usable_but_truncated_profile_fraction': sum(p['weight'] for p in data['soils']['profiles'] if p['profile_truncated_before_limit']),
            'interpretation': ['SSURGO miscellaneous areas are land/soil mapping classes, not directly connected impervious fractions.',
                              'Exposed rock can transmit water through fractures; no rock runoff coefficient inferred from the name.',
                              'Water and mined land require storage/outlet/connectivity information; current CN remains an explicit unknown-area comparator.',
                              'No wrong-geometry StreamCat land-cover average is used.']}


def prepare(source, output):
    if output.exists():
        raise ValueError('prepared artifact must be new')
    plan_path = HERE / 'plan.json'
    plan = json.loads(plan_path.read_bytes())
    previous = HERE.parent / 'runoff_storage/results/inputs.json.gz'
    data = json.loads(gzip.decompress(previous.read_bytes()))
    assert data['plan_sha256'] == plan['previous_plan_sha256']
    v = plan['additional_transfer']
    # Record the plan fingerprint before the first acquisition of new gauge truth.
    source.mkdir(exist_ok=True, parents=True)
    frozen = source / 'plan-frozen.json'
    if not frozen.exists():
        frozen.write_text(json.dumps({'plan_sha256': sha(plan_path), 'frozen_at': int(time.time())}) + '\n', newline='\n')
    assert json.loads(frozen.read_bytes())['plan_sha256'] == sha(plan_path)
    url = 'https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?' + urlencode({
        'f': 'json', 'limit': 50000, 'monitoring_location_id': plan['gauge'], 'parameter_code': '00060',
        'time': '2026-01-31T07:00:00Z/2026-03-01T07:00:00Z'})
    raw_path = source / 'usgs-february-2026.json'
    if not raw_path.exists():
        payload = http.request(url, timeout=180)
        raw_path.write_bytes(payload)
        (source / 'usgs-february-2026.receipt.json').write_text(json.dumps({
            'url': url, 'fetched_at': int(time.time()), 'sha256': sha(raw_path)}, indent=2) + '\n', newline='\n')
    gauge = json.loads(raw_path.read_bytes())
    if any(r.get('rel') == 'next' for r in gauge.get('links', [])):
        raise ValueError('USGS pagination incomplete')
    rows = {r['t']: r for r in data['gauge_rows_cfs']}
    for feature in gauge['features']:
        row = feature['properties']
        if row.get('statistic_id') != '00011' or row.get('parameter_code') != '00060' or row.get('monitoring_location_id') != plan['gauge']:
            raise ValueError('wrong discharge series')
        t = old.stamp(row['time'])
        incoming = {'t': t, 'value': row['value'], 'qualifier': row.get('qualifier'), 'approval_status': row.get('approval_status')}
        if t not in rows:
            rows[t] = incoming  # preserve exact earlier January cohorts even if source revised overlaps
    existing_source = source.parent / 'runoff-storage-source'
    catchment = json.loads((ROOT / 'regions/sf-bay-delta/catchments.json').read_bytes())['catchments'][plan['catchment']]
    area = {'points': catchment['points'], 'radius_m': 1500., 'nearest': True}
    rains, pets = [], []
    for year in (2025, 2026):
        rains += old.gridmet(existing_source / f'gridmet-pr-{year}.nc', area, 'precipitation_amount')
        pets += old.gridmet(existing_source / f'gridmet-pet-{year}.nc', area, 'potential_evapotranspiration')
    start, end, spin = (old.stamp(v[k]) for k in ('start', 'end', 'spin_start'))
    rain, pet = old.hourly(rains, spin, end), old.hourly(pets, spin, end)
    if not np.isfinite(rain).all() or not np.isfinite(pet).all():
        raise ValueError('February initialization/evaluation weather incomplete')
    data['windows'].append({'name': v['name'], 'classification': 'new_calendar_transfer_before_gauge_acquisition',
        'start': start, 'end': end, 'requested_end': end, 'spin_start': spin, 'rain_mm': rain.tolist(),
        'pet_mm': pet.tolist(), 'forcing_tail_excluded_hours': 0})
    data['gauge_rows_cfs'] = list(rows.values())
    data['plan_sha256'] = sha(plan_path)
    data['previous_prepared_sha256'] = hashlib.sha256(gzip.decompress(previous.read_bytes())).hexdigest()
    data['coverage_audit'] = audit(data, existing_source)
    data['additional_sources'] = {p.name: sha(p) for p in source.iterdir() if p.is_file()}
    data['prepared_at_utc'] = datetime.now().astimezone().isoformat()
    output.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', newline='\n')
    print(json.dumps({'plan_sha256': data['plan_sha256'], 'data_sha256': sha(output),
                      'windows': len(data['windows']), 'coverage_audit': data['coverage_audit']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.source, args.output)
