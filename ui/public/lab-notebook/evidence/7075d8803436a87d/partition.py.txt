"""Resolve each inlet tide by adjacent channel, preserving cancellation."""
from pathlib import Path
import numpy as np
import sample

PERIODS=(12.4206,23.9345)


def component(t,q):
    hours=(t-t[0])/3600
    x=np.column_stack([np.ones_like(hours),hours/24,
                       *(f(hours*2*np.pi/p) for p in PERIODS for f in (np.cos,np.sin))])
    coeff,_,rank,_=np.linalg.lstsq(x,q,rcond=None)
    assert rank==6 and np.ptp(hours)>=72 and len(hours)>=288
    return coeff[2:4]


def account(v,meta,channel,other):
    ids=list(v["ids"])
    j=ids.index(channel)
    origin=int(v["edges"][j,1])
    q=v["ref" if other else "q"]
    vol,ext=(v[("ref_" if other else "")+k]for k in ("v","step"))
    q=q[1:]
    dv=np.diff(vol,axis=0)/300
    target=q[:,j].mean(axis=1)

    def outgoing(node,skip):
        terms={}
        for i,(ch,edge) in enumerate(zip(ids,v["edges"],strict=True)):
            if i==skip or node not in edge:
                continue
            assert edge[0]!=edge[1]
            side=int(edge[1]==node)
            terms["channel_"+str(ch)]=(1-2*side)*q[:,i,side]
        for r,n in enumerate(v["xnodes"]):
            if n==node:
                terms["external_"+str(r)]=-ext[1:,r]
        return terms

    if origin in meta["unsupported"]:
        return target,{},[origin]
    first=outgoing(origin,j)
    first["inlet_half"]=dv[:,j]*.5
    groups={"junction_"+str(origin):first}
    skipped=[]
    for i,(ch,edge) in enumerate(zip(ids,v["edges"],strict=True)):
        if i==j or origin not in edge:
            continue
        sign=1 if edge[0]==origin else -1
        remote=int(edge[1 if sign==1 else 0])
        assert remote in meta["active"]
        if remote in meta["unsupported"] or remote==origin:
            skipped.append(remote)
            continue
        branch="channel_"+str(ch)
        # For a link oriented toward the inlet junction, both flow and
        # orientation reverse. Storage still enters with a positive sign.
        more={k:a for k,a in first.items()if k!=branch}
        more["storage_"+str(ch)]=dv[:,i]
        more.update({"next_"+k:a for k,a in outgoing(remote,i).items()})
        groups["through_"+str(ch)+"_to_"+str(remote)]=more
    return target,groups,skipped


def evaluate():
    v,meta,readings,quarter,files=sample.inputs()
    files["partition.py"]=sample.sha(Path(__file__))
    t=v["t"][1:]
    h=(t-meta["origin"])/3600
    result={}
    for site,ch in sample.INLETS.items():
        valid=quarter[1:].copy()
        valid[valid]=np.isfinite(readings[site][:,0])
        result[site]={}
        for name in ("Sturgeon","DSM2"):
            target,groups,skipped=account(v,meta,ch,name=="DSM2")
            out=dict(unresolved=skipped,paths={})
            result[site][name]=out
            for k,terms in groups.items():
                residual=target-sum(terms.values())
                budget=sample.hydro.stat(residual)
                out["paths"][k]=row=dict(budget=budget,
                       closed=bool(budget["rms"]<.01 and budget["peak"]<1),fits={})
                for band,start,end in (("all",0,332),("first",0,168),("second",168,332)):
                    ok=valid&(h>start)&(h<=end)
                    signal=component(t[ok],target[ok])
                    squared=signal@signal
                    assert squared>1e-12
                    parts={}
                    for label,a in {**terms,"residual":residual}.items():
                        b=component(t[ok],a[ok])
                        parts[label]=dict(amplitude=float(np.linalg.norm(b)),
                                          projection=float(b@signal/squared),
                                          mean=float(a[ok].mean()))
                    total=sum(b["projection"] for b in parts.values())
                    assert abs(total-1)<1e-7
                    row["fits"][band]=dict(n=int(ok.sum()),total=total,
                         amplitude=float(squared**.5),terms=parts)
    return dict(scores=result,source=files)
