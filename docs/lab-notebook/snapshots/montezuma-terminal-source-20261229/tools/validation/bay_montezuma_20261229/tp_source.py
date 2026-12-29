"""Terminal source provenance and exposure. Omit absolute paths and raw data."""
from pathlib import Path
import json,sys

import numpy as np

from fdmr_plugins.dsm2 import driver,operate
import gate_cases
import tp_terminal as terminal
import tp_operator as op
import tp_switch as ts
from gate_audit import series_digest
from marsh import MC,HERE,CASES,package,clock,sha,save,utc
from node197_geometry import normalize


def provenance(c):
    base=package(c)
    folder=base/("run" if c!="nov19" else "20261119T1200Z-asof")
    qc=folder/"qual_ec.inp"
    hy=folder/"hydro.inp"
    files={}
    for label,p in (("EC",qc),("water",hy)):
        if not p.exists():
            print(c,"missing",label,flush=True)
            continue
        data=driver.read(p)
        by={}
        for name in (("NODE_CONCENTRATION",) if label=="EC" else ("BOUNDARY_FLOW","SOURCE_FLOW")):
            for row in data.rows(name):
                k=row["NAME"].lower()
                site=row["NODE_NO" if label=="EC" else "NODE"]
                if label=="EC" and row["VARIABLE"].lower()!="ec":continue
                if not (str(site) in [str(j) for j in range(145,158)] or k in ("bc_151","dicu_drain_152")):continue
                f=data.path(row["FILE"])
                by[k]=dict(site=site,category=name,sample=row["PATH"],series=Path(str(f)).name,
                      field=row.get("VARIABLE"),rule=row.get("FILLIN"))
        files[label]=dict(source=sha(p),records=by)
    return folder,files


def signature(x):
    v=np.asarray(x,float)
    change=np.flatnonzero(v[1:]!=v[:-1])+1
    return dict(sha256=series_digest(v),n=len(v),changes=len(change),min=v.min(),max=v.max(),
           average=v.mean(),start=v[0],finish=v[-1],positive=np.sum(v>0.),negative=np.sum(v<0.),
           first=int(change[0]) if len(change) else None,
           median_minutes=5*np.median(np.diff(change)) if len(change)>1 else None)


def experiment(c):
    folder,source=provenance(c)
    st,_=gate_cases.historical(c)
    w,src,g,i,end,stamp,times,*_=st
    assert (times[i],times[end])==clock(c)
    parts=[]
    labels={}
    for j in range(185,195):
        k=g.channel_ids.index(j)
        parts.append((j,g.node_ids[g.net.up[k]],g.node_ids[g.net.down[k]]))
    nodes=sorted({k for _,a,b in parts for k in (a,b)})
    related={}
    for k,j in enumerate(g.qext_names):
        if g.qext_pool[k]:continue
        n=g.node_ids[g.qext_at[k]]
        if n not in nodes:continue
        q=w.qext[i+1:end+1,k].astype(float)
        d=related[j]=dict(junction=n,q=signature(q))
        if j in src.conc:
            s=np.asarray(src.conc[j][i+1:end+1],float)
            d.update(ec=signature(s),positive_m3=np.maximum(0.,q).sum()*300,
                     exposure=np.sum(np.maximum(0.,q)*s)*300)
            if (q>0).any():labels[j]=s
    n=g.qext_names.index("bc_151")
    q=w.qext[1:end+1,n].astype(float)
    ec=np.asarray(src.conc["bc_151"][:end+1],float)
    assert (q>0.).all() and (ec>=0.).all()
    t,y,_,obs=terminal.observations(c)
    np.testing.assert_array_equal(t,times[i+3:end+1:3])
    with ts.repeat(c,"nbase") as x:
        ref,node,cell=x["ec"].T
        withdrawal=-x["effective"][i:,[0,2]].sum(axis=1).astype(float)
    with np.load(MC/(c+"-nbase-history.npz")) as x:
        flow=x["tp_flow"][i+1:,0].astype(float)
    assert np.max(np.abs(flow-q[i:]+withdrawal))<1.e-5
    stage=clock(c)[0]
    bands={}
    for label,(lo,hi) in op.WINDOWS.items():
        mask=(t>stage+lo*3600.)&(t<=stage+hi*3600.)&np.isfinite(y)
        if mask.sum()<24:continue
        data={k:s[2::3] for k,s in labels.items()}
        data.update(mobile=cell,junction=node,reported=ref)
        result=bands[label]=dict(n=mask.sum(),mean=y[mask].mean())
        for k,s in data.items():
            a=y[mask];e=s[mask]-a
            z=np.argmax(abs(e))
            result[k]=dict(**op.error(s[mask],a),same=np.sum(abs(e)<1.e-6),
                       no_extreme=op.rmse(np.delete(e,z)))
    print(c,source.get("EC",{}).get("records",{}).get("bc_151"),nodes,
          list(labels),sum(q[i:])*300,flush=True)
    launch=ec[i]
    return dict(source=source,codes=parts,observations=obs,external=related,
           coverage={"launch":utc(stage),"end":utc(times[end]),"through_launch":signature(ec[:i+1]),
                   "post_launch":signature(ec[i+1:]),"launch_ec":launch},
           operations=dict(incoming=300*np.sum(q[i:]),withdrawn=withdrawal.sum()*300,
              influx=np.maximum(-flow,0.).sum()*300,outgoing=np.maximum(flow,0.).sum()*300,
              reversals=np.sum(flow[:-1]*flow[1:]<0)),statistics=bands)


if __name__=="__main__":
    for item in sys.argv[1:] or CASES:
        save(item+"-tp-input.json",normalize(experiment(item)))
