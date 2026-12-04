"""Freeze stage values only after the storage declaration; preserve source bytes."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('storage_raw_cache', HERE.parent / 'river_operations/fetch_observations.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(april, output, plan_path=HERE / 'plan.json'):
    april, output, plan_path = map(Path, (april, output, plan_path))
    output.mkdir(parents=True, exist_ok=True)
    plan = json.loads(plan_path.read_text())
    declaration = output / 'declaration.json'
    if declaration.exists():
        if json.loads(declaration.read_text())['plan_sha256'] != sha(plan_path):
            raise ValueError('Declaration changed after acquisition')
    else:
        declaration.write_text(json.dumps({'plan_sha256': sha(plan_path), 'plan': plan,
            'before_stage_download_at_utc': datetime.now(UTC).isoformat()}, indent=2) + '\n', newline='\n')
    prior = HERE / plan['prior_budget']
    if sha(prior) != plan['prior_budget_sha256']:
        raise ValueError('Prior budget changed')
    expected = json.loads(prior.read_text())['april_source_sha256']
    for name in ('observations.sqlite', 'river_geometry.json'):
        if sha(april / name) != expected[name]:
            raise ValueError('Frozen April source changed: ' + name)
    geometry = json.loads((april / 'river_geometry.json').read_text())
    begin = old.epoch(plan['width_source']['measurement_start_inclusive_utc'])
    end = old.epoch(plan['width_source']['measurement_end_exclusive_utc'])
    with sqlite3.connect((april / 'observations.sqlite').resolve().as_uri() + '?mode=ro&immutable=1', uri=True) as db:
        widths = {site: db.execute('SELECT t,flow,area,width,velocity FROM channel_measurements '
            'WHERE source=? AND site=? AND t>=? AND t<? ORDER BY t', ('usgs', site, begin, end)).fetchall()
                  for site in plan['width_source']['sites']}
    cache = old.RawCache(output / 'stage')
    for period, (start, stop) in {'april': ('2026-04-04T07:00:00Z', '2026-04-27T07:00:00Z'),
                                'november': ('2026-11-16T08:00:00Z', '2026-12-02T08:00:00Z')}.items():
        for site, source in plan['stage_sources'].items():
            for parameter in sorted({source['parameter_code'], '00065'}):
                url = 'https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?' + urlencode({
                    'f': 'json', 'limit': 10000, 'monitoring_location_id': 'USGS-' + site,
                    'parameter_code': parameter, 'time': start + '/' + stop})
                pages, count = 0, 0
                while url:
                    page = cache.get_json(url)
                    if page.get('type') != 'FeatureCollection' or not isinstance(page.get('features'), list):
                        raise ValueError('Invalid USGS collection response')
                    count += len(page['features'])
                    pages += 1
                    if pages > 10:
                        raise ValueError('Unexpected pagination')
                    url = next((r['href'] for r in page.get('links', []) if r.get('rel') == 'next'), None)
                print(json.dumps({'period': period, 'site': site, 'parameter': parameter, 'rows': count}), flush=True)
    data = {'schema': 1, 'plan_sha256': sha(plan_path), 'prior_budget_sha256': sha(prior),
        'april_source_sha256': {n: sha(april / n) for n in ('observations.sqlite', 'river_geometry.json')},
        'geometry_built': geometry['built'], 'gauges_m': geometry['gauges_m'],
        'width_columns': ['time_utc_seconds', 'flow_m3s', 'area_m2', 'width_m', 'velocity_ms'],
        'width_measurements': widths, 'stage_manifest': cache.manifest}
    (output / 'data.json').write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', newline='\n')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('april', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.april, args.output)
