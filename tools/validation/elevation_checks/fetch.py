"""Acquire the predeclared passive panel; preserve all replies and failures."""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fdmr_adapters import rws, swot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    plan = json.loads((Path(__file__).parent / 'plan.json').read_bytes())
    start, end = plan['window_utc']
    receipts = []
    def fetch(name, url, body=None):
        receipt = {'name': name, 'url': url, 'request_body': body, 'retrieved_utc': datetime.now(UTC).isoformat()}
        try:
            request = Request(url, data=json.dumps(body).encode() if body else None,
                              headers={'User-Agent': 'FDMR-passive-elevation-validation', 'Content-Type': 'application/json',
                                       'Accept': 'application/json'})
            with urlopen(request, timeout=75) as response:
                raw = response.read()
                receipt.update(status=response.status, content_type=response.headers.get('Content-Type'))
            digest = hashlib.sha256(raw).hexdigest()
            path = args.out / (name + '.json')
            path.write_bytes(raw)
            receipt.update(path=path.name, sha256=digest, bytes=len(raw))
        except Exception as exc:
            receipt['error'] = str(exc)
            if hasattr(exc, 'read'):
                raw = exc.read()
                path = args.out / (name + '-error.txt')
                path.write_bytes(raw)
                receipt.update(path=path.name, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
        receipts.append(receipt)
        (args.out / 'manifest.json').write_text(json.dumps(receipts, indent=2) + '\n')
        print(json.dumps(receipt), flush=True)
    for site in plan['regions']['columbia']['gauges']:
        query = dict(product='water_level', station=site, begin_date='20261121', end_date='20261127',
                     datum='NAVD', time_zone='gmt', units='metric', format='json', application='fdmr')
        fetch('noaa-' + site, 'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?' + urlencode(query))
    for site in plan['regions']['rhine-meuse']['gauges']:
        body = {'Locatie': {'Code': site}, 'AquoPlusWaarnemingMetadata': {'AquoMetadata': {
            **rws.QUANTITIES['water_level'][0], 'ProcesType': 'meting'}},
            'Periode': {'Begindatumtijd': start, 'Einddatumtijd': end}}
        fetch('rws-' + site, rws.BASE + '/ONLINEWAARNEMINGENSERVICES/OphalenWaarnemingen', body)
    for site in plan['regions']['sf-bay-delta']['satellite_reaches']:
        query = dict(feature='Reach', feature_id=site, start_time=start, end_time=end, output='csv',
                     collection_name=swot.COLLECTION, fields=','.join((*swot.FIELDS, *swot.METADATA_FIELDS)))
        fetch('swot-' + site, swot.URL + '?' + urlencode(query))


if __name__ == '__main__':
    main()
