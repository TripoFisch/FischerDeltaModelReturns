"""Separate reduced verification support from reduced training support."""
from contextlib import chdir
from pathlib import Path
import os
import numpy as np
import pandas as pd
from observed import finite, layers
from response import opposed
from windows import pair
from lunar import astronomical
from transfer import assemble, SITES
from opposed import forecast
import fortnight

FROZEN = Path(os.environ["RESEARCH"])/"build"/"projections"


def field():
    for site in SITES:
        with chdir(FROZEN):
            t,speed,angle,start = assemble(site)
        y = layers((speed*np.cos(np.radians(angle)))[:,:-1])
        p = t<start+28*1440
        assert finite(y[~p]).all() and len(t[~p])==3360
        yield site,t[p],y[p],t[~p],y[~p]


def samples(n):
    m = np.arange(n)
    for step in (1,2,3,5):
        for offset in range(step):
            yield 6*step,offset,m[offset::step]
    for offset in range(5):
        yield 15,offset,m[np.isin((m-offset)%5,[0,2])]


def history_features(t,u,start=0):
    # Keep exactly an hour or less. Never use a later sample to fill a gap.
    z = np.full((len(t)-start,5),np.nan)
    begin = np.searchsorted(t,t-60)
    for i in range(max(1,start),len(t)):
        if t[i]-t[0]<60:
            continue
        s = slice(begin[i],i+1)
        if not np.isfinite(u[s]).all():
            continue
        a = (u[i]-u[i-1])/(t[i]-t[i-1])
        w = np.exp(-(t[i]-t[s])/30.)
        w /= w.sum()
        z[i-start] = (1.,u[i],a,np.tanh(w@u[s]/.35),a*np.tanh(w@abs(u[s])/.35))
    return z


def predict(t,x,target):
    assert t[-1]<target[0]
    tidal,_ = astronomical(t,x,target,("N2","Q1"),False)
    v = tidal.mean(1)
    u = x.mean(1)
    past = history_features(t,u)
    # Only the last hour is needed to initialize the forecast history.
    z = history_features(np.r_[t,target],np.r_[np.where(np.isfinite(u),u,v[0]),v],len(t))
    ok = finite(past)
    out = {"lunar":tidal}
    for k,n in [("linear",3),("memory",5)]:
        b,_,rank,_ = np.linalg.lstsq(past[ok,:n],.5*(x[ok,0]-x[ok,1]),rcond=None)
        assert rank==n
        out[k] = pair(v,z[:,:n]@b)
        assert np.isfinite(out[k]).all() and abs(out[k].mean(1)-v).max()<1e-12
    return out


def screening(site,at,obs,initial):
    present = opposed(obs)
    boundaries = np.flatnonzero(np.diff(np.r_[False,present,False].astype(int)))
    events = boundaries.reshape(-1,2)
    assert int(np.diff(events,axis=1).sum())==present.sum()
    rows = []
    for step,phase,ix in samples(len(at)):
        counts = {}
        kept = np.zeros(len(at),bool)
        kept[ix] = True
        for label,minimum,maximum in [("single",1,1),("short",2,4),("long",5,len(at))]:
            subset = [(a,b) for a,b in events if minimum<=b-a<=maximum]
            counts[label] = len(subset)
            counts[label+"_miss"] = sum(not kept[a:b].any() for a,b in subset)
        settled = present[ix]
        for k,arr in initial.items():
            pred = opposed(arr[ix])
            row = dict(site=site, minutes=step, phase=phase, method=k, n=len(ix),
                       positive=int(settled.sum()), hits=int((pred&settled).sum()),
                       false=int((pred&~settled).sum()), events=len(events),
                       skipped=sum(not kept[a:b].any() for a,b in events),**counts)
            row["hits_hour"] = row["hits"]/336.
            row["false_hour"] = row["false"]/336.
            row["hit_share"] = row["hits"]/row["n"]
            row["false_share"] = row["false"]/row["n"]
            if step!=15:
                records = []
                fortnight.DAY = 1440//step
                fortnight.evaluate(site,phase,at[ix],obs[ix],{k:arr[ix]},[],records,baseline=k)
                row.update({key:val for key,val in records[0].items()
                            if key.startswith(("flood","ebb")) and "joint" not in key})
            rows.append(row)
    return rows


def run():
    thin,learn,checks = [],[],[]
    previous = pd.read_csv(FROZEN/"noaa-issues.csv").set_index(["site","method"])
    for site,t,x,at,obs in field():
        ordinary = forecast(t,x,at)
        initial = {k:ordinary[k] for k in ("lunar","memory")}
        thin += screening(site,at,obs,initial)
        fortnight.DAY = 240
        for step,phase,ix in samples(len(t)):
            p = predict(t[ix],x[ix],at)
            if step==6:
                for k in initial:
                    e = abs(initial[k]-p[k]).max()
                    assert e < 1e-10, (site,k,e)
                    checks.append(dict(site=site,method=k,max_error=e))
            batch = []
            fortnight.evaluate(site,phase,at,obs,p,[],batch,baseline="lunar")
            for item in batch:
                k = item["method"]
                if step==6 and k in initial:
                    for measure in ("hits","false","misses","rmse","flood_lost","ebb_lost"):
                        np.testing.assert_allclose(previous.loc[(site,k),measure],item[measure],rtol=1e-8)
                item.update(phase=phase,minutes=step,samples_in=int(finite(x[ix]).sum()))
                del item["month"]
                learn.append(item)
    for name,rows in [("training",learn),("verification",thin),("check",checks)]:
        frame = pd.DataFrame(rows)
        frame.to_csv(name+".csv",index=False,float_format="%.10g")
        if name=="check":
            continue
        keys = ["minutes","site","method"]
        metrics = (["hits","false","rmse","final","flood_lost","ebb_lost","flood_penalty","ebb_penalty"]
                   if name=="training" else ["skipped","single_miss","short_miss","long_miss","hits","false","hit_share","false_share"])
        g = frame.groupby(keys)[metrics]
        a = g.agg(["mean","min","max"])
        a.columns = ["_".join(v) for v in a.columns]
        a.to_csv(name+"-range.csv",float_format="%.10g")
        print(name)
        print(g.mean().groupby(["minutes","method"]).mean().round(5).to_string())


if __name__=="__main__":
    run()
