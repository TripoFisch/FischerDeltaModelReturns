"""Independent original ASCII/native checks; no producer module imports."""
import argparse
import gzip
import hashlib
import itertools
import json
import zipfile
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.io import netcdf_file


def run(root, report_path=None):
    if report_path is not None and report_path.exists():
        raise FileExistsError('Refusing to overwrite an existing verification receipt')
    out = root / 'evidence'
    inventory = json.loads((out / 'inventory.json').read_text())
    receipts = json.loads((out / 'source-receipts.json').read_text())
    with gzip.open(out / 'profiles.json.gz', 'rt') as stream:
        profiles = json.load(stream)
    with gzip.open(out / 'operator-witnesses.json.gz', 'rt') as stream:
        witnesses = json.load(stream)
    checks = 0
    def close(a, b):
        nonlocal checks
        checks += 1
        assert abs(float(a) - float(b)) < 1e-10, (a, b)
    source_checks = defaultdict(list)
    for witness in witnesses:
        for branch in witness['branches'].values():
            for bracket in ('low', 'high'):
                p = branch[bracket]
                if p is not None:
                    source_checks[p['source_file']].append(p)
    for receipt in receipts['fields']:
        if not receipt['available']:
            continue
        path = root / 'originals' / receipt['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt['sha256']
        with netcdf_file(path, mmap=False) as f:
            values = f.variables
            clock = datetime(2013, 1, 1, tzinfo=UTC) + timedelta(days=int(values['Itime'].data[0]), milliseconds=int(values['Itime2'].data[0]))
            assert clock.isoformat() == receipt['valid_time_utc']
            for p in source_checks[receipt['file']]:
                face, nodes = p['face'], p['nodes']
                assert (values['nv'].data[:, face] - 1).tolist() == nodes
                assert values['wet_cells'].data[0, face] == 1
                for j, node in enumerate(nodes):
                    assert values['wet_nodes'].data[0, node] == 1
                    close((float(values['lon'].data[node]) + 180) % 360 - 180, p['triangle'][j][0])
                    close(values['lat'].data[node], p['triangle'][j][1])
                    close(values['h'].data[node], p['h'][j])
                    close(values['zeta'].data[0, node], p['zeta'][j])
                    for k, sigma in enumerate(p['sigma']):
                        close(values['siglev'].data[k, node], sigma[j])
                for k, vector in enumerate(p['velocity']):
                    close(values['u'].data[0, k, face], vector[0])
                    close(values['v'].data[0, k, face], vector[1])
    archive_path = root / 'originals' / '2017_February.zip'
    assert hashlib.sha256(archive_path.read_bytes()).hexdigest() == receipts['archive_sha256']
    raw_ensembles = raw_bins = observed_pairs = 0
    with zipfile.ZipFile(archive_path) as archive:
        for transect in inventory['transects']:
            with np.load(out / transect['pair_file'], allow_pickle=False) as z:
                data = {k: z[k] for k in z.files}
            matching = {(profiles[int(pid)]['ensemble'], float(depth)): i for i, (pid, depth) in enumerate(zip(data['profile'], data['depth']))}
            profile_by_number = {p['ensemble']: p for p in profiles if p['transect'] == transect['transect']}
            seen = set()
            with archive.open(transect['member']) as raw:
                initial = list(itertools.islice(raw, 3))
                half = float(initial[2].split()[0]) / 200
                for leader in raw:
                    if not leader.strip():
                        continue
                    first = list(map(float, leader.split()))
                    number = int(first[7])
                    p = profile_by_number[number]
                    assert first[:7] == p['clock_raw'] and first[8] == p['ensembles_averaged'] == 5
                    headers = list(itertools.islice(raw, 5))
                    elapsed = list(map(float, headers[1].split()))
                    nav = list(map(float, headers[2].split()))
                    discharge = list(map(float, headers[3].split()))
                    config = headers[4].split()
                    n = int(config[0])
                    assert config[1] == b'cm' and n == p['exported_bins']
                    close(elapsed[1], p['elapsed_seconds'])
                    close(nav[0], p['point'][1])
                    close(nav[1], p['point'][0])
                    raw_ensembles += 1
                    for line in itertools.islice(raw, n):
                        b = list(map(float, line.split()))
                        raw_bins += 1
                        good = b[3] != -32768 and b[4] != -32768 and discharge[7] <= b[0] <= discharge[8]
                        key = number, b[0]
                        assert (key in matching) == good
                        if not good:
                            continue
                        assert key not in seen
                        seen.add(key)
                        i = matching[key]
                        close(b[3] / 100, data['obs'][i, 0])
                        close(b[4] / 100, data['obs'][i, 1])
                        close(b[11], data['percent_good'][i])
                        close(b[0] - half, data['interval'][i, 0])
                        close(b[0] + half, data['interval'][i, 1])
                        observed_pairs += 1
            assert len(seen) == len(data['obs'])
    assert raw_ensembles == inventory['counts']['ensembles'] and raw_bins == inventory['counts']['exported_bins']
    assert observed_pairs == inventory['counts']['finite_measured_bins']
    result = {'passed': True, 'scalar_checks': checks, 'original_model_files': len(receipts['fields']),
              'original_ascii_ensembles': raw_ensembles, 'original_ascii_bins': raw_bins, 'all_finite_measured_vectors': observed_pairs,
              'scope': 'Every original ASCII leader, eligibility decision, finite observation, depth cell and percent-good; deterministic native geometry/wet flags/interfaces/components at both actual time brackets; all original hashes.'}
    if report_path is not None:
        with report_path.open('x') as stream:
            stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--report', type=Path, help='Optional new receipt path; existing files are refused. Default is read-only.')
    args = parser.parse_args()
    run(args.root, args.report)
