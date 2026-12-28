"""Passive station scores from the exact historical branch solution."""
from pathlib import Path
import json
import sys
import numpy as np
from fdmr_plugins.salinity import from_conductance

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
OBS=BASE/"bay_mallard_sensors_20261228"
PROV=BASE/"bay_mallard_provisional_20261228"
sys.path[:0]=[str(PROV),str(OBS)]
import paired_rush as provisional
import salt_clock as sc
from salt_clock import H,M2,sha
SITES=("FFFC1","RYEC1","381142122015801")
CASES=("nov02","nov19")
BANDS={"all":(0,336),"1-2":(0,48),"3-5":(48,120),"6-10":(120,240),
       "11-14":(240,336),"14":(312,336)}


def repeat(a,issue,t):
    b=a[(a[:,0]>issue-49*H)&(a[:,0]<=issue)&(a[:,0]%900==0)]
    if len(b)<156 or issue-b[-1,0]>3*H:
        return None
    def design(s):
        x=(s-issue)*2*np.pi/(2*M2*H)
        return np.column_stack([np.ones_like(x),np.sin(x),np.cos(x),np.sin(2*x),np.cos(2*x)])
    co,_,rank,_=np.linalg.lstsq(design(b[:,0]),b[:,1],rcond=None)
    if rank!=5:
        return None
    return design(t)@co


def readings():
    _,_,files=provisional.load()
    a,_=sc.observations()
    with np.load(PROV/"provisional.npz",allow_pickle=False) as f:
        a.update(dict(f))
    return {k:a[k+("_salinity" if k in SITES[:2]else "_specific_conductance")]for k in SITES},files


def inputs(case):
    a,files=readings()
    p=HERE/("branchsalt-"+case+".npz")
    archive=BASE/("bay_marsh_20261227/november.json" if case=="nov19" else "bay_seasons_20261227/nov02.json")
    hist=json.loads(archive.read_bytes())
    ref=hist if case=="nov19" else hist["control"]
    report=json.loads(p.with_suffix(".json").read_bytes())
    assert report["case"]==case and report["water"]==hist["own_water_sha256"]
    assert report["control"]==ref["prediction_sha256"]
    assert report["origin"]==hist["origin"] and report["end"]==hist["end"]
    project=BASE.parents[1]
    sources=[HERE/"capture.py",archive,BASE/"assimilation/forecast_origin.py",p,
             project/"python/fdmr_plugins/transport/assimilate.py"]
    geom=[OBS/"marsh_map.json",OBS/"subset.json"]
    assert report["sha256"]=={s.name:sha(s)for s in sources}
    assert report["sources"]=={s.name:sha(s)for s in geom}
    for path in [*sources,*geom,p.with_suffix(".json"),Path(__file__),project/"python/fdmr_plugins/salinity.py"]:
        files[path.relative_to(project).as_posix()]=sha(path)
    issue=hist["origin"]
    with np.load(p,allow_pickle=False) as f:
        t=f["t"]
        assert np.array_equal(t,np.arange(issue+900,hist["end"]+1,900))
        values={}
        for i,s in enumerate(SITES):
            r=a[s]
            obs={u:y for u,y,_ in r}
            measured=np.array([obs.get(u,np.nan)for u in t])
            pre=r[(r[:,0]<=issue)&(r[:,0]>=issue-6*H)]
            methods={}
            allowed=(pre[:,2]>=pre[:,0])&(pre[:,2]<=issue)
            if len(pre):
                methods["hold"]=np.full(len(t),pre[-1,1])
            trial=repeat(r,issue,t)
            if trial is not None:
                methods["tide"]=trial
            columns=[report["columns"].index(s+"-"+str(j)) for j in range(6)]
            profiles={}
            for mode in ("free","analysis"):
                y=f[mode][:,columns]
                assert np.isfinite(y).all()
                if i<2:
                    y=from_conductance(y)
                profiles[mode]=y
                methods[mode]=y[:,0]
                methods[mode+"_mid"]=y[:,3]
            values[s]=(measured,methods,profiles,dict(recent=len(pre),by_receipt=int(allowed.sum())))
    return t,(t-issue)/H,values,files


def score(y,x):
    err=x-y
    return dict(bias=float(err.mean()),mae=float(abs(err).mean()),rms=float(np.mean(err**2)**.5))


def stats(t,h,y,methods):
    out={}
    for band,(lo,hi) in BANDS.items():
        ix=(h>lo)&(h<=hi)&np.isfinite(y)
        n=int(ix.sum())
        out[band]=r=dict(n=n,supported=n>=24,missing=int(((h>lo)&(h<=hi)).sum()-n))
        if n:
            r.update({k:score(y[ix],x[ix]) for k,x in methods.items()})
    return out


def evaluate():
    scores={}
    files={}
    for case in CASES:
        t,h,values,source=inputs(case)
        files.update(source)
        scores[case]={s:dict(receipt=eligible,bands=stats(t,h,y,methods))
              for s,(y,methods,_,eligible) in values.items()}
    return dict(scores=scores,source=files)
