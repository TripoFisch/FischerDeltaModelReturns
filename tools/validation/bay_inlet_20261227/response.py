"""Evaluate the preserved water solutions at their native times and common gauges."""
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
NOV=HERE.parent/"bay_november_20261227"
FLOW=HERE.parent/"bay_confluence_20261227"
sys.path.insert(0,str(NOV))
import hydro
from skill import digest

FIELDS=("original","DSM2","hold","mean","verona","american","combined")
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


def evaluate():
    original,obs=hydro.inputs()
    pre=original["t"]<=original["origin"]
    meta=json.loads(hydro.RECEIPT.read_bytes())
    sources=[Path(__file__),NOV/"hydro.py",NOV/"forcing.py",hydro.WATER,hydro.RECEIPT,
             hydro.GAUGES,hydro.HISTORY,HERE/"solve.py",FLOW/"network.py",FLOW/"junctionflow.json"]
    cases={}
    balances={}
    for key in FIELDS[3:]:
        file=NOV/"held.npz" if key=="mean" else HERE/f"inlet-{key}.npz"
        receipt=NOV/"forcing.json" if key=="mean" else file.with_suffix(".json")
        r=json.loads(receipt.read_bytes())
        sources.extend([file,receipt])
        for p in (file,hydro.HISTORY,NOV/"capture.py"):
            assert r["sha256"][p.name]==digest(p)
        if key!="mean":
            for p in (HERE/"solve.py",FLOW/"network.py",FLOW/"junctionflow.json"):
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
        balances[key]=dict(**hydro.storage(data,False),input_delta_m3=total,
             minimum_volume=float(data["v"].min()),input=hydro.stat(data["new"][~pre]),
             terminal=float(data["new"][-1]))
        cases[key]=data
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
