"""Verify notebook downloads, reconstruct a new directory, and audit offline."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True, help='New reconstruction directory; refuses overwrite')
    args = parser.parse_args()
    receipt = json.loads(args.receipt.read_bytes())
    assert args.archive.stat().st_size == receipt['archive_bytes'] < 8_000_000
    assert digest(args.archive.read_bytes()) == receipt['archive_sha256']
    with tarfile.open(args.archive) as archive:
        entries = archive.getmembers()
        assert all(m.isfile() and m.size < 8_000_000 for m in entries)
        names = [m.name for m in entries]
        assert len(names) == len(set(names)) and sum(m.size for m in entries) < 64_000_000
        for name in names:
            p = PurePosixPath(name)
            assert not p.is_absolute() and '..' not in p.parts and '\\' not in name and ':' not in name
        manifest_raw = archive.extractfile('reproduction-manifest.json').read()
        assert digest(manifest_raw) == receipt['manifest_sha256']
        manifest = json.loads(manifest_raw)
        assert set(names) == set(manifest['members']) | {'reproduction-manifest.json'}
        assert manifest['entrypoint'] == 'tools/validation/salinity_verification_arrivals/reproduce_final.py'
        assert len(manifest['members']) == receipt['member_files']
        args.out.mkdir(parents=True, exist_ok=False)
        for member in entries:
            raw = archive.extractfile(member).read()
            if member.name != 'reproduction-manifest.json':
                expected = manifest['members'][member.name]
                assert len(raw) == expected['bytes'] and digest(raw) == expected['sha256']
            target = args.out / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(raw)
    environment = dict(os.environ)
    environment.pop('PYTHONPATH', None)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    command = [sys.executable, str((args.out / manifest['entrypoint']).resolve())]
    started = datetime.now(timezone.utc).isoformat()
    process = subprocess.run(command, cwd=args.out, env=environment, capture_output=True, text=True, timeout=120)
    for name, expected in manifest['members'].items():
        assert digest((args.out / name).read_bytes()) == expected['sha256'], name
    result = {'schema': 1, 'started_at': started, 'finished_at': datetime.now(timezone.utc).isoformat(),
              'archive_sha256': receipt['archive_sha256'], 'manifest_sha256': receipt['manifest_sha256'],
              'downloaded_member_files': len(manifest['members']), 'source_sha256': digest(Path(__file__).read_bytes()),
              'python_version': sys.version, 'command': command, 'returncode': process.returncode,
              'stdout': process.stdout, 'stderr': process.stderr,
              'scope': 'Reconstructed exclusively from the supplied archive in a new directory; no checkout paths or provider requests',
              'all_extracted_member_hashes_unchanged_after_audit': True}
    with (args.out / 'download-reproduction-receipt.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    process.check_returncode()
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
