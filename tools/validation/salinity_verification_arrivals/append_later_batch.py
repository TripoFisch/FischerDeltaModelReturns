"""Append audited evidence without modifying any earlier package member."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--returned', type=Path, required=True)
    parser.add_argument('--package', type=Path, required=True)
    args = parser.parse_args()
    meta = json.loads((args.prepared / 'batch-meta.json').read_bytes())
    batch = meta['batch']
    assert batch in ('t09', 't10', 't11')
    target_manifest = args.package / ('manifests/batch-' + batch + '.json')
    assert not target_manifest.exists()
    for manifest in (args.package / 'manifests').glob('*.json'):
        for name, digest in json.loads(manifest.read_bytes())['members'].items():
            assert sha(args.package / name) == digest, 'earlier frozen file changed: ' + name
    staged = args.prepared / 'stage/tools/validation/salinity_verification_arrivals'
    assert sha(staged / meta['freeze']) == meta['freeze_sha256']
    execution = json.loads((args.returned / 'results/execution.json').read_bytes())
    assert execution['passed'] and execution['freeze_sha256'] == meta['freeze_sha256']
    sources = {p.relative_to(staged).as_posix(): p for p in staged.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    sources.update({'evidence/results-' + batch + '/' + p.relative_to(args.returned / 'results').as_posix(): p
                    for p in (args.returned / 'results').rglob('*') if p.is_file()})
    for name in ('launch-stdout.txt', 'launch-stderr.txt', 'launch-receipt.json', 'compute-journal.txt'):
        sources['evidence/' + batch + '-compute/' + name] = args.returned / name
    sources['evidence/' + batch + '-compute/batch-meta.json'] = args.prepared / 'batch-meta.json'
    # Preflight every existing destination before creating any new member.
    for name, source in sources.items():
        assert source.stat().st_size < 8_000_000 and not source.is_symlink()
        target = args.package / name
        if target.exists():
            assert target.read_bytes() == source.read_bytes(), 'refusing an overwrite: ' + name
    for name, source in sources.items():
        target = args.package / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    manifest = {'schema': 1, 'batch': batch, 'retained_at': datetime.now(timezone.utc).isoformat(),
                'freeze': meta['freeze'], 'results': 'evidence/results-' + batch,
                'members': {name: sha(args.package / name) for name in sorted(sources)}}
    with target_manifest.open('x', encoding='utf-8') as stream:
        json.dump(manifest, stream, indent=2)
        stream.write('\n')
    print(json.dumps({'batch': batch, 'manifest_members': len(manifest['members']), 'manifest_sha256': sha(target_manifest)}))


if __name__ == '__main__':
    main()
