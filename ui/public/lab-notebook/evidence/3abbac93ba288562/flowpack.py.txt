"""Strict collocation at reported deployment bins against two fixed archive fields."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys

import numpy as np

from fdmr_plugins.fvcom.historical import HistoricalOutflow
from qdiag import boundary, correct, load_inputs, sites
from profiles import SITES, missing


def pair(folder,station,grid):
    metadata=json.loads((folder/(station+".json")).read_bytes())["stations"][0]
    info,dep=metadata["bins"],metadata["deployments"]
    bins={int(b["num"]):b for b in info["bins"]}
    out=np.full((len(grid),3,len(bins),2),np.nan)
    sources={}
    for file in sorted(folder.glob(station+"_*.json.gz")):
        raw=gzip.decompress(file.read_bytes())
        sources[file.name]=sha256(raw).hexdigest()
        for row in json.loads(raw)["data"]:
            t=int(datetime.fromisoformat(row["t"]).replace(tzinfo=timezone.utc).timestamp())
            ix=(t-grid[0]+3600)//7200
            if not 0<=ix<len(grid):
                continue
            delta=t-grid[ix]
            if delta not in (-180,0,180):
                continue
            try:
                speed,angle,no=float(row["s"]),float(row["d"]),int(row["b"])
            except (TypeError,ValueError):
                continue
            if not 0<=angle<=360 or not 0<=speed<np.inf or no not in bins:
                continue
            uv=speed*np.array([np.sin(np.radians(angle)),np.cos(np.radians(angle))])
            target=out[ix,delta//180+1,no-1]
            if np.isfinite(target).any() and np.any(target!=uv):
                raise ValueError("inconsistent repeated sample")
            target[:]=uv
    observations=np.where(np.isfinite(out[:,1]),out[:,1],(out[:,0]+out[:,2])*.5)
    return observations,dict(deployment={k:dep[k] for k in ("orientation","sensor_depth","measured_depth",
             "flood_direction_degrees","height_from_bottom","sample_interval")},
             bins=[{k:b[k] for k in ("num","distance","depth")} for b in bins.values()],
             realtime=info["real_time_bin"],sources=sources,
             bin_coverage=np.isfinite(observations[:,:,0]).sum(0).tolist())


def build(root,folder):
    m,f,grid,index,_,_,support=load_inputs(root,"20261230T2100Z")
    net,_,unit,_=boundary(m,f)
    add=index-correct.tidal_mean(net,3600/support["step_s"])
    c=HistoricalOutflow(m,m.edges["delta"],m.edges["coast"])
    nodes=sites(m,unit,add)
    data={"grid":grid}
    report=dict(support=support,missing=[p.name for p,_ in missing(folder)])
    centres=[nodes[k]["node"] for k in SITES]
    correction=np.empty((len(grid),2,len(centres)))
    for j,t in enumerate(grid):
        correction[j]=c.velocity(f["level"][j],add[j])[:,centres]
    for i,k in enumerate(SITES):
        j=centres[i]
        reading,meta=pair(folder,k,grid)
        report[k]={**meta,"mesh":{v:nodes[k][v] for v in ("node","depth_m","distance_m")}}
        raw=np.column_stack([f["u"][:,j],f["v"][:,j]]).astype(float)
        data[k+"_raw"]=raw
        data[k+"_sturgeon"]=raw+correction[:,:,i]
        data[k+"_measured"]=reading/100
        data[k+"_level"]=f["level"][:,j].astype(float)
        print(k,len(meta["sources"]),meta["bin_coverage"],flush=True)
    return report,data


if __name__=="__main__":
    root,dest,folder=map(Path,sys.argv[1:4])
    report,data=build(root,folder)
    with (folder/"vectors.npz").open("xb") as fp:
        np.savez_compressed(fp,**data)
    with dest.open("x") as fp:
        json.dump(report,fp,indent=2,allow_nan=False)
        fp.write("\n")
