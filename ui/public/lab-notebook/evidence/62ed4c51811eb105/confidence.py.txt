"""Cluster support and warning sensitivity without assuming independent samples."""
import numpy as np
import pandas as pd
from ranking import launches, best, strength
from vector import prediction
from profiles import code, valid, events


def intervals(d):
    s=d.query('method in ["joint","interact","hold"]').pivot(
        index=["dataset","campaign","month","site"],columns="method",values="rmse").reset_index()
    rng=np.random.default_rng(40629)
    rows=[]
    for g,x in s.groupby("dataset"):
        delta=x.interact-x.joint
        row=dict(dataset=g,starts=len(x),wins=(delta<0).sum(),joint=x.joint.mean(),
                 interact=x.interact.mean(),delta=delta.mean(),percent=100*delta.mean()/x.joint.mean(),
                 matched=x.hold.count(),hold=x.hold.mean(),vs_hold=x.loc[x.hold.notna(),"interact"].mean(),
                 wins_hold=(x.interact<x.hold).sum())
        blocks=x.assign(change=delta).groupby("campaign").change.agg(["sum","size"]).to_numpy()
        row.update(clusters=len(blocks))
        if len(blocks)>1:
            picks=rng.integers(len(blocks),size=(10000,len(blocks)))
            values=blocks[picks].sum(1)
            lo,hi=np.quantile(values[:,0]/values[:,1],[.025,.975])
            a=blocks.sum(0)-blocks
            row.update(low=lo,high=hi,worst_omission=max(a[:,0]/a[:,1]))
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    d=pd.read_csv("hybrid.csv")
    intervals(d).to_csv("intervals.csv",index=False)
    arms=[]
    for group,site,month,step,s,t,x,at,y,frozen in launches():
        valid21=valid(x)&(t<s-7*1440)
        valid7=valid(x)&(t>=s-7*1440)
        if min(valid21.sum()/21,valid7.sum()/7)<.8*1440/step:
            continue
        q,_=prediction(t,x,s+np.arange(0,14*1440,step),["joint","interact"])
        ctrl=code(q["joint"][:,:,0],.02)
        pred=best(strength(q["interact"][:,:,0]),(ctrl!=0).sum(),False)
        slot=(at-s)//step
        i=valid(y)&(np.bincount(slot,minlength=len(ctrl))[slot]==1)
        target=code(y[:,:,0],.02)
        pair=i[1:]&i[:-1]&(slot[1:]==slot[:-1]+1)&(target[1:]==target[:-1])&(target[1:]!=0)
        persistent=np.r_[False,pair]|np.r_[pair,False]
        sustained=np.where(persistent,target,0)
        for k,est in (("joint",ctrl),("margin",pred)):
            guess=est[slot[i]]
            a=events(target[i],guess)
            b=events(sustained[i],guess)
            arms.append(dict(dataset=group,site=site,month=month,method=k,retained=(guess!=0).sum(),
                             sustained=b["actual"],kept=b["hits"],other=b["false"],
                             isolated=a["actual"]-b["actual"],**a))
    r=pd.DataFrame(arms)
    idx=["dataset","site","month","method"]
    a=pd.read_csv("rank.csv").query('cm==2 and method in ["joint","margin"]').set_index(idx).sort_index()
    b=r.set_index(idx).sort_index()
    assert a.index.equals(b.index)
    for key in ("retained","hits","false","actual"):
        assert np.array_equal(a[key],b[key])
    r.to_csv("sustained.csv",index=False)
    print(pd.read_csv("intervals.csv").round(6).to_string(index=False))
    print(r.groupby(["dataset","method"])[["actual","sustained","retained","hits","kept","other"]].sum())


if __name__=="__main__":
    main()
