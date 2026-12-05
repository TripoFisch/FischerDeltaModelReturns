"""Freeze complete executed control sources, specifications and ledgers (<8 MB/file)."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('executed', type=Path)
    p.add_argument('summary', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    payload = a.output/'payload'
    payload.mkdir()
    for name in ['source','specs','reference','runs']:
        shutil.copytree(a.executed/name,payload/name)
    for path in a.executed.iterdir():
        if path.is_file():
            shutil.copyfile(path,payload/path.name)
    shutil.copyfile(a.summary,payload/'results.json')
    here = Path(__file__).resolve().parent
    for name in ['summarize.py','reproduce.py','package_public.py']:
        shutil.copyfile(here/name,payload/name)
    files = sorted(path for path in payload.rglob('*') if path.is_file())
    # Keep executed source/specification bytes together; full raw logs are
    # partitioned only for the existing public notebook's artifact-size limit.
    source = [f for f in files if f.relative_to(payload).parts[0] not in ['runs','reference']]
    rest = [f for f in files if f not in source]
    groups = [source]
    for i in range(0,len(rest),12):
        groups.append(rest[i:i+12])
    artifacts = []
    for i,group in enumerate(groups):
        path = a.output/f'controls-{i:02d}.tar.gz'
        with tarfile.open(path,'w:gz') as archive:
            for file in group:
                archive.add(file,arcname=file.relative_to(payload).as_posix())
        assert path.stat().st_size < 8_000_000, (path,path.stat().st_size)
        artifacts.append({'file':path.name,'sha256':sha(path),'bytes':path.stat().st_size})
    manifest = {'schema':1,'scope':'Control-only evidence. Full executed source, unchanged forcing hashes, specifications, legacy reference logs and support-aware raw logs; no candidate.',
                'execution_sha256':sha(payload/'execution.json'),'results_sha256':sha(payload/'results.json'),
                'files':[{'file':f.relative_to(payload).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size} for f in files],
                'artifacts':artifacts,'external_forcing':'105 exact SHA-256-bound field files remain on compute; all summary arithmetic and parity checks reproduce from this public payload without them.'}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    shutil.copyfile(payload/'results.json',a.output/'results.json')
    print(json.dumps({'manifest_sha256':sha(a.output/'manifest.json'),'payload_files':len(files),'artifacts':artifacts}))


if __name__ == '__main__':
    main()
