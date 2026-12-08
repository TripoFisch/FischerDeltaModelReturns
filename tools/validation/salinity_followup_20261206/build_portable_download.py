"""Bundle only the new followup; old forecast data remains a pinned archive reference."""
import argparse
from datetime import datetime, timezone
import gzip
import io
import json
from pathlib import Path
import tarfile

from followup_common import PREFIX, sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    root = args.root.resolve()
    folder = root / 'downloads'
    folder.mkdir(exist_ok=False)
    paths = [p for p in sorted(root.rglob('*')) if p.is_file() and 'downloads' not in p.relative_to(root).parts and '__pycache__' not in p.parts and not p.name.endswith('.pyc')]
    members = {PREFIX + '/' + p.relative_to(root).as_posix(): {'bytes': p.stat().st_size, 'sha256': sha(p)} for p in paths}
    if any(p.is_symlink() or p.stat().st_size >= 8_000_000 for p in paths) or sum(p.stat().st_size for p in paths) >= 64_000_000:
        raise ValueError('oversized or unsafe package')
    manifest = {'schema': 1, 'members': members, 'entrypoint': PREFIX + '/reproduce_portable.py',
                'prior_reference': PREFIX + '/prerequisites.json', 'scope': 'New T12/T13 evidence only; requires exact prior T11 archive'}
    raw_manifest = (json.dumps(manifest, indent=2) + '\n').encode()
    archive_path = folder / 'salinity-followup-T12-T13.tar.gz'
    with archive_path.open('xb') as stream, gzip.GzipFile(fileobj=stream, mode='wb', filename='', mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode='w') as archive:
            for name in [*members, 'followup-download-manifest.json']:
                raw = raw_manifest if name == 'followup-download-manifest.json' else (root / name[len(PREFIX) + 1:]).read_bytes()
                info = tarfile.TarInfo(name)
                info.size, info.mode, info.mtime = len(raw), 0o644, 0
                archive.addfile(info, io.BytesIO(raw))
    if archive_path.stat().st_size >= 8_000_000:
        raise ValueError('download archive exceeds bound')
    receipt = {'schema': 1, 'created_at_utc': datetime.now(timezone.utc).isoformat(), 'archive': archive_path.name,
               'archive_bytes': archive_path.stat().st_size, 'archive_sha256': sha(archive_path),
               'manifest_sha256': __import__('hashlib').sha256(raw_manifest).hexdigest(), 'member_files': len(members),
               'prerequisites_sha256': sha(root / 'prerequisites.json'), 'builder_sha256': sha(Path(__file__)),
               'dependencies': 'Python, NumPy, and the exact previously published T11 archive; no model rerun or network during replay'}
    write(folder / 'receipt.json', receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
