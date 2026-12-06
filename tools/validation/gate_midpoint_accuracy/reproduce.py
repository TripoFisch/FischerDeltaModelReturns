"""Read-only public restoration and complete independent accuracy rescoring."""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def compare(actual, expected, path='root'):
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise AssertionError(path+' keys differ')
        for key in expected:
            compare(actual[key], expected[key], path+'.'+key)
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise AssertionError(path+' length differs')
        for i, (a, b) in enumerate(zip(actual, expected)):
            compare(a, b, path+f'[{i}]')
    elif isinstance(expected, float):
        if not isinstance(actual, (float, int)) or not math.isfinite(actual) or not math.isfinite(expected):
            raise AssertionError(path+' nonfinite or nonnumeric')
        if abs(actual-expected) > 1e-10+1e-8*abs(expected):
            raise AssertionError(path+' differs')
    elif actual != expected:
        raise AssertionError(path+' differs')


def compare_audit(actual, expected):
    """Ratios below the frozen refinement floor are not quantitative outcomes."""
    normalized = copy.deepcopy(actual)
    floor_ratios = []
    for row, original in zip(normalized['fixed_refinements'], expected['fixed_refinements']):
        if row['id'] != original['id']:
            raise AssertionError('refinement identity differs')
        for metric, wanted in original['comparisons'].items():
            got = row['comparisons'][metric]
            if max(wanted['coarse'], wanted['fine']) <= 1e-10:
                if max(got['coarse'], got['fine']) > 1e-10:
                    raise AssertionError('formerly below-floor error exceeds frozen floor')
                for value in (got['coarse'], got['fine'], got['ratio'], wanted['ratio']):
                    if value is not None and not math.isfinite(value):
                        raise AssertionError('nonfinite below-floor diagnostic')
                floor_ratios.append({'id': row['id'], 'metric': metric, 'expected_ratio': wanted['ratio'],
                                     'reproduced_ratio': got['ratio'], 'coarse_error': got['coarse'], 'fine_error': got['fine']})
                # Only this comparison copy changes. Both measured reports stay exact.
                got['ratio'] = wanted['ratio']
    compare(normalized, expected)
    return floor_ratios


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--output', type=Path)
    args = p.parse_args()
    out = args.output or Path(tempfile.mkdtemp(prefix='fdmr-midpoint-accuracy-'))
    if args.output:
        out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((HERE/'manifest.json').read_text())
    for item in manifest['files']:
        file = HERE/item['path']
        if file.stat().st_size != item['bytes'] or digest(file) != item['sha256']:
            raise ValueError('package hash differs: '+item['path'])
    arc = json.loads((HERE/'evidence/archive.json').read_text())
    joined = out/'raw-evidence.tar.gz'
    with joined.open('xb') as stream:
        for item in arc['parts']:
            raw = gzip.decompress((HERE/'evidence'/item['file']).read_bytes())
            if len(raw) != item['raw_bytes'] or hashlib.sha256(raw).hexdigest() != item['raw_sha256']:
                raise ValueError('raw fragment differs')
            stream.write(raw)
    if digest(joined) != arc['archive_sha256']:
        raise ValueError('joined archive differs')
    payload = out/'payload'; payload.mkdir()
    with tarfile.open(joined) as archive:
        for member in archive.getmembers():
            target = (payload/member.name).resolve()
            if not member.isfile() or not target.is_relative_to(payload.resolve()):
                raise ValueError('unsupported archive member')
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, target.open('xb') as destination:
                while block := source.read(1024*1024):
                    destination.write(block)
    for item in arc['members']:
        file = payload/item['path']
        if file.stat().st_size != item['bytes'] or digest(file) != item['sha256']:
            raise ValueError('restored raw member differs')
    env = {**os.environ, **{key: '1' for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS')}}
    scored = out/'audit-replayed'
    subprocess.run([sys.executable, str(HERE/'audit.py'), str(payload/'results-a'), str(scored)], check=True, env=env)
    report = json.loads((scored/'report.json').read_text())
    floor_ratios = compare_audit(report, json.loads((payload/'audit-a/report.json').read_text()))
    subprocess.run([sys.executable, str(HERE/'compare_stage1.py'), str(payload/'stage1-inputs'), str(scored/'report.json'), str(out/'stage1-comparison.json')], check=True, env=env)
    compare(json.loads((out/'stage1-comparison.json').read_text()), json.loads((HERE/'evidence/stage1-comparison.json').read_text()))
    array_checks = 0; max_difference = 0.
    for original in (payload/'audit-a').glob('*-signed-errors.npz'):
        with np.load(original) as expected, np.load(scored/original.name) as actual:
            if set(expected.files) != set(actual.files):
                raise ValueError('signed error fields differ')
            for key in expected.files:
                a, b = actual[key], expected[key]
                if a.shape != b.shape or not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
                    raise ValueError('invalid signed errors')
                if key == 'time_s':
                    if not np.array_equal(a, b):
                        raise ValueError('signed common-time clock differs')
                elif not np.all(np.abs(a-b) <= 1e-11+1e-8*np.abs(b)):
                    raise ValueError('signed error reproduction differs')
                array_checks += a.size
                max_difference = max(max_difference, float(np.max(np.abs(a-b), initial=0)))
    receipt = {'public_files': len(manifest['files']), 'raw_files': len(arc['members']), 'all_bytes_verified': True,
               'audit_reproduced': True, 'signed_error_scalar_checks': array_checks, 'max_signed_reproduction_difference': max_difference,
               'below_frozen_floor_ratio_diagnostics': floor_ratios,
               'all_declared_checks_pass': report['all_declared_checks_pass']}
    (out/'reproduction-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
