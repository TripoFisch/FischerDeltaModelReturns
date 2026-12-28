"""Common targets for the prescribed-flow control and the fixed tide-mean trial."""
from pathlib import Path
import json
import numpy as np

from hydro import HERE, HISTORY, compare, inputs, storage, stat
from skill import digest


def scores(x):
    valid=x[np.isfinite(x[:,0])]
    record={"n":len(valid)}
    obs=valid[:,0]
    for key,y in zip(("Sturgeon","DSM2","hold","tidal_mean"),valid.T[1:]):
        record[key]=dict(**stat(y-obs),false_negative=int(((obs>=0)&(y<0)).sum()),
                         false_positive=int(((obs<0)&(y>=0)).sum()))
    return record


def evaluate():
    a,obs=inputs()
    b=a.copy()
    with np.load(HERE/"held.npz",allow_pickle=False) as f:
        for k in f.files:
            b[k]=f[k].astype(float) if f[k].dtype.kind=="f" else f[k]
    receipt=json.loads((HERE/"forcing.json").read_bytes())
    for p in (HERE/"hold_trial.py",HERE/"capture.py",HISTORY,HERE/"held.npz"):
        assert receipt["sha256"][p.name]==digest(p)
    for key in ("ids","xnodes","t"):
        assert np.array_equal(a[key],b[key])
    before=a["t"]<=a["origin"]
    for key in ("step","q","v"):
        assert np.array_equal(a[key][before],b[key][before]),key
    assert np.array_equal(b["old"][before],b["new"][before])
    assert np.allclose(b["new"][~before],receipt["mean"])
    site_data={}
    for site,ch in (("FPT",414),("11447650",414),("SUT",379),("SSS",383),
                    ("SDC",421),("Mallard",489)):
        t,x,_=compare(a,obs,site,ch)
        t2,y,_=compare(b,obs,site,ch)
        assert np.array_equal(t,t2) and np.allclose(x[:,[0,2,3]],y[:,[0,2,3]],equal_nan=True)
        site_data[site]=np.column_stack((x,y[:,1]))
    site_data["sum"]=site_data["SUT"]+site_data["SSS"]+site_data["SDC"]
    out={"sha256":{p.name:digest(p) for p in
                   [Path(__file__),HERE/"hydro.py",HERE/"forcing.json",HERE/"held.npz"]},
         "all_pre_origin_samples_identical":int(before.sum()),"balance":storage(b,False)}
    for lo,hi in ((0,14),(0,2),(2,5),(5,10),(10,14)):
        def in_band(ts):
            return (ts>a["origin"]+lo*86400)&(ts<=a["origin"]+hi*86400)
        band=out[f"{lo+1}-{hi}"]={s:scores(x[in_band(t)]) for s,x in site_data.items()}
        band["old_inlet"]=stat(b["old"][in_band(b["t"])])
        band["new_inlet"]=stat(b["new"][in_band(b["t"])])
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
