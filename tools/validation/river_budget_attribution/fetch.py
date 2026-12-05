"""Cache declared public attribution inputs with original bytes and receipts."""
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

CDEC = 'https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(folder, plan_path=HERE / 'plan.json', *, transport=request):
    folder, plan_path = Path(folder), Path(plan_path)
    folder.mkdir(parents=True, exist_ok=True)
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    declaration = folder / 'declaration.json'
    if declaration.exists():
        if json.loads(declaration.read_text())['plan_sha256'] != sha(plan_path):
            raise ValueError('Attribution plan changed after first retrieval')
    else:
        declaration.write_text(json.dumps({'plan_sha256': sha(plan_path), 'plan': plan,
            'before_first_flow_retrieval_at_utc': datetime.now(UTC).isoformat()}, indent=2) + '\n')
    path = folder / 'manifest.json'
    manifest = json.loads(path.read_text()) if path.exists() else []
    for period, (start, end) in plan['fetch_periods_cdec_pst'].items():
        sources = [('BSL', 20), ('TIS', 20), *[(s, 1) for s in ('BSL', 'TIS', 'LNB', 'SB1', 'SB2', 'SB3')]]
        for station, sensor in sources:
            url = CDEC + '?' + urlencode({'Stations': station, 'SensorNums': sensor,
                'dur_code': 'E', 'Start': start, 'End': end})
            prior = next((r for r in manifest if r['url'] == url and 'error' not in r), None)
            if prior:
                if sha(folder / prior['path']) != prior['sha256']:
                    raise ValueError('Retained source bytes changed')
                continue
            entry = {'logical_name': f'{period}:{station}:{sensor}', 'url': url,
                     'fetched_at_utc': datetime.now(UTC).isoformat()}
            try:
                headers = {}
                raw = transport(url, timeout=25, retries=1, max_wait_s=3, reply_headers=headers)
                rows = json.loads(raw)
                if not isinstance(rows, list):
                    raise TypeError('CDEC event response must be a row list')
                dest = hashlib.sha256(url.encode()).hexdigest() + '.json'
                (folder / dest).write_bytes(raw)
                entry.update(path=dest, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                             rows=len(rows), last_modified=headers.get('last-modified'))
            except (OSError, ValueError, TypeError) as exc:
                entry['error'] = type(exc).__name__ + ': ' + str(exc)
            manifest.append(entry)
            path.write_text(json.dumps(manifest, indent=2) + '\n')
            print(json.dumps({k: entry[k] for k in ('logical_name', 'rows', 'bytes', 'error') if k in entry}), flush=True)
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    fetch(args.output)
