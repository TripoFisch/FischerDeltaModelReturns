"""Tidal vector transfer on fixed 15-minute two-component profiles."""
import numpy as np
import pandas as pd
import fortnight
from vector import prediction, matrix, norm, local
from profiles import cases, half, valid, N, DAY, modes, code, events


METHODS=["joint","spin","interact","orbit","vector","accelerate","rate_orbit"]


def rms(x):
    return np.sqrt(np.mean(x*x))


def predict(t,x,at,check=True):
    assert t[-1]<at[0] and len(t)==N
    p,condition=prediction(t,x,at,METHODS)
    quality=dict(condition=condition)
    ok=valid(x)
    A=matrix(t-t[0])
    b,_,rank,_=np.linalg.lstsq(A[ok],x[ok].reshape(-1,4),rcond=None)
    assert rank==A.shape[1]
    p["seven"]=(matrix(at-t[0])@b).reshape(-1,2,2)
    if ok[-1]:
        p["hold"]=np.broadcast_to(x[-1],p["joint"].shape)
    if check:
        for key,theta in (("rotated",37),("reflected",None)):
            angle=np.repeat(np.deg2rad(theta or 0),2)
            transform=lambda a,s:local(a,s*angle) if theta else a*np.array([1.,-1.])
            other,_=prediction(t,transform(x,1),at,METHODS)
            defect=max(abs(transform(other[k],-1)-p[k]).max() for k in METHODS if k!="joint")
            quality[key]=defect
            assert defect<1.e-6
    return p,quality


def judge(site,month,view,at,y,p,data):
    records,days,cuts=data
    batch=[]
    daily=[]
    fortnight.DAY=DAY
    fortnight.evaluate(site,month,at,y[:,:,0],{k:v[:,:,0] for k,v in p.items()},daily,batch,baseline="joint")
    ok=valid(y)
    for r in batch:
        k=r["method"]
        q=p[k]
        def window(l,h):
            i=ok&(at>=at[0]+l*1440)&(at<at[0]+h*1440)
            if i.sum()>=.8*(h-l)*DAY:
                x=q[i]-y[i]
                return rms(x[:,:,0]),rms(norm(x))
            return np.nan,np.nan
        axial,vec=window(0,14)
        assert abs(axial-r["rmse"])<1.e-10
        r.update(view=view,vector=vec,mean=rms((q[ok,:,0]-y[ok,:,0]).mean(1)),
                 contrast=rms(np.diff((q[ok,:,0]-y[ok,:,0]),axis=1)*.5))
        for key,l,h in [("first5",0,5),("final",13,14),("week2",7,14)]:
            r[key],r[key+"_vector"]=window(l,h)
        for cm in (1,2,4):
            e=events(code(y[ok,:,0],cm/100),code(q[ok,:,0],cm/100))
            cuts.append(dict(site=site,month=month,view=view,method=k,cm=cm,**e))
            if cm==2:
                r.update(signed_hits=e["hits"],signed_false=e["false"],wrong=e["wrong"])
    records.extend(batch)
    for day in daily:
        day["view"]=view
        days.append(day)


def main():
    out=([],[],[])
    stats=[]
    for site,month,grid,v in cases():
        t,at=grid[:N],grid[N:]
        x=half(v[:N])
        y=half(v[N:])
        p,info=predict(t,x,at)
        for k in (1,2,4):
            reduced=half(modes(v[:N],k))
            assert np.array_equal(valid(x),valid(reduced))
            z,_=prediction(t,reduced,at,["spin"])
            raw=z["spin"]
            p[f"cos{k}"]=raw
            p[f"shape{k}"]=raw-raw.mean(1,keepdims=True)+p["spin"].mean(1,keepdims=True)
            assert abs(p[f"shape{k}"].mean(1)-p["spin"].mean(1)).max()<1.e-12
        stats.append(dict(site=site,month=month,**info))
        judge(site,month,"original",at,y,p,out)
        for view,deg in [("plus",10),("minus",-10),("inner",0)]:
            if not deg and v.shape[1]<7:
                continue
            a=local(half(v) if deg else half(v[:,1:-1]),np.repeat(np.deg2rad(deg),2))
            a[~valid(v)]=np.nan
            assert np.array_equal(valid(v),valid(a))
            q,_=prediction(t,a[:N],at,["joint","spin","interact"])
            judge(site,month,view,at,a[N:],q,out)
    data=pd.DataFrame(out[0])
    old=pd.read_csv("../projected-tide/slack-scores.csv").query('dataset=="usgs" and method in ["joint","clocks","hold"]')
    cols=["site","month","method"]
    metrics=["rmse","samples","signed_hits","false","flood_penalty","ebb_penalty","final"]
    a=data.query('view=="original" and method in ["joint","clocks","hold"]').set_index(cols)[metrics].sort_index()
    b=old.set_index(cols)[metrics].sort_index()
    assert a.index.equals(b.index)
    np.testing.assert_allclose(a,b,equal_nan=True,atol=1.e-11,rtol=1.e-8)
    for name,rows in zip(("current","daily","signs","numerical"),(*out,stats)):
        pd.DataFrame(rows).to_csv(name+".csv",index=False,float_format="%.12g")
    print(len(a),"prior controls verified",len(data),"trials")


if __name__=="__main__":
    main()
