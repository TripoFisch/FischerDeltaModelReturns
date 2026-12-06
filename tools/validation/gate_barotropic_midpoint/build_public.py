"""Package retained outputs; this does not execute numerical experiments."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('retained', type=Path)
    parser.add_argument('--manifest-only', action='store_true')
    args = parser.parse_args()
    evidence = HERE/'evidence'
    if not args.manifest_only:
        evidence.mkdir(exist_ok=False)
        parts = evidence/'parts'; parts.mkdir()
        native = json.loads((args.retained/'returned/raw-source-manifest.json').read_text())
        raw = args.retained/'returned/results-a'
        for item in native['files']:
            file = raw/item['path']
            if file.stat().st_size != item['bytes'] or sha(file) != item['sha256']:
                raise ValueError('compute/local bytes differ')
        archive = args.retained/'public-raw-results.tar.gz'
        with tarfile.open(archive, 'w:gz') as tf:
            for item in native['files']:
                tf.add(raw/item['path'], arcname=item['path'], recursive=False)
        arc = {'archive_bytes': archive.stat().st_size, 'archive_sha256': sha(archive), 'members': native['files'], 'parts': []}
        with archive.open('rb') as stream:
            index = 0
            while block := stream.read(6*1024*1024):
                name = f'parts/raw-results.part{index:03d}.gz'
                (evidence/name).write_bytes(gzip.compress(block, compresslevel=0, mtime=0))
                arc['parts'].append({'file': name, 'raw_bytes': len(block), 'raw_sha256': hashlib.sha256(block).hexdigest()})
                index += 1
        (evidence/'archive.json').write_text(json.dumps(arc, indent=2)+'\n')
        files = ['source-a.tar.gz', 'preexecution-a.json', 'run-a.sh', 'launch-a-failure.txt', 'resources.txt',
                 'audit-before-json-fix.py.txt', 'audit-after-first-json-fix.py.txt', 'lineage.json',
                 'returned/audit-c.json', 'returned/run-a.txt', 'returned/score-c.txt', 'returned/score-d.txt',
                 'returned/raw-source-manifest.json']
        for rel in files:
            source = args.retained/rel
            name = source.name+'.txt' if source.suffix == '.sh' else source.name
            shutil.copyfile(source, evidence/name)
        review = args.retained.parent/'autonomous-20261206T0817'
        for name in ('independent_midpoint_oracle.py', 'independent-midpoint-oracle.json'):
            shutil.copyfile(review/name, evidence/name)
    members = []
    for file in sorted(HERE.rglob('*')):
        if not file.is_file() or '__pycache__' in file.parts or file.name == 'manifest.json':
            continue
        if file.stat().st_size >= 8_000_000:
            raise ValueError('public file too large')
        members.append({'path': file.relative_to(HERE).as_posix(), 'bytes': file.stat().st_size, 'sha256': sha(file)})
    (HERE/'manifest.json').write_text(json.dumps({'schema': 1, 'files': members}, indent=2)+'\n')
    print(json.dumps({'public_members': len(members), 'max_bytes': max(x['bytes'] for x in members)}))


if __name__ == '__main__':
    main()
