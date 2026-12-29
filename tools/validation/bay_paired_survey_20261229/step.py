"""Development transfer of the sustained-hour comparison across tidal campaigns."""
import json
from pathlib import Path
from contextlib import chdir
import numpy as np
import pandas as pd
from issue import samples, stamp, sealed
from alternatives import series
from vector import prediction
from hourly import make, first, hourly, warnings, rank, ratings, residuals, profile, frequencies, journey


def shifted(h,x,issue,z):
    t=h[0]
    fit=t<issue-7*1440
    pred,_=prediction(t[fit],x[fit],t[~fit],["spin"])
    a=pred["spin"][:,:,0]
    r=x[~fit,:,0]-a
    e=residuals(t[~fit],r)
    count=len(e)
    if count<1000:
        return {},count
    # Shift acts on both layers and must explain the shape of both currents.
    ix=np.arange(len(r)-9)[:,None]+np.arange(10)
    ix=ix[(np.diff(t[~fit][ix],axis=1)==6).all(1)&np.isfinite(r[ix]).all((1,2))]
    derivative=np.gradient(a,t[~fit],axis=0)[ix]
    d2=(derivative**2).sum((1,2))
    dt=np.divide((e*derivative).sum((1,2)),d2,out=np.zeros(count),where=d2>0)
    dt=np.clip(dt,-30.,30.)
    remainder=(e-derivative*dt[:,None,None]).mean(1)
    results={"shift":[],"phase":[]}
    direct=z[::6].reshape(-1,10,2)
    clock=np.arange(0,len(z),6).reshape(-1,10)
    for i in range(0,len(clock),16):
        tau=np.clip(clock[i:i+16,None,:]+dt[None,:,None],0,len(z)-1.)
        j=np.minimum(tau.astype(int),len(z)-2)
        moved=z[j]+(tau-j)[...,None]*(z[j+1]-z[j])
        results["shift"].append(frequencies(first(moved)))
        results["phase"].append(frequencies(first(moved+remainder[None,:,None,:])))
    return {k:np.concatenate(v) for k,v in results.items()}|{"mean":journey(direct,e.mean(1,keepdims=True))},count


def point_rank(z,n):
    # Larger means closer to a sustained event even when no pair crosses the cut.
    b=z[::6].reshape(-1,10,2)
    a=np.minimum(b[...,0],-b[...,1])
    c=np.minimum(-b[...,0],b[...,1])
    v=np.stack([np.minimum(y[:,:-1],y[:,1:]).max(1) for y in (c,a)],axis=1)
    chosen=np.argsort(-v.max(1),kind="stable")[:n]
    calls=np.zeros(len(z)//60,dtype=int)
    calls[chosen]=np.argmax(v[chosen],axis=1)*2-1
    assert np.count_nonzero(calls)==n
    return calls


def archives():
    with chdir(Path("../turn-transfer")):
        for _,site,issue,h,target,_ in series():
            yield "earlier",site,issue,h,target,None
    proof=json.loads(Path("predictions.json").read_text())
    for m in json.loads(Path("histories.json").read_text()):
        site=m["site"]
        if site in proof:
            yield ("later",site,stamp(m["start"])+28*1440,samples(m,False),samples(m,True),
                   sealed(site,"primary",proof))


def main():
    summary=[]
    records=[]
    for period,site,issue,h,a,values in archives():
        group="bay" if site.startswith("SFB") else "external"
        x=profile(h,"primary")
        past,keep=hourly(h[0],x[:,:,0],issue-28*1440,28)
        rec=dict(period=period,site=site,campaign=site[:5],group=group,history=keep.sum(),status="history")
        records.append(rec)
        if keep.sum()<.8*len(keep):
            continue
        if values is None:
            values,_=prediction(h[0],x,issue+np.arange(14*1440),["spin","joint","interact"])
        z=values["spin"][:,:,0]
        new,count=shifted(h,x,issue,z)
        rec.update(paths=count,status="paths")
        if not new:
            continue
        pred,calls,n,paths,budget=make(site,issue,h,values)
        assert n==keep.sum() and paths==count
        pred.update(new)
        number=int(np.rint(np.count_nonzero(past[keep])*336./n))
        ranks={k:rank(pred[k],number) for k in ("path","constant","interaction_path","mean","phase","shift")}
        ranks["spin"]=point_rank(z,number)
        y,ok=hourly(a[0],profile(a,"primary")[:,:,0],issue,14)
        rec.update(status="targets",hours=ok.sum(),direct=budget,capacity=number)
        if ok.sum()<.8*336:
            continue
        rec.update(status="scored")
        t=np.arange(336)
        for name,span in [("two_weeks",t>=0),("first_five",t<120),("day14",t>=312)]:
            mask=span&ok
            if mask.sum()<.8*span.sum():
                continue
            meta=dict(period=period,site=site,campaign=site[:5],group=group,span=name,budget=budget,capacity=number)
            for k,p in pred.items():
                summary.append(dict(**meta,**ratings(k,mask,p,warnings(p),y)))
            for prefix,choices in (("rank_",calls),("rate_",ranks)):
                for k,c in choices.items():
                    summary.append(dict(**meta,**ratings(prefix+k,mask,pred[k],c,y)))
    d=pd.DataFrame(summary)
    r=pd.DataFrame(records)
    assert not r.site.duplicated().any() and len(r)==39
    cols=["site","span","method"]
    a=pd.read_csv("hour.csv").set_index(cols)
    z=d[d.period=="later"].set_index(cols).loc[a.index,a.columns]
    pd.testing.assert_frame_equal(a,z,check_dtype=False,atol=1e-12,rtol=1e-12)
    d.to_csv("transfer.csv",index=False)
    r.to_csv("transfer-support.csv",index=False)
    changes=[]
    for (period,group),q in d[d.span=="two_weeks"].groupby(["period","group"]):
        for campaign in ["none",*sorted(q.campaign.unique())]:
            m=q[q.campaign!=campaign]
            if not len(m):
                continue
            for k,b in m.groupby("method"):
                base="rate_spin" if k.startswith("rate_") else "spin"
                cmp=m[m.method==base].set_index("site").loc[b.site]
                history=m[m.method=="history"].set_index("site").loc[b.site]
                assert np.array_equal(b.n.values,cmp.n.values)
                row=dict(period=period,group=group,omit=campaign,sites=len(b),method=k,control=base,
                         brier=b.brier.mean(),prior=history.brier.mean(),
                         losses5=(b.brier.values>1.05*history.brier.values).sum())
                for col in ("hits","false","retained"):
                    row[col]=b[col].sum()
                    row["change_"+col]=row[col]-cmp[col].sum()
                changes.append(row)
    pd.DataFrame(changes).to_csv("transfer-check.csv",index=False)
    print(r.groupby(["period","group","status"]).size())


if __name__=="__main__":
    main()
