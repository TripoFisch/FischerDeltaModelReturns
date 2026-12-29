"""Hourly development replay. Never condition paths on the target tide."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from issue import samples, sealed, stamp
from vector import prediction
from seal import profile, label, frequencies


def first(x):
    """First pair with opposition sustained for two consecutive readings."""
    a=label(x,.02)
    sustained=np.where(a[...,:-1]==a[...,1:],a[...,:-1],0)
    return np.take_along_axis(sustained,(sustained!=0).argmax(-1)[...,None],axis=-1)[...,0]


def hourly(t,x,base,days):
    # One recorded reading per slot. Never fill gaps or use a second reading.
    slot=(t-base)//6
    n=days*240
    assert slot.min()>=0 and slot.max()<n
    data=np.full((n,2),np.nan)
    data[slot]=x
    data[np.bincount(slot,minlength=n)!=1]=np.nan
    blocks=data.reshape(-1,10,2)
    return first(blocks),np.isfinite(blocks).all((1,2))


def residuals(t,e):
    ix=np.arange(len(t)-9)[:,None]+np.arange(10)
    good=(np.diff(t[ix],axis=1)==6).all(1)&np.isfinite(e[ix]).all((1,2))
    return e[ix[good]]


def journey(x,e):
    return np.concatenate([frequencies(first(x[j:j+16,None]+e)) for j in range(0,len(x),16)])


def warnings(p):
    a=p.argmax(1)-1
    a[(p==p.max(1)[:,None]).sum(1)>1]=0
    return a


def rank(p,budget):
    f=p[:,[0,2]]
    chance=f.max(1)
    order=np.argsort(-chance,kind="stable")[:budget]
    used=order[chance[order]>0]
    calls=np.zeros(len(p),dtype=int)
    calls[used]=2*f[used].argmax(1)-1
    return calls


def make(site,issue,h,values):
    x=profile(h,"primary")[:,:,0]
    t=h[0]
    past,keep=hourly(t,x,issue-28*1440,28)
    assert keep.sum()>=.8*len(keep)
    train=t<issue-7*1440
    assert t.max()<issue
    fit,_=prediction(t[train],profile(h,"primary")[train],t[~train],["spin","interact"])
    pred={}
    for name in ("spin","joint","interact"):
        y=values[name][::6,:,0].reshape(-1,10,2)
        pred[name]=np.eye(3)[first(y)+1]
        if name=="joint":
            continue
        e=residuals(t[~train],x[~train]-fit[name][:,:,0])
        assert len(e)>=1000
        if name=="interact":
            pred["interaction_path"]=journey(y,e)
            continue
        count=len(e)
        pred["path"]=journey(y,e)
        rng=np.random.default_rng(214)
        shuffled=np.stack([rng.permutation(v,axis=0) for v in e.transpose(1,0,2)],axis=1)
        pred["shuffle"]=journey(y,shuffled)
        pred["constant"]=journey(y,e[:,:1])
    n=len(pred["spin"])
    pred["history"]=np.broadcast_to(frequencies(past[keep]),(n,3))
    pred["never"]=np.broadcast_to([0.,1.,0.],(n,3))
    budget=np.count_nonzero(warnings(pred["spin"]))
    calls={k:rank(pred[k],budget) for k in ("path","shuffle","constant","interaction_path")}
    return pred,calls,int(keep.sum()),count,budget


def ratings(k,mask,vec,calls,a):
    p,b,y=vec[mask],calls[mask],a[mask]
    good=(b==y)&(y!=0)
    wrong=(b==-y)&(y!=0)
    assert abs(p.sum(1)-1).max()<1e-12 and p.min()>=0.
    return dict(method=k,n=len(y),actual=(y!=0).sum(),expected=(1.-p[:,1]).sum(),
                brier=np.mean(((p-np.eye(3)[y+1])**2).sum(1)),
                hits=good.sum(),false=((b!=0)&~good).sum(),wrong=wrong.sum(),
                missed=((y!=0)&~good).sum(),issued=(calls!=0).sum(),retained=(b!=0).sum())


def main():
    proof=json.loads(Path("predictions.json").read_text())
    rows=[]
    support=[]
    test=np.array([[[1.,-1.],[1.,-1.],[-1.,1.]],[[1.,-1.],[-1.,1.],[1.,-1.]],
                   [[0.,0.],[-1.,1.],[-1.,1.]]])
    assert list(first(test))==[1,0,-1]
    for m in json.loads(Path("histories.json").read_text()):
        site=m["site"]
        if site not in proof:
            continue
        issue=stamp(m["start"])+28*1440
        values=sealed(site,"primary",proof)
        pred,limited,n,paths,budget=make(site,issue,samples(m,False),values)
        target=samples(m,True)
        a,ok=hourly(target[0],profile(target,"primary")[:,:,0],issue,14)
        group="bay" if site.startswith("SFB") else "external"
        meta=dict(site=site,campaign=site[:5],group=group,budget=budget)
        support.append(dict(**meta,history=n,paths=paths,hours=ok.sum()))
        if ok.sum()<.8*336:
            continue
        t=np.arange(336)
        for name,span in [("two_weeks",t>=0),("first_five",t<120),("day14",t>=312)]:
            mask=span&ok
            if mask.sum()<.8*span.sum():
                continue
            for k,p in pred.items():
                rows.append(dict(**meta,span=name,**ratings(k,mask,p,warnings(p),a)))
            for k,calls in limited.items():
                rows.append(dict(**meta,span=name,**ratings("rank_"+k,mask,pred[k],calls,a)))
    pd.DataFrame(support).to_csv("hour-support.csv",index=False)
    pd.DataFrame(rows).to_csv("hour.csv",index=False)


if __name__=="__main__":
    main()
