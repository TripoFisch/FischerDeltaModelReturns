"""Read the original hydraulic samples and recover wetted areas at the two ends."""
from pathlib import Path
import sys
import json

import numpy as np
from fdmr_plugins import tidal_network as tn

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_slough_prism_20261227"))
import sample
from sample import sha
from partition import component as component


def area(section,level):
    z,w,_=map(np.asarray,section)
    assert (np.diff(z)>0).all() and (w>=0).all()
    integral=np.r_[0,np.cumsum(np.diff(z)*(w[1:]+w[:-1])*.5)]
    k=np.maximum(0,np.searchsorted(z,level,side="right")-1)
    return integral[k]+.5*(w[k]+np.interp(level,z,w))*np.maximum(0,level-z[k])


def inputs():
    old,prev,readings,mask,files=sample.inputs()
    raw=HERE/"heads.npz"
    receipt=raw.with_suffix(".json")
    meta=json.loads(receipt.read_bytes())
    for k in ("water_sha256","origin","end","theta","first"):
        assert meta[k]==prev[k]
    for k,h in meta["sha256"].items():
        if k in ("heads.npz","capture_heads.py"):
            assert h==sha(HERE/k)
        else:
            assert h==prev["sha256"][k]
    with np.load(raw,allow_pickle=False) as f:
        v={k:(a.astype(float) if a.dtype.kind=="f" else a) for k,a in f.items()}
    assert np.array_equal(v["t"],old["t"])
    ids=v["ids"].tolist()
    ix=[ids.index(c)for c in old["ids"]]
    assert np.array_equal(v["edges"][ix],old["edges"])
    for k in ("q","v","ref","ref_v"):
        assert np.array_equal(v[k][:,ix],old[k]),k
    ix=[meta["externals"].index(n) for n in prev["externals"]]
    for k in ("step","ref_step"):
        assert np.array_equal(v[k][:,ix],old[k])
    for ch in sample.INLETS.values():
        assert np.array_equal(v["inst"][:,ids.index(ch)],old["sections_"+str(ch)][:,[0,-1]])
    assert v["v"].min()>0 and v["ref_v"].min()>0 and np.isfinite(v["z"]).all()
    a=np.empty_like(v["z"])
    for j,ch in enumerate(ids):
        for i,sec in enumerate(meta["sections"][str(ch)]["ends"]):
            level=v["z"][:,j,i]
            a[:,j,i]=area(sec,level)
            for k in (0,int(np.argmax(level)),int(np.argmin(level))):
                np.testing.assert_allclose(a[k,j,i],tn._area_perim(sec,level[k])[0],rtol=1e-10)
    assert a.min()>0
    v["velocity"]=v["inst"]/a
    assert np.isfinite(v["velocity"]).all()
    for p in [Path(__file__),raw,receipt,HERE/"capture_heads.py",HERE.parent/"bay_slough_prism_20261227/partition.py"]:
        files[p.relative_to(HERE.parent).as_posix()]=sha(p)
    files["tidal_network"]=sha(Path(tn.__file__))
    return v,meta,readings,mask,files
