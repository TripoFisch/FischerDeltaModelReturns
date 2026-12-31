"""Record only modeled end rates and current/previous stage in the private study area."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np

from branch_projection import CHANNELS,DAYS,NAMES,frozen,replay
from common_water import FT
from control import ARCHIVE,digest,origin
from fdmr_plugins.dsm2 import network


def section(net,code):
    i = net.channel_ids.index(CHANNELS[code])
    _,_,length,_,shapes = net.channels[i]
    mids = net.midpoints[i]
    assert len(shapes)==1+len(mids) and len(mids)>0 and length>0.
    points = [s for pair in zip(shapes[:-1],mids,strict=True) for s in pair]+[shapes[-1]]
    return float(length),points


def geometry(grid):
    shape = {code:section(grid,code) for code in CHANNELS}
    table = json.dumps(shape,sort_keys=True,allow_nan=False,default=lambda x:x.tolist())
    return hashlib.sha256(table.encode()).hexdigest()


def capture(folder,base):
    def collect(day,method,t,grid,history,previous):
        assert day in DAYS and method in NAMES
        assert np.all(np.diff(t)==900)
        path = folder/(day+"-"+method+".npz")
        assert not path.exists() and not path.with_suffix(".json").exists()
        if method in ("base","dsm"):
            # The archive contains the transport Grid. Read virtual hydraulic
            # sections from the verified source tidefile, never from transport.
            tf = base/ARCHIVE
            hydro,_ = network.read(tf,origin(tf,t[:1]),2)
            assert grid.channel_ids[:len(hydro.channel_ids)]==hydro.channel_ids
            for ch in CHANNELS.values():
                j = grid.channel_ids.index(ch)
                assert abs(grid.lengths_ft[j]*FT-hydro.channels[j][2])<=1.e-8
        else:
            hydro = grid
        shape_hash = geometry(hydro)
        record = {}
        for key in CHANNELS:
            q,z = history[key]
            old_q,old_z = previous[key]
            record[key+"_q"] = q
            record[key+"_z"] = z[:,[0,-1]]
            record[key+"_old"] = old_z[:,[0,-1]]
            if method=="dsm":
                record[key+"_prev"] = old_q
            else:
                assert old_q is None
        assert all(np.isfinite(v).all() and v.shape==(len(t),2) for v in record.values())
        with path.open("xb") as f:
            np.savez(f,t=t,**record)
        meta = dict(day=day,method=method,geometry=shape_hash,states=digest(path),n=len(t),
                    step=300,previous=300,forecast_spacing=900)
        with path.with_suffix(".json").open("x") as f:
            json.dump(meta,f,indent=2,allow_nan=False)
            f.write("\n")
    return collect


if __name__=="__main__":
    base,reference,sections,out,private = map(Path,sys.argv[1:6])
    out.mkdir(mode=0o700,parents=True,exist_ok=True)
    folder = private/"intake"
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    for label in sys.argv[6:]:
        day,group = label.split(":")
        if group=="original":
            frozen(base,reference,out,day,observer=capture(folder,base))
        else:
            replay(base,sections,out,day,group,observer=capture(folder,base))
        print(day,group,"exact midpoint and stored endpoints",flush=True)
