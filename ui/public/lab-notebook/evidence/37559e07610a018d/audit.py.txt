"""Exact allocation of position-sampling loss and independent checks across all trials."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np

import column
from patch import compress
from profiles import SITES,META
from qdiag import load_inputs


def support(folder,site):
    file=folder/(site+".json")
    raw=file.read_bytes()
    station=json.loads(raw)["stations"][0]
    active=[]
    for rec in station["deployments"]["deployments"]:
        if rec["deployed"][:10]>"2026-12-16" or (rec["retrieved"] and rec["retrieved"][:10]<"2026-06-20"):
            continue
        active.append({k:rec[k] for k in ("lat","lng","deployed","retrieved")})
    return dict(source=META+site+".json?expand=deployments,bins",
                sha256=sha256(raw).hexdigest(),active_deployments=active,
                retrieved_utc=datetime.fromtimestamp(file.stat().st_mtime,timezone.utc).isoformat())


def evaluate(site,meta,body,columns,vertices,cache):
    k=np.searchsorted(vertices,body["nodes"])
    weights=np.array(body["weights"])
    primary=int(meta["realtime"])-1
    obs=cache[site+"_measured"][:,primary]
    phases=column.groups(cache[site+"_sturgeon"],column.reference(meta))
    results={}
    for origin,u in columns.items():
        trials=body["results"][origin]
        old=cache[site+"_"+origin]
        d=100*weights[None,:,None]*(u[:,k]-old[:,None,:])
        change=d.sum(1)
        alloc=(d*(200*(old-obs)+change)[:,None,:]).sum(2)
        metrics={}
        for key in ("all","early","late"):
            expected=trials["p1"][key]["rmse"]**2-trials["nearest"][key]["rmse"]**2
            match=phases[key]&np.isfinite(obs).all(1)
            assert match.sum()==trials["p1"][key]["n"]
            values=alloc[match].mean(0)
            assert abs(values.sum()-expected)<1.e-8
            metrics[key]=dict(change_cm2_s2=expected,per_vertex_cm2_s2=values.tolist())
        results[origin]=metrics
    return dict(vertices=body["nodes"],weights=weights.tolist(),depth_m=body["depth_m"],
                contributions=results)


def audit(here,site):
    """All paired blocks and original controls use identical primary-bin times."""
    def read(name):
        return json.loads((here/(name+".json")).read_bytes())
    base=read("column")[site]
    strip=read("lateral")[site]["1"]
    wind=read("wind")["stations"][site]
    patch=read("patch")[site]["bin"]
    for source in ("raw","sturgeon"):
        ctrls=[base["methods"][source]["uniform"],strip["methods"][source]["uniform"],
               wind["methods"][source]["uniform"],patch["results"][source]["nearest"]]
        for phase in ("all","early","late","slack","flood","ebb","reversal"):
            assert len({c[phase]["n"] for c in ctrls})==1
            assert np.ptp([c[phase]["rmse"] for c in ctrls])<1.e-10
        for trial in wind["methods"][source].values():
            if isinstance(trial,dict):
                assert trial["all"]["n"]==ctrls[0]["all"]["n"]
        for trial in patch["results"][source].values():
            assert trial["all"]["n"]==ctrls[0]["all"]["n"]
    return True


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"layers219"
    flow=json.loads((dest.parent/"flowpack.json").read_bytes())
    trial=json.loads((dest.parent/"patch.json").read_bytes())
    m,f,grid,index,_,_,meta=load_inputs(root,"20261230T2100Z")
    vertices=np.unique(np.concatenate([v["bin"]["nodes"] for v in trial.values()]))
    columns=compress(m,f,index,meta["step_s"],vertices)
    result={}
    with np.load(folder/"vectors.npz") as cache:
        assert np.array_equal(grid,cache["grid"])
        for station in SITES:
            current=trial[station]["bin"]
            result[station]=dict(metadata=support(folder,station),
                                 controls_and_counts_match=audit(dest.parent,station),
                                 **evaluate(station,flow[station],current,columns,vertices,cache))
    encoded=json.dumps(result,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
