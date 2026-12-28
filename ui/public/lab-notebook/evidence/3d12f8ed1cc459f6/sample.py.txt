"""Hydraulic sample bounds. Even the envelope can only rule out an explanation."""
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/"bay_fork_water_20261227"))
from hydrometry import hydro,sha,cycle

INLETS={"SUT":379,"SSS":383}
BANDS={"all":(0,332),"1-2":(0,48),"3-5":(48,120),"6-10":(120,240),"11-14":(240,332)}


def inputs():
    receipt=HERE/"prism.json"
    raw=HERE/"prism.npz"
    meta=json.loads(receipt.read_bytes())
    prev=json.loads(hydro.RECEIPT.read_bytes())
    assert meta["water_sha256"]==prev["water_sha256"]
    assert meta["origin"]==prev["origin"] and meta["end"]==prev["end"]
    for k,h in meta["sha256"].items():
        if k in ("capture_prism.py","prism.npz"):
            assert h==sha(HERE/k)
        else:
            assert h==prev["sha256"][k]
    with np.load(raw,allow_pickle=False) as f:
        v={k:(a.astype(float) if a.dtype.kind=="f" else a)for k,a in f.items()}
    old,gauges=hydro.inputs()
    keep=old["t"]>=meta["origin"]
    assert np.array_equal(old["t"][keep],v["t"])
    assert list(v["ids"][:2])==list(INLETS.values())
    assert np.all(v["v"]>0) and np.all(v["ref_v"]>0)
    for k in ("q","v","ref","ref_v","edges"):
        assert np.array_equal(v[k][:2],old[k][:2]) if k=="edges" else np.array_equal(v[k][:,:2],old[k][keep,:2])
    readings={}
    for i,(site,ch) in enumerate(INLETS.items()):
        section=v["sections_"+str(ch)]
        assert np.array_equal(section[:,[0,-1]],old["inst"][keep,i])
        t,y,_=hydro.compare(old,gauges,site,ch)
        mask=(v["t"]>meta["origin"])&(v["t"]%900==0)
        assert np.array_equal(t,v["t"][mask])
        readings[site]=y
    sources=[Path(__file__),raw,receipt,HERE/"capture_prism.py",hydro.RECEIPT,hydro.WATER,
             hydro.HISTORY,Path(hydro.__file__),BASE/"bay_fork_water_20261227/hydrometry.py",
             BASE/"bay_fork_stage_20261227/fork.py"]
    return v,meta,readings,mask,{z.relative_to(BASE).as_posix():sha(z) for z in sources}


def score(t,x,y,full):
    assert np.isfinite(x).all()
    diff=x-y
    s=dict(**hydro.stat(diff),mae=float(abs(diff).mean()),
           wrong=int(((x<0)!=(y<0)).sum()),upstream=int(((x<0)&(y>=0)).sum()))
    if full and np.ptp(x):
        s["tide"]=cycle(t,x,y)
    return s


def evaluate():
    v,meta,readings,mask,files=inputs()
    t=v["t"][mask]
    hours=(t-meta["origin"])/3600
    scores={}
    for i,(site,ch) in enumerate(INLETS.items()):
        y,control,other,hold=readings[site].T
        ends=v["q"][mask,i]
        ref=v["ref"][mask,i]
        sections=v["sections_"+str(ch)][mask]
        members=np.column_stack([sections,ends])
        lower,upper=members.min(axis=1),members.max(axis=1)
        ideal=np.clip(y,lower,upper)
        methods={"Sturgeon":control,"DSM2":other,"hold":hold,
                 "weighted_up":ends[:,0],"weighted_down":ends[:,1],
                 "DSM2_up":ref[:,0],"DSM2_down":ref[:,1],
                 **{"point_"+str(j):x for j,x in enumerate(sections.T)},
                 "bound_only":ideal}
        scores[site]={}
        for name,(start,end) in BANDS.items():
            ok=(hours>start)&(hours<=end)&np.isfinite(y)
            row=dict(n=int(ok.sum()),supported=bool(ok.sum()>=24),
                     every_wrong=int((((upper<0)&(y>=0))|((lower>=0)&(y<0)))[ok].sum()))
            row["methods"]={k:score(t[ok],x[ok],y[ok],name=="all" and k!="bound_only")
                            for k,x in methods.items()}
            assert row["methods"]["bound_only"]["wrong"]==row["every_wrong"]
            scores[site][name]=row
    return dict(scores=scores,source=files)
