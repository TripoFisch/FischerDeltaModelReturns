"""Separate observed setup and wind diagnostics from plausible pre-issue forecasts."""
from contextlib import chdir
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from issue import samples, stamp
from vector import prediction
from seal import profile

BASE=Path.cwd()
OLD=BASE.parent/"turn-transfer"
LOG=json.loads(Path("shore-receipts.json").read_bytes())
STATIONS={"SFB":"9414290","DEB":"8557380"}


def read(row,after):
    date=row["issue"][:10]
    start=pd.Timestamp(date)
    fields={}
    for product in ("hourly_height","predictions","wind"):
        tables=[]
        for phase in (["before","after"] if after else ["before"]):
            name=f"{date}-{phase}-{product}.json"
            if not LOG[name].get("count"):
                continue
            payload=(BASE/"shore"/name).read_bytes()
            assert hashlib.sha256(payload).hexdigest()==LOG[name]["sha256"]
            data=json.loads(payload)
            if product!="predictions":
                assert data["metadata"]["id"]==STATIONS[row["site"][:3]]
            table=pd.DataFrame(data["predictions" if product=="predictions" else "data"])
            t=(pd.to_datetime(table.t)-start).dt.total_seconds()/3600
            assert t.is_unique and (t%1==0).all()
            assert (t.between(-192,-1) if phase=="before" else t.between(0,335)).all()
            t=t.astype(int)
            table.index=t
            if product=="wind":
                u=pd.to_numeric(table.s,errors="coerce")
                direction=np.deg2rad(pd.to_numeric(table.d,errors="coerce")-row["axis"])
                tables.append(pd.DataFrame(dict(along=-u*u*np.cos(direction),cross=-u*u*np.sin(direction))))
            else:
                tables.append(pd.to_numeric(table.v,errors="coerce"))
        if tables:
            fields[product]=pd.concat(tables).sort_index()
    full=np.arange(-192,336 if after else 0)
    z=pd.DataFrame(index=full)
    if "hourly_height" in fields and "predictions" in fields:
        z["residual"]=fields["hourly_height"]-fields["predictions"]
        z["change"]=z.residual-z.residual.shift(6)
    if "wind" in fields:
        z[["along","cross"]]=fields["wind"].reindex(full).rolling(6).mean()
    return z


def hours(t,d):
    a=pd.DataFrame(d,index=t//60)
    return a.groupby(level=0).mean().where(a.groupby(level=0).count()>=8)


def rmse(x):
    return float(np.sqrt(np.mean(np.asarray(x)**2)))


def measurements(method,y,correction,h):
    v=y+correction
    data=dict(method=method)
    for n,name in [(6,"six"),(24,"day"),(120,"first5"),(336,"all")]:
        q=v[h<n]
        valid=np.isfinite(q).all(1)
        data[name]=rmse(q[valid]) if valid.sum()>=n*8 else np.nan
    q=hours(h*60,v).reindex(range(336)).rolling(25,min_periods=20).mean().iloc[24:].dropna()
    return dict(**data,count=np.isfinite(v).all(1).sum(),n25=len(q),
                trend=rmse(q) if len(q)>=.8*312 else np.nan)


def run():
    rows,parameters,corr=[],[],[]
    for m in json.loads((OLD/"histories.json").read_bytes()):
        group=m["site"][:3]
        if group not in STATIONS:
            continue
        site=m["site"]
        issue=stamp(m["start"])+28*1440
        assert issue%60==0
        with chdir(OLD):
            history=samples(m,False)
            target=samples(m,True)
        t=history[0]
        at=target[0]
        assert max(t)<issue<=min(at) and max(at)-issue<14*1440
        x=profile(history,"primary")
        test=t>=issue-7*1440
        p,_=prediction(t[~test],x[~test],t[test],["spin"])
        r=hours(t[test]-issue,x[test,:,0]-p["spin"][:,:,0]).reindex(range(-168,0))
        a,_=prediction(t,x,at,["joint","spin"])
        past=read(m,False)
        assert past.index.max()<0
        fits={}
        for law,names in [("setup",["residual","change"]),("wind",["along","cross"]),
                          ("both",["residual","change","along","cross"])]:
            identity=dict(site=site,group=group,issue=issue,source=law)
            if not set(names)<=set(past):
                parameters.append(dict(**identity,status="missing input"))
                continue
            w=past.loc[r.index,names]
            ok=w.notna().all(1)&r.notna().all(1)
            if ok.sum()<.8*168:
                parameters.append(dict(**identity,status="incomplete calibration",n=ok.sum()))
                continue
            avg=w[ok].mean()
            sig=w[ok].std()
            W=((w[ok]-avg)/sig).to_numpy()
            y=r[ok].to_numpy()
            b,_,rank,_=np.linalg.lstsq(W,y-y.mean(axis=0),rcond=None)
            assert rank==len(names)
            last=w.dropna().iloc[-1]
            age=-last.name
            acc=((last-avg)/sig).to_numpy()@b
            params=dict(**identity,status="calibrated",n=ok.sum(),age=age,start_lower=acc[0],start_upper=acc[1])
            for j,name in enumerate(names):
                params[name+"_bottom"]=b[j,0]
                params[name+"_top"]=b[j,1]
            parameters.append(params)
            fits[law]=(names,avg,sig,b,age,acc)
        delta=at-issue
        hour=delta//60
        # The forecast section cannot read either future weather or future setup.
        forecast={"spin":np.zeros((len(at),2)), "joint":a["joint"][:,:,0]-a["spin"][:,:,0]}
        for law,(_,_,_,_,age,acc) in fits.items():
            if age<=2:
                for tau,name in [(np.inf,"hold"),(6.,"short"),(25.,"long")]:
                    forecast[law+"_"+name]=np.exp(-delta[:,None]/(tau*60))*acc
        obs=profile(target,"primary")
        error=a["spin"][:,:,0]-obs[:,:,0]
        origin=dict(site=site,group=group,issue=issue)
        for key,value in forecast.items():
            rows.append(dict(**origin,kind="prelaunch",source="forecast",**measurements(key,error,value,hour)))
        # Later weather is used only here, as a separate mechanism diagnostic.
        z=read(m,True)
        pd.testing.assert_frame_equal(z.loc[past.index],past)
        u=hours(delta,-error).reindex(range(336)).mean(axis=1)
        for field in z.columns:
            q=pd.concat([u,z.loc[u.index,field]],axis=1).dropna()
            corr.append(dict(**origin,feature=field,n=len(q),correlation=q.corr().iloc[0,1]))
        for law,(names,avg,sig,b,_,_) in fits.items():
            Z=(z.loc[u.index,names]-avg)/sig
            mask=Z.notna().all(1)&u.notna()
            if mask.sum()<.8*336:
                parameters.append(dict(**origin,source=law,status="incomplete verification",n=mask.sum()))
                continue
            base=np.where(mask.to_numpy()[hour,None],error,np.nan)
            for key,v in [("spin",0.),("joint",forecast["joint"]),("observed",(Z.to_numpy()@b)[hour])]:
                rows.append(dict(**origin,kind="hindsight",source=law,**measurements(key,base,v,hour)))
    df=pd.DataFrame(rows)
    assert df.site.nunique()==6
    agg=df.groupby(["kind","source","method","group"],as_index=False)[["six","day","first5","all","trend"]].mean()
    for name,values in [("weather",rows),("weather-mean",agg),("coefficients",parameters),("correlation",corr)]:
        pd.DataFrame(values).to_csv(name+".csv",index=False,float_format="%.10g")


if __name__=="__main__":
    run()
