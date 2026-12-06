"""Freeze exact sources/receipts and make a bounded, self-contained compute stage."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shutil
import tarfile

from followup_common import PREFIX, read, sha, write
from followup_dependencies import extract_prior


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--prior-archive', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    protocol = read(args.root / 'protocol.json')
    members = {p.relative_to(args.root).as_posix(): sha(p) for p in sorted(args.root.rglob('*'))
               if p.is_file() and '__pycache__' not in p.parts and not p.name.endswith('.pyc')}
    freeze = {'schema': 1, 'frozen_at_utc': datetime.now(timezone.utc).isoformat(), 'members': members,
              'new_captures': protocol['new_captures'], 'anchor': protocol['anchor'],
              'capture_cutoffs': protocol['capture_cutoffs'], 'protocol_sha256': sha(args.root / 'protocol.json'),
              'prerequisites_sha256': sha(args.root / 'prerequisites.json'), 'limits': protocol['limits'],
              'classification': protocol['classification']}
    write(args.root / 'freeze.json', freeze)
    workspace = args.out / 'stage'
    target = workspace / PREFIX
    shutil.copytree(args.root, target, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    selected = extract_prior(args.prior_archive, args.root / 'prerequisites.json', workspace)
    archive_path = args.out / 'source.tar.gz'
    with tarfile.open(archive_path, 'w:gz') as archive:
        for path in sorted(workspace.rglob('*')):
            if path.is_file():
                if path.is_symlink() or path.stat().st_size >= 8_000_000:
                    raise ValueError('unsafe or oversized stage member')
                archive.add(path, arcname=path.relative_to(workspace).as_posix())
    if archive_path.stat().st_size >= 8_000_000:
        raise ValueError('source archive exceeds bound')
    meta = {'schema': 1, 'frozen_at_utc': freeze['frozen_at_utc'], 'freeze_sha256': sha(args.root / 'freeze.json'),
            'archive_sha256': sha(archive_path), 'archive_bytes': archive_path.stat().st_size,
            'package_members': len(members), 'selected_prior_members': selected, 'limits': protocol['limits']}
    write(args.out / 'stage-receipt.json', meta)
    print(__import__('json').dumps(meta, indent=2))


if __name__ == '__main__':
    main()
