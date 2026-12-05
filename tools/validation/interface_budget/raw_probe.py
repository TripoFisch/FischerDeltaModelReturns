"""Extract unchanged raw SFBOFS u/v at exactly the published Bay nodes."""
import datetime as dt,hashlib,io,json,subprocess,sys,tarfile
from pathlib import Path

def stream():
    import numpy as np
    from scipy.spatial import cKDTree
    base=Path('/srv/fdmr-data/bay/sf-bay-delta');g=json.loads((base/'published/20261204T2100Z/geometry/bay.json').read_text())
    m=np.load(base/'mesh.npz');dist,ix=cKDTree(np.c_[m['x'],m['y']]).query(np.c_[g['x'],g['y']])
    if max(dist)>1:raise ValueError('Node identity failure')
    manifest={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'node_distance_max_m':float(max(dist)),'files':{},'missing':[],
              'scope':'Counterfactual raw/remapped SFBOFS velocities only, selected by published node identity, no new simulation and no score tuning. Other published state remains controlled by replay caller.'}
    with tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz') as t:
        for hour in range(337):
            d=dt.datetime(2026,11,21,tzinfo=dt.timezone.utc)+dt.timedelta(hours=hour);name=d.strftime('%Y%m%dT%H%MZ.npz');p=base/'hours'/name
            if not p.exists():manifest['missing'].append(name);continue
            original=p.read_bytes();r=np.load(io.BytesIO(original));fields={}
            for k in ['u','v','level','u_views','v_views']:
                if k in r:fields[k]=r[k][...,ix]
            buf=io.BytesIO();np.savez_compressed(buf,**fields);data=buf.getvalue();info=tarfile.TarInfo('raw-bay/'+name);info.size=len(data);info.mode=0o644;t.addfile(info,io.BytesIO(data))
            manifest['files'][name]={'source_sha256':hashlib.sha256(original).hexdigest(),'derived_sha256':hashlib.sha256(data).hexdigest(),'fields':list(fields)}
        data=(json.dumps(manifest,indent=2)+'\n').encode();info=tarfile.TarInfo('raw-probe-manifest.json');info.size=len(data);t.addfile(info,io.BytesIO(data))

if __name__=='__main__':
    if '--stream' in sys.argv:stream()
    else:
        out=Path(sys.argv[1])
        if out.exists():raise FileExistsError(out)
        with out.open('wb') as f:
            p=subprocess.run(['ssh','webserver','pct','exec','705','--','/home/fdmr/venv/bin/python','-','--stream'],input=Path(__file__).read_bytes(),stdout=f,stderr=subprocess.PIPE,timeout=180)
        if p.returncode:raise RuntimeError(p.stderr.decode())
        print(json.dumps({'archive':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size}))
