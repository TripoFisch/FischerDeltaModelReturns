"""Fetch declared field measurements and datum metadata, retaining raw evidence."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BASE = 'https://api.waterdata.usgs.gov/ogcapi/v0'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(output, plan_path=HERE / 'plan.json'):
    output, plan_path = Path(output), Path(plan_path)
    output.mkdir(parents=True, exist_ok=True)
    declaration = output / 'declaration.json'
    plan = json.loads(plan_path.read_text())
    if declaration.exists():
        if json.loads(declaration.read_text())['plan_sha256'] != sha(plan_path):
            raise ValueError('Frozen plan changed')
    else:
        declaration.write_text(json.dumps({'plan': plan, 'plan_sha256': sha(plan_path),
            'before_fetch_utc': datetime.now(UTC).isoformat()}, indent=2)+'\n')
    manifest_path = output / 'manifest.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    by_url = {row['url']: row for row in manifest}

    def get(url, logical):
        if url in by_url:
            row = by_url[url]
            if 'error' in row:
                return None
            path = output / row['path']
            if sha(path) != row['sha256']:
                raise ValueError('Cached evidence changed')
            return path.read_bytes()
        row = {'url': url, 'logical_name': logical, 'fetched_at_utc': datetime.now(UTC).isoformat()}
        try:
            with urlopen(Request(url, headers={'User-Agent': 'FDMR-research-measurement-audit/1'}), timeout=45) as response:
                data = response.read()
                row['content_type'] = response.headers.get('Content-Type')
            name = hashlib.sha256(url.encode()).hexdigest()+('.json' if 'api.waterdata' in url else '.html')
            path = output / name
            path.write_bytes(data)
            row.update(path=name, sha256=sha(path), bytes=len(data))
        except Exception as exc:
            row['error'] = str(exc)
            data = None
        manifest.append(row)
        by_url[url] = row
        manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
        return data

    for collection in ['field-measurements', 'channel-measurements']:
        get(f'{BASE}/collections/{collection}/schema?f=json', collection+':schema')
        for site in plan['measurement_sites']:
            url = f'{BASE}/collections/{collection}/items?' + urlencode({'f':'json','limit':10000,
                'monitoring_location_id':'USGS-'+site,'time':'/'.join(plan['field_period_utc'])})
            seen = set()
            while url:
                if url in seen or len(seen) >= 5 or urlparse(url).netloc != 'api.waterdata.usgs.gov':
                    raise ValueError('Unexpected field pagination')
                seen.add(url)
                raw = get(url, f'{collection}:{site}')
                if raw is None:
                    break
                data = json.loads(raw)
                if data.get('type') != 'FeatureCollection':
                    raise ValueError('Invalid field collection')
                url = next((x['href'] for x in data.get('links',[]) if x.get('rel')=='next'),None)
    for site in plan['measurement_sites']:
        get(f'{BASE}/collections/monitoring-locations/items/USGS-{site}?f=json','location:'+site)
    for site in ['BSL','SB1','SB2','SB3']:
        get('https://cdec.water.ca.gov/dynamicapp/staMeta?'+urlencode({'station_id':site}),'cdec_metadata:'+site)
    print(json.dumps({'requests':len(manifest),'errors':sum('error'in r for r in manifest),
        'plan_sha256':sha(plan_path),'manifest_sha256':sha(manifest_path)}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    fetch(args.output)
