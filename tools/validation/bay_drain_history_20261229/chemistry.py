"""Drain concentration alternatives, leaving all water and restarts intact."""
import sys
from pathlib import Path
import json
from dataclasses import replace
import numpy as np
from source_tag import HERE, rt, direct, group, sha, qd
from warm import solve
from research_start import initialize


from datetime import datetime, timezone
from collections import defaultdict
from statistics import median
import os
import csv


ROOT=Path(os.environ["VAL"])
LAND=ROOT/"land_drains"
OLD=ROOT/"bay_supply_origin_20261229"


def seasonal(month):
    stations=json.loads((LAND/"stations.json").read_bytes())["stations"]
    associations=defaultdict(set)
    handles={}
    for number,s in stations.items():
        area=s["subarea_name"]
        for k,f in s["nodes"].items():
            if f>0:
                associations[int(k)].add(area)
                handles[area,int(k)]=f
    groups=defaultdict(list)
    with (LAND/"measured.csv").open() as fh:
        for r in csv.DictReader(fh):
            y,m,_=map(int,r["date"][:10].split("-"))
            if not(1985<=y<=2004 and (m-month)%12 in (0,1,11)):continue
            k=r["station_number"]
            value=float(r["ec_us_cm"])
            if value>0 and np.isfinite(value):
                groups[stations[k]["subarea_name"],y,k].append(value)
    years=defaultdict(list)
    for (a,y,k),v in groups.items():
        years[a,y].append(median(v))
    islands=defaultdict(dict)
    for (a,y),v in years.items():
        islands[a][y]=median(v)
    records={}; unsupported={}
    for node,areas in sorted(associations.items()):
        if len(areas)!=1:
            unsupported[node]=["shared",sorted(areas)]
            continue
        a,=areas
        d=islands[a]
        if len(d)<4:
            unsupported[node]=["short",a,len(d)]
            continue
        v=list(d.values())
        records[node]=dict(island=a,share=handles[a,node],years=sorted(d),
                            q=np.quantile(v,[.25,.5,.75]).tolist())
    return records,unsupported


def modify(src,w,g,i,n,clock,a):
    if a=="control":return src,{}
    month=datetime.fromtimestamp(int(clock[i]),timezone.utc).month
    candidates,skipped=seasonal(month)
    keys=[]; qs=[]; report={}
    for node,d in candidates.items():
        k="dicu_drain_"+str(node)
        if k not in src.conc or k not in g.qext_names:
            skipped[node]=["no named drain",d["island"]]
            continue
        j=g.qext_names.index(k)
        if g.qext_pool[j] or g.node_ids[g.qext_at[j]]!=node:
            skipped[node]=["displaced",d["island"]]
            continue
        keys.append(k)
        report[k]=d
        qs.append(j)
    assert keys
    span=slice(i+1,n+1)
    flow=np.maximum(w.qext[span][:,qs].astype(float),0.)
    orig=np.stack([src.conc[k][span] for k in keys],axis=1).astype(float)
    low,mid,high=np.array([report[k]["q"] for k in keys]).T
    if a=="interval":candidate=np.clip(orig,low,high)
    else:candidate=np.broadcast_to(mid,orig.shape).copy()
    load=(orig*flow).sum(1)
    if a=="budget":
        new=(candidate*flow).sum(1)
        ok=(new>0)&(load>0)
        candidate[ok]*=(load[ok]/new[ok])[:,None]
        candidate[~ok]=orig[~ok]
    candidate[flow==0]=orig[flow==0]
    delta=(candidate*flow).sum(1)-load
    discrepancy=np.max(np.abs(delta)/np.maximum(1,load))
    if a=="budget":assert discrepancy<1e-12
    conc=src.conc.copy()
    for ix,k in enumerate(keys):
        v=src.conc[k].astype(float,copy=True)
        v[span]=candidate[:,ix]
        conc[k]=v
        f=flow[:,ix]
        r=report[k]
        r.update(volume=f.sum()*g.dt)
        if f.sum()>0:
            r.update(original=np.average(orig[:,ix],weights=f),
                     altered=np.average(candidate[:,ix],weights=f))
    return replace(src,conc=conc),dict(inputs=report,skipped=skipped,
        max_step_fraction=discrepancy,change_fraction=delta.sum()/load.sum(),
        month=month,selected_volume=flow.sum()*g.dt,
        all_drains_volume=np.maximum(w.qext[span][:,[j for j,k in enumerate(g.qext_names)
                                     if group(k)=="drains"]].astype(float),0.).sum()*g.dt)


def run(c,arms):
    st,obs,codes=direct(c)
    w,src,g,i,last,tr,clock,given,held,hist,values=st
    initialize(rt.western.CFG,g,w,tr,i,clock[i-300:i+1],hist,given,values)
    with np.load(rt.HERE/(c+"-margin.npz")) as p:
        base,t=p["y"],p["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as p:
        actual,hold=p["actual"],p["hold"]
        np.testing.assert_array_equal(p["t"],t)
    assert len(codes)==43 and len(obs)==43
    for a in arms:
        assert a in ("control","median","interval","budget")
        source,notes=modify(src,w,g,i,last,clock,a)
        rr,y,_,b=qd.run(w,source,g,i,last,obs,every=3,start=solve.snapshot(tr))
        np.testing.assert_array_equal(t,clock[rr])
        residual=abs(b["unaccounted"])/b["mass_start"]
        assert residual<1.e-6 and np.isfinite(y).all() and y.min()>=0
        if a=="control":
            print(c,"max control discrepancy",abs(base-y).max(),flush=True)
            np.testing.assert_array_equal(base,y)
        else:
            assert (HERE/(c+"-load-control.json")).exists()
        meta=dict(case=c,arm=a,budget=b,minimum=y.min(),residual=residual,
                  water=sha(w.flow.tobytes()),base=sha(base.tobytes()),run=sha(y.tobytes()),
                  observed=sha(actual.tobytes()),times=sha(t.tobytes()),bands={})
        meta["chemistry"]=notes
        before=json.loads((OLD/"loading-records.json").read_bytes())[c]["control"]
        assert all(before[k]==meta[k] for k in ("times","base","observed","water"))
        h=(t-clock[i])/3600
        for band,l,u in [("whole",0,336),("d1-2",0,48),("d3-5",48,120),
                             ("d6-10",120,240),("d11-14",240,336),("week2",168,336),("d14",312,336)]:
            out=meta["bands"][band]={}
            for j,s in enumerate(codes):
                ok=(h>l)&(h<=u)&np.isfinite(actual[:,j])
                n=int(ok.sum())
                record=out[s]=dict(n=n)
                if n<24:continue
                m=actual[ok,j]
                p=base[ok,j]
                z=y[ok,j]
                def rms(v):return np.sqrt(np.mean((v-m)**2))
                record.update(bias=(p-m).mean(),shift=(z-p).mean(),prior=rms(p),after=rms(z),
                              hold=rms(hold[j]) if np.isfinite(hold[j]) else None)
        (HERE/(c+"-load-"+a+".json")).write_text(json.dumps(meta,
                    default=lambda x:x.item(),allow_nan=False,separators=(",",":"))+"\n")
        print(c,a,residual,flush=True)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:])
