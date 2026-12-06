"""Preserve geometry compatibility and bounded official forcing availability."""
import hashlib
import json
import struct
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import h5py
import numpy as np
from scipy.io import netcdf_file

PRIOR = Path('/srv/fdmr-compute/research/gate-current-followup-20261206x')
RECENT = Path('/srv/fdmr-compute/research/bay-current-diagnosis-20261206r/template.nc')
URLS = [
    'https://data.cnra.ca.gov/dataset/039928f9-5b4c-47e9-9953-69aa7bf1fd66/resource/a2bce935-e5d2-4003-90e2-5c1da788eb75/download/hist_v2023_01_output.zip',
    'https://data.cnra.ca.gov/dataset/039928f9-5b4c-47e9-9953-69aa7bf1fd66/resource/279a5668-97e6-4a23-9bf6-9e4e31af2a96/download/hist_v2022_01_output.zip',
]


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def run(root):
    receipt = json.loads((PRIOR / 'evidence' / 'source-receipts.json').read_text())['fields'][0]
    path = PRIOR / 'originals' / receipt['file']
    names = ('lon', 'lat', 'nv', 'x', 'y', 'art1', 'h')
    with netcdf_file(path, mmap=False) as f:
        data = {k: np.array(f.variables[k].data) for k in names}
        attrs = {k: {a: v.decode('utf8', 'replace') if isinstance(v, bytes) else str(v)
                     for a, v in f.variables[k]._attributes.items()} for k in names}
        global_attrs = {k: v.decode('utf8', 'replace') if isinstance(v, bytes) else str(v) for k, v in f._attributes.items()}
    with h5py.File(RECENT) as f:
        recent = {k: np.array(f[k]) for k in names}
        recent_attrs = {k: {a: v.decode('utf8', 'replace') if isinstance(v, bytes) else str(v) for a, v in f[k].attrs.items()} for k in names}
    geometry = {'historical_file': str(path), 'historical_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                'historical_attributes': attrs, 'historical_global_attributes': global_attrs,
                'historical_ranges': {k: {'min': float(v.min()), 'max': float(v.max()), 'unique': len(np.unique(v))} for k, v in data.items()},
                'recent_file': str(RECENT), 'recent_sha256': hashlib.sha256(RECENT.read_bytes()).hexdigest(), 'recent_attributes': recent_attrs,
                'recent_ranges': {k: {'min': float(v.min()), 'max': float(v.max())} for k, v in recent.items()},
                'exact_array_equality': {k: bool(np.array_equal(data[k], recent[k])) for k in names}}
    save(root / 'evidence' / 'geometry-preflight.json', geometry)
    print(json.dumps({k: geometry[k] for k in ('historical_ranges', 'recent_ranges', 'exact_array_equality')}, indent=2), flush=True)
    requests = []
    for i, url in enumerate(URLS):
        row = {'url': url, 'started_utc': datetime.now(UTC).isoformat(), 'attempts': []}
        for kind in ('HEAD', 'tail'):
            attempt = {'kind': kind}
            row['attempts'].append(attempt)
            try:
                req = urllib.request.Request(url, method='HEAD' if kind == 'HEAD' else 'GET',
                                             headers={'User-Agent': 'FDMR bounded historical forcing audit', **({'Range': 'bytes=-65536'} if kind == 'tail' else {})})
                with urllib.request.urlopen(req, timeout=45) as response:
                    attempt.update(status=response.status, headers=dict(response.headers), final_url=response.url)
                    if kind == 'tail':
                        body = response.read(1_000_001)
                        (root / 'evidence' / f'dwr-output-tail-{i}.bin').write_bytes(body)
                        attempt.update(bytes_retained=len(body), sha256=hashlib.sha256(body).hexdigest())
                        if response.status == 206 and len(body) <= 65536:
                            eocd = body.rfind(b'PK\x05\x06')
                            if eocd >= 0:
                                values = struct.unpack_from('<4s4H2LH', body, eocd)
                                attempt['zip_end_directory'] = {'entries': values[4], 'directory_bytes': values[5], 'directory_offset': values[6]}
                            entries = []
                            at = 0
                            while (at := body.find(b'PK\x01\x02', at)) >= 0:
                                if len(body) - at < 46:
                                    break
                                values = struct.unpack_from('<4s6H3L5H2L', body, at)
                                n, extra, comment = values[10:13]
                                name = body[at + 46:at + 46 + n].decode('utf8', 'replace')
                                entries.append({'name': name, 'compressed_bytes': values[8], 'uncompressed_bytes': values[9], 'local_header_offset': values[-1]})
                                at += 46 + n + extra + comment
                            attempt['directory_entries_in_retained_tail'] = entries
                        else:
                            attempt['range_not_admitted'] = 'No bounded 206 tail response; no archive body downloaded beyond the 1 MB probe cap.'
            except (OSError, urllib.error.URLError) as exc:
                attempt['error'] = repr(exc)
        requests.append(row)
        save(root / 'evidence' / 'historical-forcing-requests.json', requests)
        print(json.dumps(row), flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
