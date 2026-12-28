"""Velocity-head changes relative to a common free surface. Units are metres."""
import numpy as np
from reach import inputs, sample, sha, HERE

G=9.80665


def rms(x):
    return float(np.mean(x*x)**.5)


def at_node(q,head):
    # Positive flux is out of the node into a channel.
    incoming=np.maximum(-q,0)
    outgoing=np.maximum(q,0)
    enter=incoming.sum(axis=1)
    leave=outgoing.sum(axis=1)
    ok=(enter>0)&(leave>0)&(abs(enter-leave)<.01*enter)
    change=np.full(len(q),np.nan)
    change[ok]=(outgoing[ok]*head[ok]).sum(axis=1)/leave[ok]-(incoming[ok]*head[ok]).sum(axis=1)/enter[ok]
    return ok,change


def evaluate():
    v,meta,readings,mask,source=inputs()
    source["energy.py"]=sha(HERE/"energy.py")
    heads=v["velocity"]**2/(2*G)
    sites={300:"SUT",339:"SUT",303:"SSS",340:"SSS"}
    result={}
    for n in (300,301,302,303,304,339,340):
        if n in meta["unsupported"]:
            result[str(n)]={"unsupported":True}
            continue
        ids,side=np.where(v["edges"]==n)
        q=v["inst"][:,ids,side]*(1-2*side)
        hv=heads[:,ids,side]
        ok,change=at_node(q,hv)
        columns={"all":v["t"]>meta["origin"]}
        if n in sites:
            y,x=readings[sites[n]][:,:2].T
            for label,w in [("observed_down",y>=0),("false_up",(x<0)&(y>=0)),("observed_up",y<0)]:
                choice=mask.copy()
                choice[mask]=w
                columns[label]=choice
        result[str(n)]=out={}
        for name,w in columns.items():
            ix=w&ok
            out[name]=s=dict(n=int(ix.sum()),skipped=int((w&~ok).sum()),
                             supported=bool(ix.sum()>=24))
            if not ix.any():
                continue
            y=change[ix]
            positive=np.maximum(y,0)
            gain=rms(positive)
            s.update(mean=float(y.mean()),rms=rms(y),positive_rms=gain,
                     stage_spread_max=float(np.ptp(v["z"][:,ids,side][ix],axis=1).max()),
                     fraction_gt_cm=float((y>.01).mean()),reaches={})
            flagged=[]
            for i,j in enumerate(ids):
                ch=str(v["ids"][j])
                delta=rms(v["z"][ix,j,0]-v["z"][ix,j,1])
                h=rms(hv[ix,i])
                s["reaches"][ch]=dict(drop=delta,head=h,head_ratio=h/delta if delta else None,
                                       positive_ratio=gain/delta if delta else None)
                if delta>0 and gain>.1*delta and s["fraction_gt_cm"]>=.05 and s["supported"]:
                    flagged.append(ch)
            s["flagged"]=flagged
    return dict(source=source,nodes=result)
