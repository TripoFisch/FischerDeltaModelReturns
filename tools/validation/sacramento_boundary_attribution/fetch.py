"""Bounded primary-source acquisition; failures and original bytes are evidence."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SOURCES = json.loads((Path(__file__).parent/'sources.json').read_text())

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def acquire(folder, sources=SOURCES, plan_dir=None):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=False)
    plan_dir=Path(plan_dir or Path(__file__).parent)
    freeze=json.loads((plan_dir/'freeze.json').read_text())
    if sha(plan_dir/'plan.json')!=freeze['plan_sha256']:
        raise ValueError('Frozen plan changed')
    (folder/'declaration.json').write_text(json.dumps({'freeze':freeze,'sources':sources,'started_utc':datetime.now(timezone.utc).isoformat(),'code_sha256':sha(__file__)},indent=2)+'\n')
    manifest=[]
    for name,url in sources.items():
        entry={'name':name,'url':url,'requested_utc':datetime.now(timezone.utc).isoformat()};raw=b''
        try:
            with urlopen(Request(url,headers={'User-Agent':'FDMR-public-boundary-attribution/1'}),timeout=30) as response:
                entry.update(status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'))
                raw=response.read(7_900_001)
                if len(raw)>7_900_000:entry['error']='Capped partial response; scientifically ineligible'
        except HTTPError as exc:
            entry.update(status=exc.code,error=str(exc));raw=exc.read(7_900_000)
        except Exception as exc:
            entry['error']=type(exc).__name__+': '+str(exc)
        if raw:
            suffix='.pdf' if raw.startswith(b'%PDF') else '.json' if raw[:1] in (b'[',b'{') else '.html'
            path=folder/(name+suffix);path.write_bytes(raw)
            entry.update(path=path.name,bytes=len(raw),sha256=sha(path))
        manifest.append(entry)
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(json.dumps({k:entry[k] for k in ('name','status','bytes','error') if k in entry}),flush=True)
    return manifest

if __name__=='__main__':
    acquire(sys.argv[1])
