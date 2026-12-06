"""Lossless public wrappers for all retained sources, controls and failures."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('retained',type=Path);p.add_argument('package',type=Path)
    args=p.parse_args();root=args.retained;package=args.package
    evidence=package/'evidence';parts=evidence/'parts'
    parts.mkdir(parents=True,exist_ok=False)
    selected=[]
    for prefix in ('inputs','returned','reviews'):
        for path in sorted((root/prefix).rglob('*')):
            if path.is_file():selected.append((path,path.relative_to(root).as_posix()))
    for path in sorted(root.glob('*')):
        if path.is_file() and path.suffix in ('.json','.sh'):
            selected.append((path,'receipts/'+path.name))
        elif path.is_file() and path.name.endswith('.tar.gz') and path.name.startswith(('source-','baseline-')):
            selected.append((path,'sources/'+path.name))
    members=[{'path':name,'bytes':path.stat().st_size,'sha256':sha(path)} for path,name in selected]
    archive=root/'complete-public-evidence.tar.gz'
    with archive.open('xb') as stream,gzip.GzipFile(fileobj=stream,mode='wb',mtime=0,compresslevel=6) as zipped:
        with tarfile.open(fileobj=zipped,mode='w|') as tf:
            for path,name in selected:
                info=tarfile.TarInfo(name);info.size=path.stat().st_size;info.mode=0o644;info.mtime=0
                with path.open('rb') as source:tf.addfile(info,source)
    records=[]
    with archive.open('rb') as source:
        index=0
        while raw:=source.read(6*1024*1024):
            name=f'complete-evidence.part{index:03d}.gz';target=parts/name
            target.write_bytes(gzip.compress(raw,compresslevel=0,mtime=0))
            decoded=gzip.decompress(target.read_bytes())
            if decoded!=raw:raise AssertionError('gzip fragment round trip')
            records.append({'file':'parts/'+name,'bytes':target.stat().st_size,'sha256':sha(target),
                            'raw_bytes':len(raw),'raw_sha256':hashlib.sha256(raw).hexdigest()})
            index+=1
    receipt={'format':'tar.gz split into raw fragments, each wrapped in gzip for browser download',
             'archive_bytes':archive.stat().st_size,'archive_sha256':sha(archive),'parts':records,'members':members}
    (evidence/'archive.json').write_text(json.dumps(receipt,indent=2)+'\n')
    direct=['score-b.json','modal-b.json','trace-checks.json','isolated-score.json','diagnostic-parity.json',
            'heldout-native-score-e.json','heldout-coupled-score-e.json','resources.txt','resources-heldout.txt',
            'lake-concentration-support.json','variable-clock-mode15.json']
    for name in direct:shutil.copyfile(root/'returned'/name,evidence/name)
    for name in ('preexecution-b.json','preexecution-e.json','linear-prediction-before-replay.json',
                 'prediction-heldout-before-outcomes.json'):
        shutil.copyfile(root/name,evidence/name)
    for path in (root/'reviews').iterdir():
        if path.is_file():shutil.copyfile(path,evidence/path.name)
    print(json.dumps({'raw_files':len(members),'raw_bytes':sum(m['bytes'] for m in members),
                      'archive_bytes':archive.stat().st_size,'public_fragments':len(records)},indent=2))
