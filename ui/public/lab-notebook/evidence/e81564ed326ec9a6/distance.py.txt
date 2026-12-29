"""Test inherited channel conductivity by travel time to junction 171."""
from collections import defaultdict
from pathlib import Path
import json
import sys
import time
import numpy as np

from corridor import reverse, transit
from water_supply import blocks, direct, initialize, qd, rt, salt_source, sha, solve

HERE=Path.cwd()


def cell_hours(net,nodes,w,i):
    q=w.flow[i-299:i+1].astype(float).mean(axis=2)
    v=w.volume[i-299:i+1].astype(float)
    rates=np.divide(q,v,out=np.zeros_like(q),where=v>0.)
    hours=[]
    edges=defaultdict(list)
    for sign in (1,-1):
        rate=np.maximum(sign*rates,0.).mean(axis=0)
        cost=np.divide(1.,3600*rate,out=np.full_like(rate,np.inf),where=rate>0)
        hours.append(cost)
        for j in np.flatnonzero(rate>0.):
            u,d=int(net.up[j]),int(net.down[j])
            if sign<0:
                u,d=d,u
            edges[d].append((u,cost[j]))
    travel,_=reverse(edges,list(nodes).index(171))
    check,_=transit(nodes,net,w,i)
    for k,t in check.items():
        assert abs(t-travel[list(nodes).index(k)])<1.e-7
    by_node=np.array([travel.get(j,np.inf) for j in range(len(nodes))])
    link=net.channel_of
    fraction=(np.arange(len(link))-net.first[link]+.5)/net.n[link]
    assert np.all((fraction>0.)&(fraction<1.))
    to_downstream=(1.-fraction)*hours[0][link]+by_node[net.down[link]]
    to_upstream=fraction*hours[1][link]+by_node[net.up[link]]
    return np.minimum(to_downstream,to_upstream)


def select(tr,h,a):
    z=solve.snapshot(tr)
    if a=="local":
        z.c[h>25.]=0.
    elif a=="upstream":
        z.c[(h<=25.)|(h>120.)]=0.
    elif a=="remote":
        z.c[h<=120.]=0.
    else:
        assert a=="warm_zero"
        z.c.fill(0.)
    if a!="remote":
        for component in [z.cp,z.cn,*z.cb]:
            component.fill(0.)
        if hasattr(z,"node_concentration_time"):
            z.node_concentration_time.fill(0.)
    return z


def run(c):
    st,obs,codes=direct(c)
    w,src,g,i,last,tr,clock,given,held,hist,values=st
    initialize(rt.western.CFG,g,w,tr,i,clock[i-300:i+1],hist,given,values)
    prior=json.loads((HERE/(c+"-load-control.json")).read_bytes())
    with np.load(rt.PRIOR/(c+"-observed.npz")) as p:
        actual,t=p["actual"],p["t"]
    assert prior["times"]==sha(t.tobytes()) and prior["observed"]==sha(actual.tobytes())
    assert prior["water"]==sha(w.flow.tobytes())
    mass=tr.mass()
    assert mass==prior["budget"]["mass_start"] and tr.tidal_return is None
    hours=cell_hours(g.net,g.node_ids,w,i)
    assert hours.shape==tr.c.shape and not np.isnan(hours).any()
    source=salt_source(src,g,last,"initial")
    masks={"local":hours<=25.,"upstream":(hours>25.)&(hours<=120.),"remote":hours>120.}
    assert np.all(sum(bits.astype(int) for bits in masks.values())==1)
    arms=["warm_zero"]+list(masks)
    assert abs(sum(select(tr,hours,a).mass() for a in arms)/mass-1.)<1.e-12
    result=dict(case=c,channels=len(g.channel_ids),cells=len(hours),
                unreachable=int(np.isinf(hours).sum()),scheme=tr.scheme,
                prior_steps=tr.substeps,arms={})
    for a in arms:
        start=time.monotonic()
        z=select(tr,hours,a)
        rr,y,_,b=qd.run(w,src if a=="warm_zero" else source,g,i,last,obs,every=3,start=z)
        np.testing.assert_array_equal(t,clock[rr])
        assert np.isfinite(y).all() and np.min(y)>=0 and mass==tr.mass()
        residual=abs(b["unaccounted"])/max(1.,b["mass_start"],b["in"])
        assert a=="warm_zero" or b["in"]==0.
        result["arms"][a]=dict(arm=a,case=c,residual=residual,passed=residual<1.e-6,
                 channel_cells=int(masks[a].sum()) if a in masks else 0,budget=b,
                 minimum=y.min(),run=sha(y.tobytes()),blocks=blocks(actual,y,codes))
        print(c,a,round(time.monotonic()-start,2),residual,flush=True)
    (HERE/(c+"-distance.json")).write_text(json.dumps(result,default=lambda x:x.item(),
                    allow_nan=False,separators=(",",":"))+"\n")


if __name__=="__main__":
    for case in sys.argv[1:]:
        run(case)
