"""Read-only CT705 file snapshot; stream a bounded tar archive to stdout."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile


def stream():
    root=Path('/srv/fdmr-data')
    names={}
    missing=[]
    def add(source,name):
        if source.is_file(): names[name]=source
        else: missing.append(str(source))
    bay=root/'bay/sf-bay-delta'
    coast=root/'coast/sf-bay-delta'
    for key in ['mesh.npz','mesh.settings.json','hfradar_ucsdHfrW2.npz','hfradar_ucsdHfrW2.status.json']:
        add(bay/key,'bay/'+key)
    for key in ['grid.npz','grid.settings.json','hfradar_ucsdHfrW2.npz','hfradar_ucsdHfrW2.status.json']:
        add(coast/key,'coast/'+key)
    for p in sorted((coast/'boxes').glob('*.npz')):add(p,'coast/boxes/'+p.name)
    dates=[]
    for start in ['2026-11-26','2026-12-02']:
        t=dt.datetime.fromisoformat(start).replace(tzinfo=dt.timezone.utc)
        for h in range(49):
            day=t+dt.timedelta(hours=h);name=day.strftime('%Y%m%dT%H%MZ.npz')
            add(bay/'hours'/name,'bay/hours/'+name)
            dates.append(day.strftime('%Y-%m-%d'))
    publication={
      'bay_publication':bay/'published/20261204T2100Z',
      'coast_publication':coast/'published/20261204T0300Z',
      'regional_publication':root/'publish/sf-bay-delta/20261205T0115Z',
      'delta_publication':root/'delta/sf-bay-delta/published/20261205T0015Z'}
    for key,pub in publication.items():
        for name in ['reach.json','index.json']:
            if (pub/name).exists():add(pub/name,key+'/'+name)
        for name in ['bay','coast','delta']:
            add(pub/'geometry'/f'{name}.json',key+f'/geometry/{name}.json')
            for f in sorted((pub/name).glob('*.fdf')):
                if any(f.name.startswith(day) for day in set(dates)):add(f,key+'/'+name+'/'+f.name)
    size=sum(p.stat().st_size for p in names.values())
    if size>600_000_000:raise RuntimeError(f'Snapshot exceeds600MB: {size}')
    manifest={'captured_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':{},
              'missing_optional_or_required':missing,'publication_paths':{k:str(v) for k,v in publication.items()},
              'note':'Exact read bytes; no production writes or live SQLite access. No scores inspected.'}
    with tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz') as archive:
        for name,path in sorted(names.items()):
            before=path.stat();data=path.read_bytes();after=path.stat()
            if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
                raise RuntimeError(f'File changed during snapshot: {path}')
            manifest['files'][name]={'source':str(path),'bytes':len(data),'mtime_ns':before.st_mtime_ns,
                                     'sha256':hashlib.sha256(data).hexdigest()}
            info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644
            archive.addfile(info,io.BytesIO(data))
        data=(json.dumps(manifest,indent=2)+'\n').encode()
        info=tarfile.TarInfo('input-manifest.json');info.size=len(data);info.mode=0o644
        archive.addfile(info,io.BytesIO(data))


def capture(out):
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError(out)
    code=Path(__file__).read_bytes()
    with out.open('wb') as f:
        p=subprocess.run(['ssh','webserver','pct','exec','705','--','python3','-','--stream'],
                         input=code,stdout=f,stderr=subprocess.PIPE,timeout=240)
    if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace'))
    with tarfile.open(out) as t:
        manifest=json.load(t.extractfile('input-manifest.json'))
    print(json.dumps({'archive':str(out),'bytes':out.stat().st_size,'files':len(manifest['files']),
                      'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
                      'missing':manifest['missing_optional_or_required']},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stream',action='store_true');p.add_argument('--capture')
    a=p.parse_args()
    if a.stream:stream()
    elif a.capture:capture(a.capture)
    else:p.error('Choose --stream or --capture')
