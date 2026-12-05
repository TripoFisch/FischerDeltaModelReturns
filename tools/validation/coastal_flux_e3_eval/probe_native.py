"""Compare decoded-FDF Python oracle to actual native particle sampling."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import numpy as np

def local_module(name):
    spec=importlib.util.spec_from_file_location('coastal_e3_'+name,Path(__file__).with_name(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


Sampler=local_module('sampler').Sampler
_writer=local_module('write_candidate');FIELD_NAMES=_writer.FIELD_NAMES;SERIES_SHA=_writer.SERIES_SHA


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(root):
    import fdmr_py
    geo=json.loads((root/'geometry/coast.json').read_text())
    rows={k:[] for k in ['u','v','level',*FIELD_NAMES]};times=[];days=[]
    for path in sorted((root/'coast').glob('*.fdf')):
        _,dims,n,layers,steps,start,step,fields=fdmr_py.read_field_file(str(path))
        if dims!=2 or layers!=1 or n!=len(geo['x']) or step!=3600:raise ValueError('Unexpected field geometry/clock')
        data={k:np.asarray(v,float).reshape(steps,n) for k,_,v in fields}
        for k in rows:rows[k].append(data[k])
        times.extend(start+np.arange(steps)*step);days.append(path)
    rows={k:np.concatenate(v) for k,v in rows.items()}
    sampler=Sampler(times,np.c_[geo['x'],geo['y']],geo['triangles'],geo['depth_m'],
                    rows['level'],rows['u'],rows['v'],*[rows[k] for k in FIELD_NAMES])
    return sampler,geo,days


def points(tri):
    # Each triangle's own vertices explicitly test discontinuous tangential
    # traces rather than allowing a nearest/containing-cell choice to hide it.
    weights=np.array([[1/3]*3,[1,0,0],[0,1,0],[0,0,1]],float)
    return np.repeat(np.arange(len(tri)),4),np.tile(weights,(len(tri),1))


def main():
    p=argparse.ArgumentParser();p.add_argument('--fields',type=Path,required=True)
    p.add_argument('--binary',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--series',type=Path,required=True,help='frozen source series for exact F32 surface/bed views')
    p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    sampler,geo,days=load(a.fields/'branches/E3')
    field_receipt=json.loads((a.fields/'receipt.json').read_text())
    ids,weights=points(sampler.tri)
    hours=sorted({i+fraction for i in [0,72,168,335] for fraction in [0,.25,.5,.75]}|{336})
    times=sampler.t[0]+np.array(hours)*3600
    if sha(a.series)!=SERIES_SHA:raise ValueError('Frozen view source differs')
    with np.load(a.series) as source:
        if not np.array_equal(source['t'],sampler.t):raise ValueError('View clock differs')
        view_u=source['coast_control_u_views'];view_v=source['coast_control_v_views']
    if not np.isfinite(view_u).all() or not np.isfinite(view_v).all():raise ValueError('View source has invalid support')
    import fdmr_py
    views=a.out/'views';views.mkdir();viewpaths=[]
    for path in days:
        reach,_,n,_,steps,start,step,_=fdmr_py.read_field_file(str(path));ix=np.searchsorted(sampler.t,start+np.arange(steps)*step)
        target=views/path.name
        fdmr_py.write_field_file(str(target),reach,3,n,2,steps,start,step,
                                [('u','m/s',False,view_u[ix].ravel().tolist()),('v','m/s',False,view_v[ix].ravel().tolist())])
        back=fdmr_py.read_field_file(str(target))
        values={k:np.asarray(v).reshape(steps,2,n) for k,_,v in back[7]}
        if not np.array_equal(values['u'],view_u[ix]) or not np.array_equal(values['v'],view_v[ix]):raise ValueError('View F32 roundtrip differs')
        viewpaths.append(target)
    spec={'geometry':geo,'days':[str(p) for p in days],'views':[str(p) for p in viewpaths],'times':times.tolist(),'view':'mean',
          'points':[{'triangle':int(i),'weights':w.tolist()} for i,w in zip(ids,weights,strict=True)]}
    specs=[]
    for view in ['mean','surface','bed']:
        specpath=a.out/('spec-'+view+'.json');specpath.write_text(json.dumps({**spec,'view':view},separators=(',',':'),allow_nan=False)+'\n');specs.append(specpath)
    if a.prepare_only:
        print(json.dumps({'points':len(ids),'times':len(times),'commands':[[str(a.binary),str(p),str(a.out/(p.stem+'.jsonl'))] for p in specs]}));return
    maximum=np.zeros(3);per_time=[];outputs=[]
    for view,specpath in zip(['mean','surface','bed'],specs,strict=True):
        output=a.out/(specpath.stem+'.jsonl')
        subprocess.run([str(a.binary),str(specpath),str(output)],check=True,timeout=600)
        rows=[json.loads(line) for line in output.read_text().splitlines()]
        if [r['time'] for r in rows]!=times.tolist():raise ValueError('Native probe clock changed')
        vector=None if view=='mean' else view_u[:,0 if view=='surface' else 1]+1j*view_v[:,0 if view=='surface' else 1]
        for r in rows:
            velocity,depth=sampler.at(r['time'],ids,weights,view=vector)
            expected=np.c_[velocity.real,velocity.imag,depth];observed=np.asarray(r['values'])
            if observed.shape!=expected.shape or not np.isfinite(observed).all():raise ValueError('Native query missing/nonfinite')
            error=np.max(abs(observed-expected),axis=0);maximum=np.maximum(maximum,error)
            per_time.append({'view':view,'time':r['time'],'max_absolute_error':error.tolist()})
        outputs.append({'view':view,'spec_sha256':sha(specpath),'native_output_sha256':sha(output)})
    passed=bool(np.all(maximum<=1e-9))
    receipt={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'pass':passed,'tolerance':1e-9,
             'evaluation_mode':field_receipt['mode'],'promotion_forbidden':field_receipt['promotion_forbidden'],'native_candidate_eligible':field_receipt['native_candidate_eligible'],
             'points':len(ids),'times':len(times),'views':3,'queries':3*len(ids)*len(times),'max_absolute_error':maximum.tolist(),
             'per_time':per_time,'binary_sha256':sha(a.binary),'outputs':outputs,'source_sha256':sha(__file__),
             'series_sha256':sha(a.series),'view_fdf_sha256':[{'file':str(p),'sha256':sha(p)} for p in viewpaths],
             'sampler_sha256':sha(Path(__file__).with_name('sampler.py')),
             'geometry_sha256':sha(a.fields/'branches/E3/geometry/coast.json'),
             'field_receipt_sha256':sha(a.fields/'receipt.json'),
             'scope':'Actual native mean/surface/bed carriers versus independent decoded-FDF oracle at all triangle centroids and own vertices. Exact unchanged F32 views supplied separately for this probe; dissolved dye uses mean carrier. Fixed four adjacent-hour development windows plus final endpoint; not every experiment time or particle integration test.'}
    (a.out/'receipt.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:receipt[k] for k in ['pass','queries','max_absolute_error']}))
    if not passed:raise SystemExit('Native carrier parity failed')


if __name__=='__main__':main()
