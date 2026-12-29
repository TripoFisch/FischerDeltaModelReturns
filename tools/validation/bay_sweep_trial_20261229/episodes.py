"""Warnings by scheduled profile and by distinct sustained episode."""
import numpy as np
import pandas as pd
from distance import series
from ranking import valid, prediction, strength, best, code, events
from comparison import ranks, slices


def episodes(t,sign,step):
    # An irregular or missing observation breaks the run.
    together=(sign[1:]==sign[:-1])&(np.diff(t)==step)
    starts=np.flatnonzero(~np.r_[False,together])
    stops=np.flatnonzero(~np.r_[together,False])
    return [((t[a]+t[b])*.5,sign[a]) for a,b in zip(starts,stops) if b>a and sign[a]]


def peaks(scores,n,step):
    # Nonmaximum suppression for each sign. A reverse turn can have the opposite sign.
    if n==0:
        return []
    out=[]
    possible=np.ones(scores.shape,dtype=bool)
    for j in np.argsort(-scores.ravel(),kind="stable"):
        i,k=divmod(j,2)
        if possible[i,k]:
            out.append((i*step,2*k-1))
            radius=(30-1)//step
            possible[max(0,i-radius):i+radius+1,k]=False
            if len(out)==n:
                break
    assert len(out)==n
    return sorted(out)


def align(y,p,limit):
    hits=0
    cost=0.
    for sign in [-1,1]:
        obs=[a for a,b in y if b==sign]
        forecast=[a for a,b in p if b==sign]
        # Ordered one-to-one matching. Pairing across a crossing can be
        # uncrossed without losing support or increasing absolute cost.
        prev=[(0,0.)]*(len(forecast)+1)
        for t in obs:
            row=[(0,0.)]
            for i,f in enumerate(forecast):
                result=max(prev[i+1],row[-1])
                if abs(t-f)<=limit:
                    h,c=prev[i]
                    result=max(result,(h+1,c-abs(t-f)))
                row.append(result)
            prev=row
        h,c=prev[-1]
        hits+=h
        cost-=c
    return hits,cost


def fields(z,step,c):
    past=np.vstack([z[1],z[:-1]])
    future=np.vstack([z[1:],z[-2]])
    other=np.maximum(past,future)
    small=np.minimum(z,other)
    tri=np.zeros_like(z)
    w=np.zeros((len(z),1))
    high=np.full_like(z,-np.inf)
    for j in range(-30//step,30//step+1):
        offset=abs(j)*step/30
        a,b=max(0,j),min(len(z),len(z)+j)
        field=slice(a-j,b-j)
        tri[a:b]+=(1-offset)*z[field]
        w[a:b]+=1-offset
        high[a:b]=np.maximum(high[a:b],small[field]-c*offset)
    return dict(margin=z,minimum=small,average=.5*(z+other),triangle=tri/w,penalized=high)


def main():
    assert align([(0,1),(25,1)],[(20,1),(35,1)],20)==(2,30.)
    assert align([(0,1),(25,1)],[(20,1)],20)==(1,5.)
    assert align([(0,1)],[(0,-1)],30)==(0,0.)
    assert episodes(np.array([0,6,13,19,25]),np.array([1,1,1,1,0]),6)==[(3.,1),(16.,1)]
    calls=[]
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
        z=strength(p["interact"][::step,:,0])
        for cm in [1,2,4]:
            meta=dict(dataset=group,site=site,month=month,cm=cm,
                      campaign=month if group=="usgs" else site[:5])
            ctrl=code(p["joint"][::step,:,0],cm/100)
            budget=(ctrl!=0).sum()
            choices=fields(z,step,cm/100)
            planned={"joint":ctrl}|{k:best(q,budget,False) for k,q in choices.items()}
            ref=episodes(grid,ctrl,step)
            once={"joint":ref}|{k:peaks(q,len(ref),step) for k,q in choices.items()}
            obs=code(y[:,:,0],cm/100)
            pair=use[1:]&use[:-1]&(np.diff(at)==step)&(obs[1:]==obs[:-1])
            keep=np.r_[pair,False]|np.r_[False,pair]
            actual=episodes(at-s,np.where(valid(y),obs,0),step)
            complete=all(np.count_nonzero(q[i[use]])==budget for q in planned.values())
            for key,q in planned.items():
                assert np.count_nonzero(q)==budget
                pred=q[i[use]]
                for tag,a in [("single",obs),("adjacent",np.where(keep,obs,0))]:
                    calls.append(dict(**meta,method=key,definition=tag,complete=complete,
                                      n=use.sum(),issued=budget,retained=np.count_nonzero(pred),
                                      **events(a[use],pred)))
                for limit in [15,30,60]:
                    h,d=align(actual,once[key],limit)
                    turns.append(dict(**meta,method=key,limit=limit,observed=len(actual),
                                      calls=len(ref),matched=h,missed=len(actual)-h,
                                      unmatched=len(ref)-h,minutes=d,cost=d+60*(len(actual)-h)))
    d=pd.DataFrame(calls)
    old=pd.read_csv("carry-warnings.csv")
    order=["dataset","site","month","cm","definition","method"]
    prior=old.set_index(order)
    matched=d.set_index(order).loc[prior.index]
    for f in ["issued","retained","n","hits","false","actual"]:
        assert np.array_equal(matched[f].values,prior[f].values)
    reports=[]
    for key,a in d.groupby("definition"):
        for keep,b in [("all",a),("complete",a[a.complete])]:
            reports.append(ranks(b).assign(definition=key,support=keep))
    e=pd.DataFrame(turns)
    summary=[]
    for (group,cm,limit),g in e.groupby(["dataset","cm","limit"]):
        for kind,name,w in slices(g):
            if kind not in ("all","campaign"):
                continue
            b=w.groupby("method")[["observed","calls","matched","missed","unmatched","minutes","cost"]].sum()
            b["penalty"]=b.cost/b.observed
            b["gain"]=b.matched-b.loc["joint","matched"]
            b["difference"]=b.penalty-b.loc["joint","penalty"]
            summary.append(b.reset_index().assign(dataset=group,cm=cm,limit=limit,subset=kind,removed=name))
    for f,a in zip(["calls","group","episodes","episode-check"],[d,pd.concat(reports),e,pd.concat(summary)]):
        a.to_csv("clock-"+f+".csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
