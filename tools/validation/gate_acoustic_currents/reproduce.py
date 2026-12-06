"""Reproduce the retained acoustic-data availability checks without network access."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path


def reproduce(evidence: Path) -> dict:
    manifest = json.loads((evidence / 'manifest.json').read_bytes())
    for row in manifest['files']:
        name = row['file']
        if Path(name).name != name:
            raise ValueError('Evidence filename must be a single path component')
        data = (evidence / name).read_bytes()
        if len(data) != row['bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
            raise ValueError(f'Evidence hash/size mismatch: {name}')
    with tempfile.TemporaryDirectory(prefix='fdmr-acoustic-audit-') as temporary:
        root = Path(temporary)
        for name in ('acm.ascii', 'realtime.das', 'archive-catalog.xml'):
            (root / name).write_bytes(gzip.decompress((evidence / (name + '.gz')).read_bytes()))
        output = root / 'result.json'
        subprocess.run([sys.executable, str(evidence / 'independent_cdip_flags.py'),
                        str(root), str(output)], check=True, capture_output=True, text=True)
        cdip = json.loads(output.read_bytes())
    if cdip != json.loads((evidence / 'independent-cdip-flags.json').read_bytes()):
        raise ValueError('Independent CDIP reproduction differs from retained receipt')
    headers = json.loads((evidence / 'usgs-header-inventory.json').read_bytes())
    receipts = {r['name']: r for r in json.loads((evidence / 'usgs-download-receipt.json').read_bytes())}
    counts = {}
    references = Counter()
    for archive in headers:
        receipt = receipts[archive['archive']]
        if archive['sha256'] != receipt['sha256'] or archive['bytes'] != receipt['bytes']:
            raise ValueError('USGS inventory disagrees with download receipt')
        members = archive['members']
        if len({m['path'] for m in members}) != len(members):
            raise ValueError('Duplicate USGS member')
        for member in members:
            lines = member['first_11_lines']
            configuration = lines[2].split()
            if len(configuration) != 7 or float(configuration[0]) != 50:
                raise ValueError('Unexpected captured ADCP cell configuration')
            units, reference = lines[8].split()[1:3]
            if units != 'cm' or reference not in ('BT', 'GGA', 'VTG', 'NONE'):
                raise ValueError('Unexpected captured units/velocity reference')
            references[reference] += 1
        counts[archive['archive']] = len(members)
    if counts != {'2016_March.zip': 18, '2016_June.zip': 9, '2017_February.zip': 32}:
        raise ValueError('USGS member inventory changed')
    return {'reproduction_passed': True, 'verified_evidence_files': len(manifest['files']),
            'cdip_window_intervals': cdip['window_intervals'],
            'cdip_good_intervals': cdip['good_primary_count'],
            'cdip_good_or_not_evaluated_intervals': cdip['good_or_not_evaluated_count'],
            'usgs_captured_header_counts': counts,
            'usgs_first_header_velocity_references': dict(references),
            'scope': 'CDIP quality/time arrays reproduced; USGS retained headers inventoried, '
                     'not a full transect decode or matched model score.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, default=Path(__file__).with_name('evidence'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = reproduce(args.evidence)
    text = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(text, encoding='utf8')
    print(text)


if __name__ == '__main__':
    main()
