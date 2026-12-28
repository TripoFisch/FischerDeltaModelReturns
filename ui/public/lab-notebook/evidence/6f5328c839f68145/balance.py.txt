"""Integrate supply, export, storage and correction differences separately."""
from pathlib import Path
import sys
import json
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"bay_marsh_restart_20261228"
sys.path.insert(0,str(PRIOR))
from branch_score import sha

CASES=("nov02","nov19")
CHANNELS=(489,490)
BANDS={"1-2":(0,48),"3-5":(48,120),"6-10":(120,240),"11-14":(240,336),"all":(0,336)}
STEP=12


def read(case,mode):
    stem=case+"-"+mode
    p=HERE/("flux-"+stem+".npz")
    metadata=p.with_suffix(".json")
    info=json.loads(metadata.read_bytes())
    prior=PRIOR/("wetstart-"+stem+".json")
    record=json.loads(prior.read_bytes())
    full=(record["end"]-record["origin"])//300
    assert info["dt"]==300 and info["nodes"]==[[373,398],[398,399]]
    files=[HERE/"track.py",prior,prior.with_suffix(".npz"),p,PRIOR/"solve.py",PRIOR/"initialize.py",
           HERE.parents[2]/"python/fdmr_plugins/transport/__init__.py"]
    assert info["sources"]=={f.name:sha(f)for f in files}
    assert info["sources"][prior.with_suffix(".npz").name]==record["sources"][prior.with_suffix(".npz").name]
    with np.load(p,allow_pickle=False) as a:
        m,v,f=a["mass"],a["volume"],a["flux"]
        assert f.shape==(full,2,2,4) and m.shape==v.shape==(full+1,2)
        assert (f>=0).all() and (v>0).all() and (m>=0).all()
    return m,v,f,{**info["sources"],metadata.name:sha(metadata)}


def residual(x,flows):
    diff=x[1:]-x[0]-np.cumsum((flows[:,:,0]-flows[:,:,1]).sum(axis=1))
    scale=max(float(x[0]),float(x[-1]),float(flows[:,:,0].sum()),float(flows[:,:,1].sum()),1.)
    return dict(initial=float(x[0]),final=float(x[-1]),residual=float(diff[-1]),
                worst=float(abs(diff).max()),relative=float(abs(diff).max()/scale))


def flow_band(m,v,f,lo,hi):
    i,j=int(lo*STEP),min(int(hi*STEP),len(f))
    flux=f[i:j]
    result=dict(hours=(j-i)/STEP,water=residual(v[i:j+1],flux[:,:,:2]),
                salt=residual(m[i:j+1],flux[:,:,2:]))
    for tag,(a,b,x,y)in zip(("up","down"),flux.sum(axis=0),strict=True):
        result[tag]=dict(in_m3=float(a),out_m3=float(b),in_ec=float(x/a)if a else None,
                         out_ec=float(y/b)if b else None,net=float(x-y))
    up,down=result["up"],result["down"]
    if up["in_ec"] is not None and down["in_ec"] is not None:
        result["down_minus_up"]=down["in_ec"]-up["in_ec"]
    if up["out_ec"] is not None and down["out_ec"] is not None:
        result["down_minus_up_export"]=down["out_ec"]-up["out_ec"]
    return result


def difference(m,f,initial):
    result={}
    for tag,(lo,hi)in BANDS.items():
        i,j=lo*STEP,min(hi*STEP,len(f))
        q=f[i:j,:,2:]
        r=residual(m[i:j+1],q)
        result[tag]=dict(begin=float(m[i]),end=float(m[j]),in_out=q.sum(axis=0).tolist(),
                         max_fraction=float(abs(m[i:j+1]).max()/abs(initial)),
                         residual_fraction=r["worst"]/abs(initial))
    def first(ok):
        found=np.flatnonzero(ok)
        return float(found[0]/STEP)if len(found)else None
    x=m/initial
    for key,cut in [("half",.5),("tenth",.1)]:
        t=first(abs(x)<cut)
        result[key]=dict(hours=t,later=float(abs(x[int(t*STEP):]).max())if t is not None else None)
    result["opposite_h"]=first(x<0)
    result["after48"]=float(abs(x[48*STEP:]).max())
    result["after120"]=float(abs(x[120*STEP:]).max())
    return result


def evaluate():
    hashes={}
    outputs={}
    comparison=json.loads((PRIOR/"branch_score.json").read_bytes())["scores"]
    for case in CASES:
        table=outputs[case]={}
        m0,v0,f0,files=read(case,"reserve")
        hashes.update(files)
        m1,v1,f1,files=read(case,"double")
        hashes.update(files)
        np.testing.assert_array_equal(v0,v1)
        np.testing.assert_array_equal(f0[:,:,:,:2],f1[:,:,:,:2])
        assert m1[0,0]==m0[0,0] and m1[0,1]!=m0[0,1]
        for i,c in enumerate(CHANNELS):
            row=table[str(c)]={}
            target=comparison[case]["stations"][("FFFC1","RYEC1")[i]]
            row["measured_pairs"]={band:{k:d[k]for k in ("n","hold","mean","free","reserve","double")}
                                     for band,d in target.items() if band in BANDS}
            for mode,m,v,f in (("reserve",m0,v0,f0),("double",m1,v1,f1)):
                row[mode]={band:flow_band(m[:,i],v[:,i],f[:,i],lo,hi)
                           for band,(lo,hi)in BANDS.items()}
            row["difference"]=difference(m1[:,i]-m0[:,i],f1[:,i]-f0[:,i],m1[0,1]-m0[0,1])
    for p in [Path(__file__),PRIOR/"branch_score.json"]:
        hashes[p.name]=sha(p)
    return dict(scores=outputs,source=hashes)
