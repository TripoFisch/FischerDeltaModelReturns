"""Background tests. Gauge levels are limited strictly to prelaunch blocks."""
import numpy as np
import pandas as pd
from zipfile import ZipFile
from acquire import RAW
from observation import stamp, checked
from usgs_read import name, clock
from ranking import launches, velocity
from background import fitted, terms, WIDTH
from profiles import valid, N


def levels():
    checked("observed.zip")
    runs=pd.read_csv("../projections/coverage.csv").query('status=="usable"')
    data={}
    with ZipFile(RAW/"observed.zip") as z:
        for site,part in runs.groupby("site"):
            t=clock(z,site)
            for month in part.month:
                end=stamp(month+"-15")
                pick=(t>=end-N*15)&(t<end)
                assert end<stamp("2023-01-01")
                for m in ("2022-06","2022-09"):
                    lo=stamp(m+"-01")
                    assert not (pick&(t>=lo)&(t<lo+28*1440)).any()
                with z.open(name(site,"Water Surface")) as fp:
                    a=np.loadtxt([line for i,line in enumerate(fp) if pick[i]],delimiter=",")
                assert len(a)==pick.sum()
                grid=np.full(N,np.nan)
                grid[(t[pick]-end)//15+N]=np.where((a>0)&np.isfinite(a),a,np.nan)
                data[(site,month)]=grid
    return data


def stage(t,x,s,h,y,status):
    depth=[]
    for k in range(len(y),0,-1):
        mask=(t>=s-k*WIDTH)&(t<s-(k-1)*WIDTH)&valid(x)&np.isfinite(h)
        depth.append(h[mask].mean() if mask.sum()>=80 else np.nan)
    values=np.array(depth)
    X=np.column_stack([values[1:],np.diff(values)])
    Y=y[1:,0]
    ok=np.isfinite(X).all(1)&np.isfinite(Y).all(1)
    status.update(transitions=ok.sum(),level=values[-1],change=X[-1,1])
    result={}
    for tag,cols in (("height",[0]),("change",[1]),("stage",[0,1])):
        correction=np.zeros(2)
        enabled=False
        if ok[-1] and ok.sum()>=5:
            a=X[ok][:,cols]
            a=a-a.mean(0)
            b=Y[ok]-Y[ok].mean(0)
            coef,_,rank,_=np.linalg.lstsq(a,b,rcond=None)
            if rank==len(cols):
                correction=Y[-1]-a[-1]@coef
                enabled=True
        result[tag]=correction
        status[tag+"_used"]=enabled
    return result


def pulse(y):
    u=y[:,0]
    ok=np.isfinite(u).all(1)
    last=u[-1] if ok[-1] else np.zeros(2)
    mag=np.linalg.norm(last)
    unit=last/max(mag,1e-14)
    result=dict(last=last,three=u[-3:].mean(0) if ok[-3:].all() else np.zeros(2))
    z=u@unit
    for key,window in (("median",7),("minimum",3)):
        scale=0.
        if ok[-window:].all():
            scale=(np.median if window==7 else np.min)(z[-window:])
        result[key]=unit*np.clip(scale,0.,mag)
    return result


def main():
    predict=fitted()
    h=levels()
    stats=[]
    out=([],[],[])
    ref=pd.read_csv("coefficients.csv").set_index(["dataset","site","month"])
    for dataset,site,month,step,s,t,x,at,y,_ in launches():
        info=dict(site=site,month=month,dataset=dataset,campaign=month if dataset=="usgs" else site[:5])
        meta=info.copy()
        full,_=predict(t,x,at,["interact"])
        c=full["interact"][:len(t)]
        q=full["interact"][len(t):]
        blocks=terms(t,x-c,s,step)
        errors=pulse(blocks)
        if dataset=="usgs":
            errors.update(stage(t,x,s,h[(site,month)],blocks,meta))
        pred=dict(interact=q)
        for key,v in errors.items():
            pred[key]=q+v
            meta[key+"_u"]=v[0]
            meta[key+"_side"]=v[1]
        entry=ref.loc[(dataset,site,month)]
        np.testing.assert_allclose(entry.u,errors["last"][0],rtol=0.,atol=1.e-12)
        decay=entry.persistence**((at-s)/WIDTH) if entry.supported else np.zeros(len(at))
        pred["relax"]=q+decay[:,None,None]*errors["minimum"]
        for values in pred.values():
            assert abs(np.diff(values-q,axis=1)).max()<1.e-12
        velocity(info,step,s,at,y,pred,out)
        stats.append(meta)
    results=pd.DataFrame(out[0])
    src=pd.read_csv("background.csv").query('method=="mean"').set_index(["dataset","site","month"])
    ctl=results[results.method=="last"].set_index(["dataset","site","month"])
    np.testing.assert_allclose(src.rmse,ctl.loc[src.index].rmse,atol=1.e-10)
    from comparison import comparisons
    comparisons(results,"interact",["rmse","vector","first5","final","first5_vector","final_vector"]).to_csv(
        "pulse-check.csv",index=False,float_format="%.10g")
    for key,rows in zip(("pulse","pulse-daily","pulse-signs","pulse-state"),(*out,stats)):
        pd.DataFrame(rows).to_csv(key+".csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
