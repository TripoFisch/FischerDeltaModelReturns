"""Immutable live publication for the user-selected November21 Chipps probe."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, io, json, subprocess, sys, tarfile
from pathlib import Path


def stream():
    base=Path('/srv/fdmr-data/publish/sf-bay-delta/20261205T0115Z')
    names={}
    for p in sorted(base.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(base)
        if p.suffix=='.json' or (p.suffix=='.fdf' and '2026-11-21'<=p.name[:10]<='2026-12-05'):
            names[str(rel)]=p
    total=sum(p.stat().st_size for p in names.values())
    if total>1_500_000_000:raise RuntimeError(f'Excess snapshot size {total}')
    manifest={'captured_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source':str(base),'files':{},
              'selection':'User identified Chipps Island November21; all available reach/variant files through December5, no scores used.'}
    with tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz') as t:
        for name,p in names.items():
            before=p.stat();data=p.read_bytes();after=p.stat()
            if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError(f'Changed {p}')
            manifest['files'][name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
            info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644;t.addfile(info,io.BytesIO(data))
        data=(json.dumps(manifest,indent=2)+'\n').encode();info=tarfile.TarInfo('probe-manifest.json');info.size=len(data);t.addfile(info,io.BytesIO(data))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stream',action='store_true');p.add_argument('--capture');a=p.parse_args()
    if a.stream:stream()
    else:
        out=Path(a.capture);out.parent.mkdir(parents=True,exist_ok=True)
        if out.exists():raise FileExistsError(out)
        with out.open('wb') as f:
            r=subprocess.run(['ssh','webserver','pct','exec','705','--','python3','-','--stream'],input=Path(__file__).read_bytes(),stdout=f,stderr=subprocess.PIPE,timeout=300)
        if r.returncode:raise RuntimeError(r.stderr.decode())
        print(json.dumps({'path':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}))
