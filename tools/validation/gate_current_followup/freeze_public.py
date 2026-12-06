"""Create auditable delivery receipts after the public source/evidence is final."""
import hashlib
import json
import tarfile
from pathlib import Path


def receipt(path, relative):
    return {'path': relative, 'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def run(here):
    evidence = here / 'evidence'
    excluded = {'manifest.json', 'delivery-manifest.json', 'reproduction-support.tar.gz', 'reproduction-check.json', 'reproduction.log'}
    files = [p for p in here.iterdir() if p.is_file()]
    files += [p for p in evidence.iterdir() if p.is_file() and p.name not in excluded]
    files.sort()
    items = [receipt(p, p.relative_to(here).as_posix()) for p in files]
    assert all(p['bytes'] < 8_000_000 for p in items)
    manifest = {'schema': 1, 'scope': 'Public source, compact evidence, original executed receipts and paired-cell archives. Manifest and delivery artifacts are excluded to avoid recursive hashes.', 'files': items}
    (evidence / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    bundle = evidence / 'reproduction-support.tar.gz'
    with tarfile.open(bundle, 'w:gz') as archive:
        for p in [*files, evidence / 'manifest.json']:
            if p.name.startswith('paired-cells-'):
                continue
            archive.add(p, arcname=(Path('gate_current_followup') / p.relative_to(here)).as_posix(), recursive=False)
    downloads = [bundle, *sorted(evidence.glob('paired-cells-*.tar.gz'))]
    delivery = {'schema': 1, 'usage': 'Extract reproduction-support.tar.gz; save all eight paired-cell archives inside gate_current_followup/evidence; run python reproduce.py.',
                'downloads': [receipt(p, p.name) for p in downloads]}
    assert all(p['bytes'] < 8_000_000 for p in delivery['downloads'])
    (evidence / 'delivery-manifest.json').write_text(json.dumps(delivery, indent=2) + '\n')
    print(json.dumps({'manifest_files': len(items), 'delivery_bytes': sum(p['bytes'] for p in delivery['downloads']),
                      'largest_download_bytes': max(p['bytes'] for p in delivery['downloads']), 'support_bundle': delivery['downloads'][0]}, indent=2))


if __name__ == '__main__':
    run(Path(__file__).resolve().parent)
