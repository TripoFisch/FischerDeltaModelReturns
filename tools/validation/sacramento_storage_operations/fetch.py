"""Retrieve the frozen canal subset; retain failed attempts and immutable bytes."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'python'))
from fdmr_adapters.http import request


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(folder, *, transport=request):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    plan = json.loads((HERE/'plan.json').read_text())
    freeze = json.loads((HERE/'freeze.json').read_text())
    if freeze['plan_sha256'] != sha(HERE/'plan.json'):
        raise ValueError('Frozen plan changed')
    declaration = folder/'declaration.json'
    if declaration.exists():
        if json.loads(declaration.read_text())['plan_sha256'] != freeze['plan_sha256']:
            raise ValueError('Plan changed after retrieval')
    else:
        declaration.write_text(json.dumps({'plan_sha256': freeze['plan_sha256'],
            'before_first_retrieval_utc': datetime.now(UTC).isoformat()}, indent=2)+'\n')
    dest = folder/'manifest.json'
    manifest = json.loads(dest.read_text()) if dest.exists() else []
    requests = []
    for period, (start, end) in plan['fetch_periods_cdec_pst'].items():
        for station in plan['canals']:
            url = 'https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?' + urlencode({
                'Stations': station, 'SensorNums': 41, 'dur_code': 'D', 'Start': start, 'End': end})
            requests.append((period+':'+station, url, 'json'))
    for station in plan['canals']:
        requests.append(('metadata:'+station,
            'https://cdec.water.ca.gov/dynamicapp/staMeta?station_id='+station, 'html'))
    for name, url, extension in requests:
        old = next((r for r in manifest if r['url'] == url and 'error' not in r), None)
        if old:
            if sha(folder/old['path']) != old['sha256']:
                raise ValueError('Source bytes changed')
            continue
        receipt = {'logical_name': name, 'url': url, 'fetched_at_utc': datetime.now(UTC).isoformat()}
        try:
            headers = {}
            raw = transport(url, timeout=30, retries=1, max_wait_s=3, reply_headers=headers)
            path = hashlib.sha256(url.encode()).hexdigest()+'.'+extension
            (folder/path).write_bytes(raw)
            receipt.update(path=path, sha256=sha(folder/path), bytes=len(raw),
                           last_modified=headers.get('last-modified'))
            if extension == 'json':
                rows = json.loads(raw)
                if not isinstance(rows, list):
                    raise ValueError('Expected CDEC row list')
                receipt['rows'] = len(rows)
        except (OSError, ValueError, TypeError) as exc:
            receipt['error'] = type(exc).__name__+': '+str(exc)
        manifest.append(receipt)
        dest.write_text(json.dumps(manifest, indent=2)+'\n')
        print(json.dumps({k: receipt[k] for k in ('logical_name','rows','error') if k in receipt}), flush=True)
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    fetch(parser.parse_args().output)
