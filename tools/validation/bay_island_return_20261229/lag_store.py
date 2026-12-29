"""Constant-volume island mixing, separating incoming and outgoing EC inventories."""
import json
from dataclasses import replace
import numpy as np
from fdmr_plugins.transport.land import load_units
from variants import available, build, AREA, VAL


def change(c,arm,w,src,g,i,last):
    assert arm in ("store","bounded","observed")
    region=VAL.parents[1]/"regions/sf-bay-delta"
    stores=load_units(region)
    info=json.loads(AREA.read_bytes())["records"]
    supported=build()["supported"]
    span=604800//int(g.dt)
    first=i-span
    assert first>=0 and span*g.dt==604800
    sl=slice(first+1,last+1)
    conc=src.conc.copy()
    details={}; ports=[]
    for node,d in sorted(supported.items()):
        if len(d["partners"])!=1:continue
        other,=d["partners"]
        if other in supported:continue
        indices=[available(g,src,q) for q in (node,other)]
        if None in indices:continue
        keys=[g.qext_names[j] for j in indices]
        vol=sum(stores[int(x)] for x in (node,other))
        assert vol>0
        flows=np.maximum(w.qext[sl][:,indices].astype(float),0.)
        x=np.stack([src.conc[k][sl] for k in keys],axis=1).astype(float)
        turnover=flows.sum(1)*g.dt
        incoming=(x*flows).sum(1)*g.dt
        weights=[info[d["area"]]["nodes"][q]["fraction"] for q in (node,other)]
        begin=incoming[0]/turnover[0] if turnover[0]>0 else np.average(x[0],weights=weights)
        if arm=="bounded":begin=float(np.clip(begin,d["minimum"],d["maximum"]))
        if arm=="observed":begin=float(d["center"])
        level=begin
        reservoir=[begin]
        discharged=np.zeros_like(turnover)
        for h,(v,m) in enumerate(zip(turnover,incoming,strict=True)):
            if v>0:
                # Exact average concentration of the displaced water. expm1
                # retains precision for short steps relative to the store.
                frac=-np.expm1(-v/vol)
                mixed=m/v
                discharged[h]=mixed+(level-mixed)*frac*vol/v
                level+=(mixed-level)*frac
            reservoir.append(level)
        exported=discharged*turnover
        discrepancy=(begin-level)*vol+incoming.sum()-exported.sum()
        gap=abs(discrepancy)/max(1.,begin*vol,incoming.sum())
        assert gap<1.e-6 and min(reservoir)>=0 and discharged.min()>=0
        r=details[d["area"]]=dict(volume=vol,initial=begin,at_issue=reservoir[span],final=level,
           inflow=incoming.sum(),outflow=exported.sum(),gap=gap,retained=(level-begin)*vol,
           delta=(exported[span:]-incoming[span:]).sum(),source=incoming[span:].sum(),
           water=turnover.sum(),ports={})
        for j,k in enumerate(keys):
            ports.append(k)
            series=src.conc[k].astype(float,copy=True)
            q=flows[span:,j]
            vals=x[span:,j]
            z=np.where(q>0,discharged[span:],vals)
            series[i+1:last+1]=z
            conc[k]=series
            row=r["ports"][k]=dict(changed=int((z!=vals).sum()),volume=q.sum()*g.dt)
            if q.sum()>0:row.update(original=np.average(vals,weights=q),test=np.average(z,weights=q))
    assert details
    return replace(src,conc=conc),ports,dict(areas=details,unavailable=[])
