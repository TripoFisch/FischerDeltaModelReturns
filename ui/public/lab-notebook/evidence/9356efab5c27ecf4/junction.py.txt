"""Assess simultaneous channel inputs at the junction nearest each original gauge."""
from pathlib import Path
import json
import numpy as np

import exact
from exact import scores


def weights(q):
    inward=np.maximum(0.,q)
    total=inward.sum(axis=1)
    return np.divide(inward,total[:,None],out=np.zeros_like(inward),where=total[:,None]>0.)


def analyze(info,data,obs,rows,site):
    cfg=info["stations"][site]
    side=int(cfg["x"]>=.5*cfg["length"])
    node=cfg["down"] if side else cfg["up"]
    labels=list(info["ends"])
    branches=[k for k,e in info["ends"].items() if e["node"]==node]
    near=branches.index(f"{node}_{cfg['channel']}_{side}")
    days,ok,_=scores.supported(info,obs,rows,site)
    axis=data["water_time"]
    ticks=np.searchsorted(axis,data["t"])[:,None]+np.arange(-2,1)
    assert np.array_equal(axis[ticks],data["t"][:,None]+np.arange(-2,1)*300)
    q=data["inward"][:,[labels.index(k) for k in branches]]
    assert np.isfinite(q).all()
    np.testing.assert_array_equal(q[:,near],(2*side-1)*obs[site+"_water"][:,side])
    q=q[ticks].mean(axis=1)
    share=weights(q)
    concurrent=(share>=.10).sum(axis=1)>=2
    incoming=(q>0).sum(axis=1)
    valid=incoming>0
    state=data["analysis"]
    node_y=state[branches[near]+"-node"]
    for k in branches:
        np.testing.assert_array_equal(node_y,state[k+"-node"])
    if cfg["x"] in (0.,cfg["length"]):
        np.testing.assert_array_equal(node_y,obs[site][:,2])
    cells=np.column_stack([state[k+"-cell"] for k in branches])
    mixed=(share*cells).sum(axis=1)
    spread=np.sqrt((share*(cells-mixed[:,None])**2).sum(axis=1))
    stations=dict(reference=obs[site][:,2],node=node_y,cell=cells[:,near])
    if site in exact.SITES:
        stations["projected"]=state[site+"-exact"]
    measured=obs[site][:,0]
    def subset(m):
        n=int(m.sum())
        ans=dict(n=n,qualified=n>=48)
        if not n:
            return ans
        mvalid=m&valid
        ans.update(concurrent=int(concurrent[m].sum()),fraction=float(concurrent[m].mean()),
                   no_inflow=int((m&~valid).sum()),multiple=int((incoming[m]>=2).sum()),
                   by_channel={name:dict(mean_q_in=float(q[m,i].mean()),
                           mean_share=float(share[mvalid,i].mean()) if mvalid.any() else None,
                           contributes=int((share[m,i]>=.1).sum()))
                               for i,name in enumerate(branches)},
                   errors={k:scores.metrics(x[m]-measured[m]) for k,x in stations.items()},
                   node_minus_cell=scores.metrics(node_y[m]-cells[m,near]))
        if mvalid.any():
            ans.update(inlet_spread=float(spread[mvalid].mean()),
                       node_minus_weighted=scores.metrics(node_y[mvalid]-mixed[mvalid]))
        if (m&concurrent).any():
            ans["competing_spread"]=float(spread[m&concurrent].mean())
        return ans
    bands={}
    for name,(lo,hi) in scores.BANDS.items():
        m=ok&(days>=lo)&(days<=hi)
        bands[name]=dict(all=subset(m),to_node=subset(m&(q[:,near]>0)),from_node=subset(m&(q[:,near]<0)),
                         slack=subset(m&(q[:,near]==0)))
        assert sum(bands[name][s]["n"] for s in ("to_node","from_node","slack"))==m.sum()
    return dict(node=node,reach=cfg["channel"],branches=branches,reference=branches[near],bands=bands)


def evaluate():
    events={}
    for case in scores.CASES:
        info,data,obs,rows,probes,receipt=exact.load(case)
        sites={s:analyze(info,data,obs,rows,s) for s in scores.SITES}
        events[case]=dict(receipt=receipt,sites=sites)
    sources=[Path(__file__),Path(scores.__file__),Path(exact.__file__)]
    return dict(events=events,sha256={p.name:scores.digest(p) for p in sources})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
