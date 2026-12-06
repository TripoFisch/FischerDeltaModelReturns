"""Lossless one-archive public packaging after the frozen experiment."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile

HERE = Path(__file__).resolve().parent


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('retained', type=Path)
    p.add_argument('--manifest-only', action='store_true'); args = p.parse_args()
    evidence = HERE/'evidence'
    if not args.manifest_only:
        evidence.mkdir(exist_ok=False); (evidence/'parts').mkdir()
        source = json.loads((args.retained/'returned/raw-source-manifest.json').read_text())
        members = []
        for item in source['files']:
            file = args.retained/'returned'/item['path']
            if file.stat().st_size != item['bytes'] or sha(file) != item['sha256']:
                raise ValueError('compute/local raw bytes differ')
            members.append((item['path'], file))
        for file in sorted((args.retained/'stage1-inputs').iterdir()):
            members.append(('stage1-inputs/'+file.name, file))
        archive = args.retained/'complete-public-evidence.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as tf:
            for name, file in members:
                tf.add(file, arcname=name, recursive=False)
        arc = {'archive_bytes': archive.stat().st_size, 'archive_sha256': sha(archive),
               'members': [{'path': name, 'bytes': file.stat().st_size, 'sha256': sha(file)} for name, file in members], 'parts': []}
        with archive.open('rb') as stream:
            index = 0
            while block := stream.read(6*1024*1024):
                name = f'parts/complete-evidence.part{index:03d}.gz'
                (evidence/name).write_bytes(gzip.compress(block, compresslevel=0, mtime=0))
                arc['parts'].append({'file': name, 'raw_bytes': len(block), 'raw_sha256': hashlib.sha256(block).hexdigest()})
                index += 1
        (evidence/'archive.json').write_text(json.dumps(arc, indent=2)+'\n')
        for rel in ('source-a.tar.gz', 'preexecution-a.json', 'run-retained.sh', 'resources.txt',
                    'stage1-comparison.json', 'returned/raw-source-manifest.json', 'returned/retained-a.txt',
                    'returned/phase-b.txt', 'returned/other-c.txt', 'returned/score-d.txt', 'returned/audit-a/report.json'):
            file = args.retained/rel
            shutil.copyfile(file, evidence/(file.name+'.txt' if file.suffix == '.sh' else file.name))
        prior = args.retained.parent/'gate-barotropic-midpoint-20261206'
        for name in ('independent-subset-review.py', 'independent-subset-review.json'):
            shutil.copyfile(prior/name, evidence/('prior-stage-'+name))
    files = []
    for file in sorted(HERE.rglob('*')):
        if not file.is_file() or '__pycache__' in file.parts or file == HERE/'manifest.json':
            continue
        if file.stat().st_size >= 8_000_000:
            raise ValueError('oversized public file')
        files.append({'path': file.relative_to(HERE).as_posix(), 'bytes': file.stat().st_size, 'sha256': sha(file)})
    (HERE/'manifest.json').write_text(json.dumps({'schema': 1, 'files': files}, indent=2)+'\n')
    print(json.dumps({'members': len(files), 'maximum_bytes': max(f['bytes'] for f in files)}))


if __name__ == '__main__':
    main()
