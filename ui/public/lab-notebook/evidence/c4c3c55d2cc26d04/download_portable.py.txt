"""Verify two supplied archives and reproduce the followup with no checkout/network."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile

PREFIX = 'tools/validation/salinity_followup_20261206'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--prior-archive', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    receipt = json.loads(args.receipt.read_bytes())
    if args.archive.stat().st_size != receipt['archive_bytes'] or sha(args.archive) != receipt['archive_sha256']:
        raise ValueError('new archive identity differs')
    with tarfile.open(args.archive) as archive:
        members = archive.getmembers()
        names = [member.name for member in members]
        if len(names) != len(set(names)) or not all(member.isfile() and member.size < 8_000_000 for member in members) or sum(member.size for member in members) >= 64_000_000:
            raise ValueError('unsafe or oversized new archive')
        for name in names:
            p = PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
                raise ValueError('unsafe archive path')
        raw = archive.extractfile('followup-download-manifest.json').read()
        if hashlib.sha256(raw).hexdigest() != receipt['manifest_sha256']:
            raise ValueError('download manifest differs')
        manifest = json.loads(raw)
        if set(names) != set(manifest['members']) | {'followup-download-manifest.json'} or manifest['entrypoint'] != PREFIX + '/reproduce_portable.py':
            raise ValueError('unexpected download member set or entrypoint')
        args.out.mkdir(parents=True, exist_ok=False)
        for member in members:
            data = archive.extractfile(member).read()
            if member.name != 'followup-download-manifest.json':
                expected = manifest['members'][member.name]
                if len(data) != expected['bytes'] or hashlib.sha256(data).hexdigest() != expected['sha256']:
                    raise ValueError('download member changed')
            target = args.out / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(data)
    environment = dict(os.environ)
    environment.pop('PYTHONPATH', None)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    command = [sys.executable, str((args.out / manifest['entrypoint']).resolve()), '--prior-archive', str(args.prior_archive.resolve()), '--out', str((args.out / 'verification').resolve())]
    started = datetime.now(timezone.utc).isoformat()
    process = subprocess.run(command, cwd=args.out, env=environment, capture_output=True, text=True, timeout=120)
    for name, expected in manifest['members'].items():
        if sha(args.out / name) != expected['sha256']:
            raise ValueError('replay changed a download')
    result = {'started_at_utc': started, 'finished_at_utc': datetime.now(timezone.utc).isoformat(),
              'archive_sha256': receipt['archive_sha256'], 'prior_archive_sha256': sha(args.prior_archive),
              'downloaded_files': len(manifest['members']), 'returncode': process.returncode,
              'stdout': process.stdout, 'stderr': process.stderr, 'verifier_sha256': sha(Path(__file__)),
              'all_downloads_unchanged': True, 'scope': 'Only supplied hash-verified files; no checkout fallback or provider call'}
    with (args.out / 'download-reproduction-receipt.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    process.check_returncode()
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
