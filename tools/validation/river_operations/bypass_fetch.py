"""Retain public bypass observations and source receipts without a live store.

Run after freezing bypass_plan.json. Existing bytes are hash-checked; failures
remain failures and are never converted to zero flow. Download concurrency is 1.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'python'))
from fdmr_adapters.http import request
from fdmr_adapters.usgs import api_key

USGS = 'https://api.waterdata.usgs.gov/ogcapi/v0'
CDEC = 'https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet'
PERIODS = {'april': ('2026-04-04', '2026-04-27'),
           'november': ('2026-11-16', '2026-12-02')}
STATIONS = ('CDR', 'RCS', 'FRE', 'FWB', 'FSB', 'WLK')  # WLK cross-checks the source clock against USGS.
USGS_SITES = ('11390500', '11425500', '11447650', '11424000', '11446500')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(folder, plan=HERE / 'bypass_plan.json'):
    folder, plan = Path(folder), Path(plan)
    folder.mkdir(parents=True, exist_ok=True)
    receipt = folder / 'declaration.json'
    declaration = {'plan_sha256': sha(plan), 'plan': json.loads(plan.read_text()),
                   'declared_before_source_download_at_utc': datetime.now(UTC).isoformat()}
    if receipt.exists():
        if json.loads(receipt.read_text())['plan_sha256'] != declaration['plan_sha256']:
            raise ValueError('Frozen declaration differs')
    else:
        receipt.write_text(json.dumps(declaration, indent=2) + '\n')
    manifest_path = folder / 'manifest.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    key = api_key()

    def get(url, logical_name):
        prior = next((r for r in manifest if r['url'] == url and 'error' not in r), None)
        if prior:
            path = folder / prior['path']
            if sha(path) != prior['sha256']:
                raise ValueError('Retained source hash mismatch')
            return json.loads(path.read_bytes())
        headers = {'X-Api-Key': key} if key and urlsplit(url).hostname == 'api.waterdata.usgs.gov' else {}
        entry = {'url': url, 'logical_name': logical_name, 'fetched_at_utc': datetime.now(UTC).isoformat()}
        try:
            reply_headers = {}
            raw = request(url, headers=headers, timeout=25, retries=1, max_wait_s=3,
                          reply_headers=reply_headers)
            data = json.loads(raw)
            path = hashlib.sha256(url.encode()).hexdigest() + '.json'
            (folder / path).write_bytes(raw)
            entry.update(path=path, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                         last_modified=reply_headers.get('last-modified'))
        except (OSError, ValueError) as exc:
            entry['error'] = type(exc).__name__ + ': ' + str(exc)
            data = None
        manifest.append(entry)
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
        print(json.dumps({k: entry[k] for k in ('logical_name', 'bytes', 'error') if k in entry}), flush=True)
        return data

    for period, (start, end) in PERIODS.items():
        for station in STATIONS:
            get(CDEC + '?' + urlencode({'Stations': station, 'SensorNums': 20, 'dur_code': 'E',
                                        'Start': start, 'End': end}), period + ':' + station)
        for station, sensors in (('KLG', ','.join(map(str, range(211, 221)))),
                                  ('FRE', '1'), ('FWU', '1'), ('FWD', '1'), ('SSW', '1')):
            get(CDEC + '?' + urlencode({'Stations': station, 'SensorNums': sensors, 'dur_code': 'E',
                                        'Start': start, 'End': end}), period + ':' + station + ':operations')
    for site in USGS_SITES:
        url = USGS + '/collections/continuous/items?' + urlencode({
            'f': 'json', 'limit': 10000, 'monitoring_location_id': 'USGS-' + site,
            'parameter_code': '00060', 'time': '2026-11-16T08:00:00Z/2026-12-02T08:00:00Z'})
        for page in range(20):
            data = get(url, 'november:' + site + ':' + str(page))
            if data is None:
                break
            url = next((x['href'] for x in data.get('links', []) if x.get('rel') == 'next'), None)
            if not url:
                break
        else:
            raise ValueError('Unexpected USGS pagination')
    # Explicitly record the official Sacramento Weir daily archive response;
    # metadata currently ends in September2025, so no 2026 value is presumed.
    for period, (start, end) in PERIODS.items():
        get(USGS + '/collections/daily/items?' + urlencode({'f': 'json', 'limit': 1000,
            'monitoring_location_id': 'USGS-11426000', 'parameter_code': '00060',
            'statistic_id': '00003', 'time': start + '/' + end}), period + ':sacramento_weir_daily')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    fetch(args.output)
