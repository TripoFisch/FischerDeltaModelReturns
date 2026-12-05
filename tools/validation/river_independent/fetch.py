"""Freeze public observations for an independently selected river cohort.

This downloads the entire declared calendar range, not model-selected winners.
Raw bytes and pagination are retained; no scoring is performed here.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from urllib.parse import urlencode, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'python'))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    out = importlib.util.module_from_spec(spec)
    sys.modules[name] = out
    spec.loader.exec_module(out)
    return out


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(output, plan_path=HERE / 'selection_plan.json'):
    cache_module = module('independent_raw_cache', HERE.parent / 'river_operations/fetch_observations.py')
    output, plan_path = Path(output), Path(plan_path)
    output.mkdir(parents=True, exist_ok=True)
    plan = json.loads(plan_path.read_text())
    declaration = {'plan': plan, 'plan_sha256': sha(plan_path),
                   'download_started_utc': datetime.now(timezone.utc).isoformat()}
    receipt = output / 'declaration.json'
    if receipt.exists():
        if json.loads(receipt.read_text())['plan_sha256'] != declaration['plan_sha256']:
            raise ValueError('Existing source cache belongs to another selection plan')
    else:
        receipt.write_text(json.dumps(declaration, indent=2) + '\n')
    cache = cache_module.RawCache(output)
    records = []
    base = 'https://api.waterdata.usgs.gov/ogcapi/v0'
    for site in plan['usgs_sites']:
        url = base + '/collections/continuous/items?' + urlencode({
            'f': 'json', 'limit': 10000, 'monitoring_location_id': 'USGS-' + site,
            'parameter_code': '00060', 'time': plan['download_start_utc'] + '/' + plan['download_end_utc']})
        count = 0
        for page in range(50):
            if urlsplit(url).hostname != 'api.waterdata.usgs.gov':
                raise ValueError('Unexpected pagination host')
            data = cache.get_json(url)
            count += len(data.get('features', []))
            records.append({'source': 'usgs', 'site': site, 'url': url, 'page': page})
            url = next((link['href'] for link in data.get('links', []) if link.get('rel') == 'next'), None)
            if not url:
                break
        else:
            raise ValueError('Unexpected continuous-data pagination')
        print(json.dumps({'source': 'usgs', 'site': site, 'rows': count}), flush=True)
    start, stop = (datetime.fromisoformat(plan[k].replace('Z', '+00:00')) for k in
                   ('download_start_utc', 'download_end_utc'))
    for site in plan['cdec_sites']:
        date = start - timedelta(days=1)  # CDEC dates use its documented local clock.
        while date < stop:
            end = min(stop + timedelta(days=1), date + timedelta(days=14))
            url = 'https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?' + urlencode({
                'Stations': site, 'SensorNums': 20, 'dur_code': 'E',
                'Start': date.strftime('%Y-%m-%d'), 'End': end.strftime('%Y-%m-%d')})
            data = cache.get_json(url)
            records.append({'source': 'cdec', 'site': site, 'url': url})
            print(json.dumps({'source': 'cdec', 'site': site, 'start': date.date().isoformat(), 'rows': len(data)}), flush=True)
            date = end
    index = {'plan_sha256': sha(plan_path), 'raw_manifest_sha256': sha(output / 'raw_manifest.json'),
             'records': records, 'completed_utc': datetime.now(timezone.utc).isoformat()}
    (output / 'index.json').write_text(json.dumps(index, indent=2) + '\n')
    return index


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--plan', type=Path, default=HERE / 'selection_plan.json')
    args = parser.parse_args()
    fetch(args.output, args.plan)
