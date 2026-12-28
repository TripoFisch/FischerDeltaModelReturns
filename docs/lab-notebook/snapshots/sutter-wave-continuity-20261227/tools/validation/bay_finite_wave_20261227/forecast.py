"""Evaluate the preserved water solutions at their native times and common gauges."""
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
NOV=HERE.parent/"bay_november_20261227"
INLET=HERE.parent/"bay_inlet_20261227"
FLOW=HERE.parent/"bay_confluence_20261227"
sys.path.insert(0,str(NOV))
import hydro
import finite as f
from finite import n
from skill import digest

FIELDS=("original","DSM2","hold","mean","american","pulse","recent","relay")
GAUGES={"11447650":414,"FPT":414,"SUT":379,"SSS":383,"SDC":421,"Mallard":489}


def compare(q):
    valid=q[np.isfinite(q[:,0])]
    assert np.isfinite(valid).all()
    obs=valid[:,0]
    out=dict(n=len(obs),observed_mean=float(obs.mean()),supported=len(obs)>=48)
    for k,v in zip(FIELDS,valid.T[1:],strict=True):
        out[k]=dict(**hydro.stat(v-obs),mae=float(np.abs(v-obs).mean()),
                    wrong_sign=int(((v<0)!=(obs<0)).sum()))
    return out


def reference(key, original, count, r):
    # Rebuild the 25 h block means directly on 15 minute ticks using the
    # earlier control and independent tail formulas for the finite solutions.
    raw,geometry=n.inputs()
    issue=int(original["origin"])
    past,means=n.history(raw["november"],issue)
    lag,flags=n.times(geometry,means)
    assert lag==r["lag"] and flags==r["extrapolated"]
    t=np.arange(1,1+count*100)*n.DT
    prior=n.signals.observe(past[n.F],issue+n.PRIOR)
    total=np.full(len(t),float(prior.mean()))
    for k in (n.A,n.V):
        delay=lag[k]
        samples=past[k]
        arriving=np.interp(issue+n.PRIOR-delay,*samples.T).mean()
        current=np.interp(issue+np.minimum(t-delay,0.),*samples.T)
        if key=="relay" and k==n.V:
            # Follow the upstream gauges one at a time, after local support ends.
            for upstream in (n.W,n.C):
                s=past[upstream]
                elapsed=np.clip(t-delay,0.,lag[upstream])
                y=issue-lag[upstream]
                current+=np.interp(y+elapsed,*s.T)-np.interp(y,*s.T)
                delay+=lag[upstream]
        if key=="american":
            total+=current-arriving
        else:
            goal=arriving if key!="recent" else np.mean(np.interp(issue+n.PRIOR,*samples.T))
            total+=current-arriving+np.interp(t,[delay,delay+25*3600],[0.,1.])*(goal-current)
    return n.blocks(total)


def evaluate():
    original,obs=hydro.inputs()
    pre=original["t"]<=original["origin"]
    meta=json.loads(hydro.RECEIPT.read_bytes())
    sources=[Path(__file__),NOV/"hydro.py",NOV/"forcing.py",hydro.WATER,hydro.RECEIPT,
             hydro.GAUGES,hydro.HISTORY,HERE/"solve.py",FLOW/"network.py",FLOW/"junctionflow.json"]
    cases={}
    balances={}
    for key in FIELDS[3:]:
        file=NOV/"held.npz" if key=="mean" else (INLET/"inlet-american.npz" if key=="american" else HERE/f"finite-{key}.npz")
        receipt=NOV/"forcing.json" if key=="mean" else file.with_suffix(".json")
        r=json.loads(receipt.read_bytes())
        sources.extend([file,receipt])
        for p in (file,hydro.HISTORY,NOV/"capture.py"):
            assert r["sha256"][p.name]==digest(p)
        if key!="mean":
            trial=INLET if key=="american" else HERE
            scripts=[trial/"solve.py",FLOW/"network.py",FLOW/"junctionflow.json"]
            if key!="american":
                scripts.append(HERE/"finite.py")
            for p in scripts:
                assert r["sha256"][p.name]==digest(p)
            assert key==r["method"]
        assert r["issue"]==original["origin"]
        data=original.copy()
        with np.load(file,allow_pickle=False) as z:
            for k in z.files:
                data[k]=z[k].astype(float) if z[k].dtype.kind=="f" else z[k]
        for k in ("ids","xnodes","t"):
            assert np.array_equal(data[k],original[k])
        for k in ("q","v","step"):
            assert np.array_equal(original[k][pre],data[k][pre])
        assert np.array_equal(data["old"][pre],data["new"][pre])
        assert np.isfinite(data["new"]).all() and np.min(data["new"][~pre])>=0
        delta=data["new"]-data["old"]
        total=float(np.sum(meta["theta"]*delta[1:]+(1-meta["theta"])*delta[:-1])*300)
        np.testing.assert_allclose(total,r["applied_volume_change_m3"],rtol=1e-8,atol=.01)
        if key=="mean":
            np.testing.assert_allclose(data["new"][~pre],r["mean"])
        else:
            np.testing.assert_array_equal(data["old"],cases["mean"]["old"])
            blocks=data["new"][~pre][2:len(r["blocks"])*300:3].reshape(-1,100).mean(axis=1)
            np.testing.assert_allclose(blocks,r["blocks"],atol=1e-6,rtol=0)
            np.testing.assert_allclose(blocks,reference(key,original,len(blocks),r),atol=1e-6,rtol=0)
        balances[key]=dict(**hydro.storage(data,False),input_delta_m3=total,
             minimum_volume=float(data["v"].min()),input=hydro.stat(data["new"][~pre]),
             terminal=float(data["new"][-1]))
        cases[key]=data
    sources.append(HERE/"finite.py")
    series={}
    for site,ch in GAUGES.items():
        t,x,detail=hydro.compare(original,obs,site,ch)
        yy=[x]
        for data in cases.values():
            ts,z,_=hydro.compare(data,obs,site,ch)
            assert np.array_equal(t,ts) and np.allclose(x[:,[0,2,3]],z[:,[0,2,3]],equal_nan=True)
            yy.append(z[:,1])
        series[site]=np.column_stack(yy)
    series["sum"]=series["SUT"]+series["SSS"]+series["SDC"]
    match=np.isfinite(series["11447650"][:,0])&np.isfinite(series["FPT"][:,0])
    assert np.array_equal(series["11447650"][match,0],series["FPT"][match,0])
    bands={}
    for lo,hi in ((0,14),(0,2),(2,5),(5,10),(10,14)):
        mask=(t>original["origin"]+lo*86400)&(t<=original["origin"]+hi*86400)
        bands[f"{lo+1}-{hi}"]={k:compare(v[mask]) for k,v in series.items()}
    return dict(control_samples=int(pre.sum()),coincident=int(match.sum()),balance=balances,
                bands=bands,sha256={p.name:digest(p) for p in sources})
