"""Reproduce the unmodified and mapped controls at both published Shag positions."""
from functools import partial
from pathlib import Path
import json
import sys

import h5py
import numpy as np

from common_water import STATIONS,CFS,FT
from control import ARCHIVE,CASES,DAYS,digest,opened,origin,project
from island_mesh import PRIMARY,USGS
from mapped import attach
from native_replay import check
from native_spur import projected


def readings(flow,level,fraction):
    def at(x):
        return x[:,0]*(1.-fraction)+x[:,-1]*fraction
    return np.column_stack([at(flow),at(level)])


def reproduce(day,base,reference,spur,out):
    assert day in DAYS
    target = out/(day+"-alternate.json")
    sample = target.with_suffix(".npz")
    assert not sample.exists() and not target.exists()
    prior = {}
    record = dict(water=CASES[day]["water_sha256"])
    j = list(STATIONS).index("SGG")
    for folder,methods in ((reference,("base","dsm")),(spur,("mapped",))):
        source = folder/(day+".npz")
        assert digest(source)==json.loads((folder/"receipt.json").read_bytes())[day]["predictions"]
        with np.load(source,allow_pickle=False) as data:
            for name in methods:
                prior[name] = data[name]
                record[name] = digest(source)
            if "t" in prior:
                np.testing.assert_array_equal(prior["t"],data["t"])
            prior["t"] = data["t"]
    ticks,grid,w,z = opened(day)
    clock = prior["t"]
    ix = np.searchsorted(ticks,clock)
    np.testing.assert_array_equal(ticks[ix],clock)
    k = grid.channel_ids.index(401)
    q = w.flow[ix,k].astype(float)
    h = z[k][ix].astype(float)
    del w,z
    tf = base/ARCHIVE
    rows = slice(origin(tf,clock[:1]),origin(tf,clock[-1:])+1,3)
    with h5py.File(tf,"r") as f:
        assert f["hydro/geometry/channel_number"][k]==401
        dq = f["hydro/data/channel flow"][rows,k,:].astype(float)*CFS
        dh = (f["hydro/data/channel stage"][rows,k,:].astype(float)*FT+
              f["hydro/geometry/channel_bottom"][:,k][None]*FT)
    net,run,w,p,e,z,sizes = project(base,ticks,grid,partial(attach,mode="mapped"))
    record.update(check(net,run,p,e,z,sizes))
    assert record["balances"]
    t,proof = projected(net,w,p,ticks,day,"mapped")
    np.testing.assert_array_equal(t,clock)
    np.testing.assert_array_equal(proof,prior["mapped"])
    assert net.channel_ids[k]==401
    alternate = {}
    for name,flow,stage in (("base",q,h),("dsm",dq,dh),
                            ("mapped",w.flow[ix,k].astype(float),p.z[k][ix].astype(float))):
        np.testing.assert_array_equal(readings(flow,stage,PRIMARY),prior[name][:,j])
        alternate[name] = readings(flow,stage,USGS)
    with sample.open("xb") as stream:
        np.savez(stream,t=clock,**alternate)
    record.update(projection=digest(sample))
    with target.open("x") as f:
        json.dump(record,f,indent=2,allow_nan=False)
        f.write("\n")
    print(day,"alternate",flush=True)


if __name__=="__main__":
    for name in sys.argv[5:]:
        reproduce(name,*(Path(p) for p in sys.argv[1:5]))
