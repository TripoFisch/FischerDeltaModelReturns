"""Restore all frozen witnesses and rerun the independent auditor, offline."""
import argparse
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
        for i, (a, e) in enumerate(zip(actual, expected)):
            compare(a, e, path+f'[{i}]')
    elif isinstance(expected, float):
        if not isinstance(actual, (int, float)) or not math.isfinite(actual) or not math.isfinite(expected):
            raise AssertionError(path+' nonfinite or nonnumeric')
        if abs(actual-expected) > 1e-10+1e-8*abs(expected):
            raise AssertionError(path+' differs')
    elif actual != expected:
        raise AssertionError(path+' differs')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, help='new directory only')
    args = p.parse_args()
    out = args.output or Path(tempfile.mkdtemp(prefix='fdmr-midpoint-'))
    if args.output:
        out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((HERE/'manifest.json').read_text())
    for item in manifest['files']:
        file = HERE/item['path']
        if file.stat().st_size != item['bytes'] or digest(file) != item['sha256']:
            raise ValueError('package file mismatch: '+item['path'])
    arc = json.loads((HERE/'evidence/archive.json').read_text())
    joined = out/'raw-results.tar.gz'
    with joined.open('xb') as stream:
        for part in arc['parts']:
            raw = gzip.decompress((HERE/'evidence'/part['file']).read_bytes())
            if len(raw) != part['raw_bytes'] or hashlib.sha256(raw).hexdigest() != part['raw_sha256']:
                raise ValueError('fragment mismatch')
            stream.write(raw)
    if digest(joined) != arc['archive_sha256']:
        raise ValueError('archive mismatch')
    payload = out/'results'
    payload.mkdir()
    with tarfile.open(joined) as tf:
        for member in tf.getmembers():
            target = (payload/member.name).resolve()
            if not target.is_relative_to(payload.resolve()) or not member.isfile():
                raise ValueError('unsupported archive member')
            target.parent.mkdir(parents=True, exist_ok=True)
            with tf.extractfile(member) as source, target.open('xb') as output:
                while block := source.read(1024*1024):
                    output.write(block)
    for item in arc['members']:
        file = payload/item['path']
        if file.stat().st_size != item['bytes'] or digest(file) != item['sha256']:
            raise ValueError('raw member mismatch')
    env = {**os.environ, **{key: '1' for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS')}}
    subprocess.run([sys.executable, str(HERE/'audit.py'), str(payload), str(out/'audit.json')], env=env, check=True)
    actual = json.loads((out/'audit.json').read_text())
    compare(actual, json.loads((HERE/'evidence/audit-c.json').read_text()))
    subprocess.run([sys.executable, str(HERE/'compare_oracle.py'), str(HERE/'evidence/independent-midpoint-oracle.json'), str(out/'oracle-comparison.json')], env=env, check=True)
    compare(json.loads((out/'oracle-comparison.json').read_text()), json.loads((HERE/'evidence/oracle-comparison.json').read_text()))
    report = {'package_files': len(manifest['files']), 'raw_files': len(arc['members']),
              'archive_sha256': arc['archive_sha256'], 'all_bytes_verified': True,
              'independent_audit_reproduced': True, 'independent_oracle_comparison_reproduced': True,
              'all_declared_checks_pass': actual['all_declared_checks_pass']}
    (out/'reproduction-receipt.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
