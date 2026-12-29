"""Transfer the shear contrast and signed warning tests without changing the allowance."""
from contextlib import chdir
from pathlib import Path
import numpy as np
import pandas as pd
import fortnight
from profiles import cases, half, valid, N, code, events
from vector import norm, prediction
from current import METHODS, rms
from step import archives
from seal import profile


PREV=Path("../paired-survey").resolve()


def launches():
    for site,m,t,v in cases():
        yield "usgs",site,m,15,t[N],t[:N],half(v[:N]),t[N:],half(v[N:]),None
    with chdir(PREV):
        for era,site,s,h,a,frozen in archives():
            group="bay" if site.startswith("SFB") else "outside"
            yield (era+"_"+group,site,str(np.datetime64(int(s),"m"))[:10],6,s,h[0],
                   profile(h,"primary"),a[0],profile(a,"primary"),frozen)


def join(mean,delta):
    q=np.stack([mean+delta,mean-delta],axis=1)
    assert abs(q.mean(1)-mean).max()<1.e-12
    return q


def alternatives(t,x,at):
    q,_=prediction(t,x,at,METHODS)
    names=["interact","joint","spin","rate_orbit"]
    p={k:q[k] for k in names}
    shear={k:(p[k][:,0]-p[k][:,1])*.5 for k in names}
    mean=p["interact"].mean(1)
    for k in names[1:]:
        p["shear_"+k]=join(mean,shear[k])
    p["mean_joint"]=join(p["joint"].mean(1),shear["interact"])
    p["average"]=join(mean,np.mean(list(shear.values()),axis=0))
    d=shear["interact"]
    unit=d/np.maximum(norm(d)[:,None],1.e-15)
    minimum=np.min([(z*unit).sum(1) for z in shear.values()],axis=0)
    p["common"]=join(mean,unit*np.maximum(minimum,0.)[:,None])
    if valid(x)[-1]:
        p["hold"]=np.broadcast_to(x[-1],q["joint"].shape)
    return p


def velocity(meta,step,start,at,y,p,data):
    summary,days,cuts=data
    batch=[]
    per=1440//step
    fortnight.DAY=per
    ok=valid(y)
    fortnight.evaluate(meta["site"],meta["month"],at,y[:,:,0],
                        {k:v[:,:,0] for k,v in p.items()},[],batch,baseline="joint" if "joint" in p else "interact")
    for r in batch:
        k=r["method"]
        z=p[k]
        err=z-y
        def window(a,b):
            i=ok&(at>=start+1440*a)&(at<start+1440*b)
            if i.sum()>=.8*(b-a)*per:
                return dict(n=i.sum(),axial=rms(err[i,:,0]),vector=rms(norm(err[i])))
            return dict(n=i.sum(),axial=np.nan,vector=np.nan)
        for label,l,h in (("first5",0,5),("final",13,14),("week2",7,14)):
            a=window(l,h)
            r[label]=a["axial"]
            r[label+"_vector"]=a["vector"]
        for j in range(14):
            days.append(dict(**meta,method=k,day=j+1,**window(j,j+1)))
        r.update(meta)
        r.update(vector=rms(norm(err[ok])),mean=rms(err[ok,:,0].mean(1)),
                 shear=rms(np.diff(err[ok,:,0],axis=1)*.5))
        for c in (1,2,4):
            e=events(code(y[ok,:,0],c/100),code(z[ok,:,0],c/100))
            cuts.append(dict(**meta,method=k,cm=c,**e))
            if c==2:
                r.update(signed_hits=e["hits"],signed_false=e["false"])
    summary.extend(batch)


def strength(v):
    a,b=v[...,0],v[...,1]
    return np.stack([np.minimum(-a,b),np.minimum(a,-b)],-1)


def best(w,count,strict=True):
    sign=np.sign(w[:,1]-w[:,0])
    sign[sign==0]=-1
    chance=w.max(1)
    order=np.argsort(-chance,kind="stable")[:count]
    if strict:
        order=order[chance[order]>0.]
    a=np.zeros(len(w),dtype=int)
    a[order]=sign[order]
    return a


def rank(meta,step,start,t,x,at,y,grid,rows,support):
    train=t<start-7*1440
    good=valid(x)
    n=14*1440//step
    earlier=(train&good).sum()
    week=(~train&good).sum()
    used=min(earlier/21,week/7)>=.8*1440/step
    i=(at-start)//step
    assert i.min()>=0 and i.max()<n
    present=valid(y)&(np.bincount(i,minlength=n)[i]==1)
    ok=used and present.sum()>=.8*n
    support.append(dict(**meta,eligible=ok,earlier=earlier,week=week,matched=present.sum(),
                        dropped=valid(y).sum()-present.sum(),offset_max=((at-start)%step).max()))
    if not ok:
        return
    fit,_=prediction(t[train],x[train],t[~train],["interact"])
    e=(x[~train,:,0]-fit["interact"][:,:,0])[good[~train]]
    z=grid["interact"][:,:,0]
    for cm in (1,2,4):
        c=cm/100
        control=code(grid["joint"][:,:,0],c)
        budget=(control!=0).sum()
        chances=[]
        excess=[]
        for j in range(0,n,96):
            s=strength(z[j:j+96,None,:]+e)
            chances.append((s>=c).mean(1))
            excess.append(np.maximum(s-c,0.).mean(1))
        calls=dict(joint=control,interact=code(z,c),margin=best(strength(z),budget,False),
                   chance=best(np.concatenate(chances),budget),excess=best(np.concatenate(excess),budget))
        obs=code(y[present,:,0],c)
        for k,a in calls.items():
            est=a[i[present]]
            rows.append(dict(**meta,cm=cm,method=k,budget=budget,issued=(a!=0).sum(),
                             retained=(est!=0).sum(),n=len(obs),**events(obs,est)))


def main():
    results=([],[],[])
    rows=[]
    support=[]
    for dataset,site,month,step,s,t,x,at,y,frozen in launches():
        assert t[-1]<s and at.min()>=s and at.max()<s+1440*14
        meta=dict(dataset=dataset,site=site,month=month,campaign=month if dataset=="usgs" else site[:5])
        # Every minute in the entire future fortnight, before picking observed clocks.
        all_p=alternatives(t,x,s+np.arange(1440*14))
        if frozen:
            for k in ("spin","joint","interact"):
                np.testing.assert_allclose(all_p[k],frozen[k],rtol=0.,atol=1.e-10)
        grid={k:v[::step] for k,v in all_p.items()}
        rank(meta,step,s,t,x,at,y,grid,rows,support)
        velocity(meta,step,s,at,y,{k:v[at-s] for k,v in all_p.items()},results)
        print(dataset,site,month,flush=True)
    d=pd.DataFrame(results[0])
    old=pd.read_csv("current.csv").query('view=="original" and method in ["joint","spin","rate_orbit","interact","hold"]')
    cols=["site","month","method"]
    ref=old.set_index(cols)
    own=d[d.dataset=="usgs"].set_index(cols).loc[ref.index]
    fields=["rmse","vector","samples","signed_hits","signed_false","flood_penalty","ebb_penalty"]
    np.testing.assert_allclose(own[fields],ref[fields],atol=1.e-9,rtol=1.e-9,equal_nan=True)
    assert len(support)==66
    for name,content in zip(["hybrid","hybrid-daily","hybrid-signs","rank","rank-support"],(*results,rows,support)):
        pd.DataFrame(content).to_csv(name+".csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
