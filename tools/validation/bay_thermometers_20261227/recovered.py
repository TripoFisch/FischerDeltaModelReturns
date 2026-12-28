"""Use the same three cutoff windows with the second storm observation archive."""
import json
from pathlib import Path
import numpy as np

import recover
import sweep

HERE=sweep.HERE


def inputs():
    sets,original=sweep.inputs()
    receipts={}
    storm=HERE.parent/"bay_marsh_20261227/november.json"
    for name,(control,empty,_) in original.items():
        assert all(len(a)==0 for a in empty.values())
        ep=HERE/("water-"+name+".npz")
        receipt=ep.with_suffix(".json")
        meta=json.loads(receipt.read_bytes())
        old=HERE.parent/"bay_seasons_20261227"/(name+".json")
        paths=[Path(recover.__file__),recover.CFG,old,ep,storm]
        assert meta["sha256"]=={p.name:recover.digest(p) for p in paths}
        assert json.loads(storm.read_bytes())["observation_store_sha256"]==meta["store"]
        assert all(control[k]==meta[k] for k in ("origin","end","start"))
        with np.load(ep,allow_pickle=False) as f:
            data=dict(f)
        assert set(data)==set(empty)
        assert meta["counts"]=={k:len(v) for k,v in data.items()}
        for arr in data.values():
            times=arr[:,0]
            assert arr.shape[1]==3 and np.isfinite(arr).all()
            assert np.all(np.diff(times)>0) and np.all((times>meta["start"])&(times<=meta["end"]))
        receipts[name]=(meta,data,receipt)
    return sets,receipts


def evaluate():
    sets,observed=inputs()
    out={}
    for strict,key in [(False,"time"),(True,"receipt")]:
        out[key]={name:sweep.report(cfg,observed,strict) for name,cfg in sets.items()}
    files=[Path(__file__),Path(sweep.__file__),Path(sweep.phase.__file__),Path(sweep.habitat.__file__),
           Path(sweep.habitat.delta.__file__),Path(recover.__file__),recover.CFG,*[p for _,_,p in observed.values()]]
    out["sha256"]={p.name:recover.digest(p) for p in files}
    return out


if __name__=="__main__":print(json.dumps(evaluate(),allow_nan=False,indent=2))
