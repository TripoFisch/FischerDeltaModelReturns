"""Build a bounded, complete offline verification closure; never change old evidence."""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile

PREFIX = 'tools/validation/salinity_verification_arrivals'
FROZEN = 'tools/validation/salinity_prospective_contest/evidence'
LEGACY = 'tools/validation/salinity_live_verification/evidence/executed-source-v1/verify.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--hour', choices=['09', '10', '11'], required=True)
    args = parser.parse_args()
    root = args.repo.resolve()
    package = root / PREFIX
    folder = package / 'evidence/downloads'
    folder.mkdir(exist_ok=True)
    archive_path = folder / ('reproduction-T' + args.hour + '.tar.gz')
    receipt_path = folder / ('reproduction-T' + args.hour + '.json')
    assert not archive_path.exists() and not receipt_path.exists()
    paths = [p for p in package.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.endswith('.pyc')]
    paths += [root / LEGACY]
    for group in ['prospective-results-s5', 'baseline-primary-s6']:
        paths += [p for p in (root / FROZEN / group).iterdir() if p.is_file()]
    members = {}
    for path in sorted(paths):
        assert not path.is_symlink() and path.stat().st_size < 8_000_000
        name = path.relative_to(root).as_posix()
        assert name not in members
        raw = path.read_bytes()
        members[name] = {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
    assert sum(item['bytes'] for item in members.values()) < 64_000_000
    manifest = {'schema': 1, 'scope': 'Complete frozen-forecast verification closure; no physical model rerun',
                'through_scheduled_hour': 'T' + args.hour, 'members': members,
                'entrypoint': PREFIX + '/reproduce_final.py'}
    manifest_raw = (json.dumps(manifest, indent=2) + '\n').encode()
    with archive_path.open('xb') as stream, gzip.GzipFile(fileobj=stream, mode='wb', mtime=0, filename='') as compressed:
        with tarfile.open(fileobj=compressed, mode='w') as archive:
            for name in [*members, 'reproduction-manifest.json']:
                raw = manifest_raw if name == 'reproduction-manifest.json' else (root / name).read_bytes()
                info = tarfile.TarInfo(name)
                info.size = len(raw)
                info.mode = 0o644
                info.mtime = 0
                archive.addfile(info, io.BytesIO(raw))
    assert archive_path.stat().st_size < 8_000_000
    receipt = {'schema': 1, 'created_at': datetime.now(timezone.utc).isoformat(), 'archive': archive_path.name,
               'archive_bytes': archive_path.stat().st_size, 'archive_sha256': hashlib.sha256(archive_path.read_bytes()).hexdigest(),
               'manifest_sha256': hashlib.sha256(manifest_raw).hexdigest(), 'member_files': len(members),
               'uncompressed_bytes': sum(item['bytes'] for item in members.values()),
               'through_scheduled_hour': 'T' + args.hour,
               'builder_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'dependencies': 'Python 3.10+ and NumPy; no checkout, native solver, server or network needed'}
    with receipt_path.open('x', encoding='utf-8') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
