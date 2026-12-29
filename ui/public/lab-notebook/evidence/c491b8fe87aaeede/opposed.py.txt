"""Forecast a common velocity with five different shear hypotheses."""

import numpy as np
import pandas as pd
from observed import layers, finite
from windows import pair
from outlook import OMEGA
from lunar import memory, astronomical
import fortnight
from transfer import assemble, SITES


def forecast(t,x,target):
    assert t[-1] < target[0]
    base, _ = astronomical(t,x,target,("N2","Q1"),False)
    u = base.mean(1)
    shears = {"lunar": .5*(base[:,0]-base[:,1])}
    v = x.mean(1)
    d = .5*(x[:,0]-x[:,1])
    z = np.column_stack([np.ones(len(v)-1),v[1:],np.diff(v)/np.diff(t)])
    ok = finite(z)
    beta = np.linalg.lstsq(z[ok],d[1:][ok],rcond=None)[0]
    first = v[-1] if np.isfinite(v[-1]) else u[0]
    a = np.diff(np.r_[first,u])/np.diff(np.r_[t[-1],target])
    shears["velocity"] = beta[0]+beta[1]*u+beta[2]*a
    m = memory(t,x,target,u)
    shears["memory"] = .5*(m[:,0]-m[:,1])

    def design(at):
        w = (at-t[0])[:,None]*OMEGA[:4]
        return np.column_stack([np.ones(len(at)),np.cos(w),np.sin(w)])

    ok = np.isfinite(d)
    shears["major"] = design(target)@np.linalg.lstsq(design(t[ok]),d[ok],rcond=None)[0]
    stack = np.stack(list(shears.values()))
    shears["common"] = np.maximum(stack.min(0),0.)+np.minimum(stack.max(0),0.)
    fields = {k:pair(u,s) for k,s in shears.items()}
    for p in fields.values():
        assert np.isfinite(p).all() and abs(p.mean(1)-u).max() < 1e-12
    return fields


def save(name,runs,days,earlier):
    a = pd.DataFrame(runs)
    ref = pd.read_csv(earlier).query('method=="lunar28"')
    if "stress" in ref:
        ref = ref.query('stress=="primary"')
    np.testing.assert_allclose(a[a.method=="lunar"].rmse,ref.rmse,rtol=1e-8)
    summary = fortnight.summarize(runs,"lunar")
    for what,frame in (("daily",pd.DataFrame(days)),("issues",a),("summary",summary)):
        frame.to_csv(name+"-"+what+".csv",index=False,float_format="%.10g")
    print(name,summary.drop(columns=["lo","hi","week1","week2"]).round(4).to_string(index=False))


if __name__ == "__main__":
    fortnight.DAY=96
    runs,days,audit = [],[],[]
    for site,month,t,x,target,obs in fortnight.forecast_windows(audit):
        p = forecast(t,x,target)
        fortnight.evaluate(site,month,target,obs,p,days,runs,baseline="lunar")
    save("usgs",runs,days,"issues.csv")
    runs,days = [],[]
    fortnight.DAY=240
    for site in SITES:
        t,speed,angle,start = assemble(site)
        x = layers((speed*np.cos(np.radians(angle)))[:,:-1])
        early = t < start+28*1440
        p = forecast(t[early],x[early],t[~early])
        fortnight.evaluate(site,"single",t[~early],x[~early],p,days,runs,baseline="lunar")
    save("noaa",runs,days,"transfer-scores.csv")
