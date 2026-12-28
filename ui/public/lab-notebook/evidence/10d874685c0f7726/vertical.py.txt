"""Compare simultaneous bridge depths with the nearby Martinez gauge."""
from pathlib import Path
import hashlib
import json
import tomllib
import numpy as np

HERE=Path(__file__).resolve().parent
CONFIG=HERE.parents[2]/"regions/sf-bay-delta/bay.toml"
PROFILE=HERE/"mrz-resolved.npz"


def evaluate():
    cfg=tomllib.loads(CONFIG.read_text("utf8"))
    meta=next(s for s in cfg["quality"]["stations"] if s["site"]=="11455780")
    assert meta["source"]=="usgs"
    assert meta["conductance"]==["specific_conductance_upper","specific_conductance_lower"]
    files=[HERE/"mrz-depth.json",HERE/"bridge.npz",HERE/"depth.py",HERE/"bridge.py",CONFIG,PROFILE,Path(__file__),
           HERE.parent/"bay_port_20261227/nov19-profile.npz"]
    receipt=json.loads(files[0].read_bytes())
    assert receipt["script"]==hashlib.sha256(files[2].read_bytes()).hexdigest()
    ids=[s["id"] for s in receipt["series"] if s["parameter"] in meta["conductance"] and s["units"]=="uS/cm"]
    assert len(set(ids))==2
    origin=receipt["start"]+7*86400
    with np.load(PROFILE,allow_pickle=False) as f:
        q=dict(zip(f["t"],f["qin"].astype(float)-f["qout"]))
        mrz=dict(f["prior"])
    with np.load(files[-1],allow_pickle=False) as f:
        mrz.update(dict(f["mrz"]))
    with np.load(files[1],allow_pickle=False) as f:
        upper,lower=dict(f["upper"]),dict(f["lower"])
    support=sorted(set(upper)&set(lower)&set(q)&set(mrz))
    out={}
    for name,lo,hi in [("previous",receipt["start"],origin),("future",origin,receipt["end"])]:
        ticks=[t for t in support if lo<t<=hi]
        flood=[t for t in ticks if q[t]>0]
        ebb=[t for t in ticks if q[t]<0]
        period={"available":len(ticks),"possible":(hi-lo)//3600,"incoming":len(flood),"outgoing":len(ebb)}
        if len(ticks)>=.5*period["possible"] and min(len(flood),len(ebb))>=24:
            for k,times in (("flood",flood),("ebb",ebb)):
                x=np.array([[lower[t],upper[t],mrz[t]] for t in times])
                d=x[:,0]-x[:,1]
                period[k]=dict(means=x.mean(axis=0).tolist(),mean_difference=float(d.mean()),
                    median_difference=float(np.median(d)),lower_saltier=int((d>0).sum()),
                    compared_with_mrz=(x[:,:2]-x[:,2:]).mean(axis=0).tolist())
        out[name]=period
    return dict(ids=ids,periods=out,sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
