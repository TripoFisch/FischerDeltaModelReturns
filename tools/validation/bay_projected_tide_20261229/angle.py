"""Post-transfer development. All 47 launch windows are now open."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from slack import forecast,source,split,pair,finite,opposed,fortnight,aggregate
from new_data import select
from issue import sealed,samples,stamp


def windows():
    for kind in ("noaa","usgs"):
        for site,month,t,x,at,y,ref,issue,group in source(kind):
            p,_ = forecast(site,t,x,at,ref)
            yield kind,site,month,issue,at,y,p
    select()
    proof = json.loads(Path("predictions.json").read_text())
    from issue import profile
    for m in json.loads(Path("histories.json").read_text()):
        site = m["site"]
        data = samples(m,True)
        at = data[0]
        y = dict(profile(site,data))["primary"]
        y[~finite(y)] = np.nan
        issue = stamp(m["start"])+28*1440
        p = {k:v[at-issue] for k,v in sealed(site,"primary",proof).items()}
        yield "transfer",site,m["issue"][:10],issue,at,y,p


def alternatives(p):
    z = {key:p[key] for key in ("clocks","joint","weighted","hold") if key in p}
    u,v,w = (p[key] for key in ("clocks","joint","weighted"))
    m = v.mean(1)
    for key,b in [("plain",u),("slack",w),("middle",.5*(u+w))]:
        z[key] = pair(m,split(b))
        assert abs(z[key].mean(1)-m).max()<1.e-12
    z["original"] = pair(u.mean(1),split(v))
    assert abs(z["original"].mean(1)-u.mean(1)).max()<1.e-12
    # Project the already sealed linear blend onto its two endpoints.
    d = w-u
    norm = (d*d).sum(1)
    a = np.divide(((v-u)*d).sum(1),norm,out=np.zeros(len(v)),where=norm>1.e-26)
    assert a.min()>=-1.e-6 and a.max()<=1.000001
    a = a.clip(0,1)
    assert abs(v-u-a[:,None]*d).max()<1.e-12
    def speed(q):
        return np.sqrt((q*q).mean(1))
    peak = 0.
    for key,y,radius in [("phase",v,speed(u)),("size",u,speed(v)),
                         ("arc",v,(1-a)*speed(u)+a*speed(w))]:
        cur = speed(y)
        s = np.divide(radius,cur,out=np.zeros_like(cur),where=cur>0)
        z[key] = y*s[:,None]
        peak = max(peak,abs(speed(z[key])**2-np.where(cur>0,radius**2,0)).max())
    for q in z.values():
        np.testing.assert_allclose(q,pair(q.mean(1),split(q)),atol=1e-12,rtol=0)
    assert peak<1.e-12
    return z,peak


def run():
    rows = []
    for kind,site,month,issue,at,y,p in windows():
        fortnight.DAY = 96 if kind=="usgs" else 240
        z,peak = alternatives(p)
        batch = []
        fortnight.evaluate(site,month,at,y,z,[],batch,baseline="clocks")
        for r in batch:
            q = z[r["method"]]
            r.update(dataset=kind,energy_error=peak,
                     signed_hits=int((opposed(y)&opposed(q)&(q[:,0]*y[:,0]>0)).sum()))
            for name,l,h in (("week1",0,7),("week2",7,14),("final",13,14)):
                ig = finite(y)&(at>=issue+l*1440)&(at<issue+h*1440)
                r[name] = np.sqrt(np.mean((q[ig]-y[ig])**2)) if (
                    ig.sum()>=.8*(h-l)*fortnight.DAY) else np.nan
            rows.append(r)
    d = pd.DataFrame(rows)
    a = pd.read_csv("slack-scores.csv")
    b = pd.read_csv("test-scores.csv").query('dataset=="primary"').assign(dataset="transfer")
    prev = pd.concat([a,b])
    keys = ["dataset","site","month","method"]
    cols = ["rmse","week1","week2","final","hits","false","signed_hits","flood_lost","ebb_lost"]
    def controls(t):
        return t[t.method.isin(["clocks","joint","weighted","hold"])].set_index(keys).sort_index()[cols]
    assert controls(d).index.equals(controls(prev).index)
    np.testing.assert_allclose(controls(d),controls(prev),rtol=1e-8,equal_nan=True)
    s = aggregate(d)
    for i,r in s.iterrows():
        a = d[d.dataset==r.dataset].pivot(index=["site","month"],columns="method",values="rmse")
        s.loc[i,"beat_joint"] = int((a[r.method]<a.joint-1.e-10).sum())
        s.loc[i,"loss5_joint"] = int((a[r.method]>1.05*a.joint).sum())
    d.to_csv("angle-scores.csv",index=False,float_format="%.10g")
    s.to_csv("angle-summary.csv",index=False,float_format="%.10g")
    print(s[["dataset","method","error","final","losses5","beat_joint","signed","false","flood","ebb"]].round(6).to_string(index=False))


if __name__=="__main__":
    run()
