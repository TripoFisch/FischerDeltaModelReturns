"""Separate persistent and within-day error at paired gauges after scoring."""
from pathlib import Path
import json
import numpy as np
from crossing import CASES, split, sha, rt, direct
from cycle import WINDOWS, PAIRS


def partition(signal,valid,start,period):
    blocks=[]
    for j in range(start,len(valid)-period+1,period):
        chosen=slice(j,j+period)
        keep=valid[chosen]
        if keep.sum()*5>=4*period:
            blocks.append(signal[chosen][keep])
    if not blocks:
        return dict(n=0,blocks=0)
    pooled=np.concatenate(blocks)
    base=pooled.mean()
    fixed=len(pooled)*base**2
    slow=sum(len(b)*(b.mean()-base)**2 for b in blocks)
    fast=sum(np.dot(b-b.mean(),b-b.mean()) for b in blocks)
    total=np.dot(pooled,pooled)
    np.testing.assert_allclose(fixed+slow+fast,total,rtol=1.e-12,atol=1.e-8)
    return dict(n=len(pooled),blocks=len(blocks),bias=base,fixed=fixed,slow=slow,fast=fast,total=total)


def collect(c,row):
    _,_,codes=direct(c)
    with np.load(rt.HERE/(c+"-margin.npz")) as stream:
        base,t=stream["y"],stream["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as stream:
        actual=stream["actual"]
        np.testing.assert_array_equal(stream["t"],t)
    assert len(t)==row["total"] and (np.diff(t)==900).all()
    for key,x in (("base",base),("times",t),("observed",actual)):
        assert row["inputs"][key]==sha(x.tobytes())
    out={}
    for pair in PAIRS:
        left,right=map(codes.index,pair.split("_"))
        a,b,x,y=(z[:,k].astype(float) for z,k in
                 ((actual,left),(actual,right),(base,left),(base,right)))
        valid=np.isfinite(a)&np.isfinite(b)
        assert split(a[valid],b[valid],x[valid],y[valid])==row["same"][pair]
        terms=dict(shared=.5*((x-a)+(y-b)),difference=.5*((x-a)-(y-b)))
        out[pair]={label:{term:partition(s,valid,j,p) for term,s in terms.items()}
                   for label,(j,p) in WINDOWS.items()}
    return out


def bench():
    a=np.repeat([1.,3.],100)
    b=np.tile([-1.,1.],100)
    valid=np.ones(len(a),dtype=bool)
    case=partition(a+b,valid,0,100)
    assert case==dict(n=200,blocks=2,bias=2.,fixed=800.,slow=200.,fast=200.,total=1200.)
    valid[:20]=False
    assert partition(a,valid,0,100)["n"]==180
    valid[20]=False
    assert partition(a,valid,0,100)["n"]==100
    assert partition(a,valid,50,100)["blocks"]==1


if __name__=="__main__":
    bench()
    ledger={c:json.loads(Path(c+"-crossing.json").read_bytes()) for c in CASES}
    details={c:collect(c,ledger[c]) for c in CASES}
    Path("levels.json").write_text(json.dumps(details,allow_nan=False,default=float,separators=(",",":"))+"\n")
