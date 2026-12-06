"""Reconstruct the frozen controls and independently rescore them offline."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import tarfile
import tempfile

import score

HERE = Path(__file__).resolve().parent


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def close(actual, expected, where='root'):
    if isinstance(expected, dict):
        assert isinstance(actual, dict) and actual.keys() == expected.keys(), where
        for key, value in expected.items():
            close(actual[key], value, where + '.' + key)
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), where
        for i, (left, right) in enumerate(zip(actual, expected, strict=True)):
            close(left, right, where + f'[{i}]')
    elif isinstance(expected, float):
        assert math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-10), (where, actual, expected)
    else:
        assert actual == expected, (where, actual, expected)


def assemble(base, parts, target):
    with target.open('xb') as stream:
        for part in parts:
            raw = gzip.decompress((base / part['path']).read_bytes())
            expected = part.get('uncompressed', {})
            size = part.get('uncompressed_bytes', expected.get('bytes'))
            sha = part.get('uncompressed_sha256', expected.get('sha256'))
            assert len(raw) == size and hashlib.sha256(raw).hexdigest() == sha
            stream.write(raw)


def safe_member(member):
    path = Path(member.name)
    assert not path.is_absolute() and '..' not in path.parts
    assert member.isdir() or member.isfile(), member.name


def unpack_controls(temp):
    archive = json.loads((HERE / 'evidence/archive.json').read_bytes())
    target = temp / 'controls.tar.gz'
    assemble(HERE, archive['parts'], target)
    assert target.stat().st_size == archive['bytes'] and digest(target) == archive['sha256']
    output = temp / 'returned'
    output.mkdir()
    with tarfile.open(target, 'r:gz') as tar:
        for member in tar.getmembers():
            safe_member(member)
        tar.extractall(output, filter='data')
    expected = json.loads((HERE / 'evidence/returned-manifest.json').read_bytes())['files']
    files = {p.relative_to(output).as_posix(): digest(p) for p in output.rglob('*') if p.is_file()}
    assert files == expected, 'returned evidence differs'
    return output


def replay_parity(returned, previous):
    prior = json.loads((previous / 'evidence/manifest.json').read_bytes())
    members = {m['path']: m for group in prior['groups'] for m in group['members']}
    receipt = json.loads((HERE / 'evidence/refactor-parity.json').read_bytes())
    checked = 0
    for row in receipt['arrays']:
        path = returned / 'refactor-replay' / row['case'] / row['file']
        old = members[f"matrix-d/results/{row['case']}/{row['file']}"]
        assert digest(path) == row['candidate_sha256'] == row['baseline_sha256'] == old['sha256']
        assert path.stat().st_size == old['bytes']
        checked += row['identical_array_bytes']
    assert checked == receipt['total_identical_array_bytes'] == 7424032
    return checked


def hydraulic_check(temp, previous):
    manifest_path = previous / 'evidence/manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    expected = json.loads((HERE / 'evidence/hydraulic-receipt.json').read_bytes())
    assert digest(manifest_path) == expected['frozen_manifest_sha256']
    wanted = {source['retained_member']: source for source in expected['sources']}
    output = temp / 'hydraulic-inputs'
    found = set()
    for number, group in enumerate(manifest['groups']):
        archive = temp / f'previous-{number}.tar.xz'
        assemble(previous, group['parts'], archive)
        with tarfile.open(archive, 'r:xz') as tar:
            for member in tar:
                safe_member(member)
                if member.name not in wanted:
                    continue
                record = wanted[member.name]
                data = tar.extractfile(member).read()
                assert len(data) == record['bytes'] and hashlib.sha256(data).hexdigest() == record['sha256']
                target = output / record['path']
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                found.add(member.name)
    assert found == set(wanted)
    spec = importlib.util.spec_from_file_location('hydraulic_analysis', HERE/'evidence/hydraulic_analysis.py')
    analysis = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(analysis)
    actual = analysis.analyze(output, manifest_path)
    # Normalize NumPy arrays/scalars without changing numerical values.
    actual = json.loads(json.dumps(actual, default=analysis.native, allow_nan=False))
    close(actual, expected)
    return len(found)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hydraulics', action='store_true',
                        help='also reconstruct 18 prior witnesses from the earlier public archive')
    args = parser.parse_args()
    manifest = json.loads((HERE/'evidence/manifest.json').read_bytes())
    for item in manifest['files']:
        path = HERE/item['path']
        assert path.stat().st_size == item['bytes'] and digest(path) == item['sha256'], item['path']
    previous = HERE.parent/'gate_coupling_prototype'
    with tempfile.TemporaryDirectory(prefix='fdmr-transport-controls-') as name:
        temp = Path(name)
        returned = unpack_controls(temp)
        actual = score.score_package(returned/'controls')
        expected = json.loads((HERE/'evidence/scores.json').read_bytes())
        assert actual['status'] == 'pass'
        close(actual, expected)
        parity = replay_parity(returned, previous)
        hydraulic_inputs = hydraulic_check(temp, previous) if args.hydraulics else 0
    print(json.dumps({'status':'pass', 'cases':actual['scored_cases'],
                      'checks':actual['scalar_checks'], 'identical_replay_bytes':parity,
                      'hydraulic_inputs_rechecked':hydraulic_inputs,
                      'hashed_package_files':len(manifest['files'])}))


if __name__ == '__main__':
    main()
