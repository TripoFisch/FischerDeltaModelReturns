"""Retain each joint episode and search its local timing using forecast velocities."""
import numpy as np
import pandas as pd
from episodes import episodes, align, valid, series, prediction, strength, code, slices


def shift(ref,z):
    methods={"joint":ref,"local":[],"mean":[],"half":[]}
    margins=strength(z)
    zero=-abs(z.mean(1))
    for j,(t,sign) in enumerate(ref):
        lo=max(0.,t-30,(t+ref[j-1][0])/2 if j else 0.)
        hi=min(len(z)-1,t+30,(t+ref[j+1][0])/2 if j<len(ref)-1 else len(z)-1)
        idx=np.arange(int(np.ceil(lo)),int(np.floor(hi))+1)
        def best(score):
            return idx[np.lexsort((idx,abs(idx-t),-score[idx]))[0]]
        dest=best(margins[:,int(sign>0)])
        methods["local"].append((dest,sign))
        methods["half"].append(((t+dest)*.5,sign))
        methods["mean"].append((best(zero),sign))
    assert all(len(a)==len(ref) and all(abs(t-r)<=30 and d==e for (t,d),(r,e) in zip(a,ref)) for a in methods.values())
    return methods


def main():
    turns=[]
    for group,site,month,step,s,t,x,at,y,_ in series():
        tr=t<s-7*1440
        ok=valid(x)
        if min((tr&ok).sum()/21,(~tr&ok).sum()/7)<.8*1440/step:
            continue
        grid=np.arange(0,14*1440,step)
        i=(at-s)//step
        use=valid(y)&(np.bincount(i,minlength=len(grid))[i]==1)
        if use.sum()<.8*len(grid):
            continue
        p,_=prediction(t,x,s+np.arange(14*1440),["joint","interact"])
        for cm in [1,2,4]:
            meta=dict(dataset=group,site=site,month=month,cm=cm,
                      campaign=month if group=="usgs" else site[:5])
            ref=episodes(grid,code(p["joint"][::step,:,0],cm/100),step)
            forecasts=shift(ref,p["interact"][:,:,0])
            obs=code(y[:,:,0],cm/100)
            actual=episodes(at-s,np.where(valid(y),obs,0),step)
            for key,f in forecasts.items():
                for limit in [15,30,60]:
                    h,d=align(actual,f,limit)
                    turns.append(dict(**meta,method=key,limit=limit,observed=len(actual),
                                      calls=len(ref),matched=h,missed=len(actual)-h,
                                      unmatched=len(ref)-h,minutes=d,cost=d+60*(len(actual)-h)))
    e=pd.DataFrame(turns)
    ref=pd.read_csv("clock-episodes.csv").query('method=="joint"')
    ctrl=e.query('method=="joint"').reset_index(drop=True)
    pd.testing.assert_frame_equal(ctrl,ref.reset_index(drop=True),check_dtype=False,check_exact=True)
    print("reference rows",len(ctrl))
    summary=[]
    for (group,cm,limit),g in e.groupby(["dataset","cm","limit"]):
        for kind,name,w in slices(g):
            if kind not in ("all","campaign"):
                continue
            b=w.groupby("method")[["observed","calls","matched","missed","unmatched","minutes","cost"]].sum()
            b["penalty"]=b.cost/b.observed
            b["mae"]=b.minutes/b.matched
            b["gain"]=b.matched-b.loc["joint","matched"]
            for field in ["mae","penalty"]:
                b[field+"_difference"]=b[field]-b.loc["joint",field]
            summary.append(b.reset_index().assign(dataset=group,cm=cm,limit=limit,subset=kind,removed=name))
    e.to_csv("anchor.csv",index=False)
    a=pd.concat(summary)
    a.to_csv("anchor-check.csv",index=False,float_format="%.12g")
    q=a.query('limit==30 and cm==2 and subset=="all"')
    print(q.pivot(index="dataset",columns="method",values="gain").to_string())
    print(q.pivot(index="dataset",columns="method",values="penalty_difference").round(3).to_string())
    print(q.pivot(index="dataset",columns="method",values="mae_difference").round(3).to_string())
    print(a.query('subset=="all"').pivot_table(index=["cm","limit"],columns="method",values="gain",aggfunc="sum").to_string())


if __name__=="__main__":
    main()
