"""Forecast tidal shear using a time or travel-distance response to drag."""
import numpy as np
import pandas as pd
import fortnight
from cadence import FROZEN, field
from observed import finite
from windows import pair
from opposed import forecast
from lunar import astronomical


def kernel(t,u,scale):
    # Signed stress on two time clocks, a distance clock and a hybrid.
    # Last two components split the distance response by current direction.
    tau = np.full((len(t),6),np.nan)
    sums = np.zeros_like(tau)
    z = np.zeros(6)
    travel = np.zeros(6)
    for i in range(1,len(t)):
        if not np.isfinite(u[i]+u[i-1]):
            z.fill(0)
            travel.fill(0)
            continue
        q = u[i]
        r = abs(q)/scale
        h = (t[i]-t[i-1])/60*np.array([2.,.5,r,.5*(1+r),r,r])
        force = q*abs(q)*np.array([1.,1.,1.,1.,q>0,q<0])
        # Exact relaxation under a constant driver for this interval.
        z += (-np.expm1(-h))*(force-z)
        travel += h
        tau[i] = z
        sums[i] = travel
    return tau,sums


def check():
    t = np.arange(0,121,6)
    u = np.ones(len(t))
    z,a = kernel(t,u,1.)
    np.testing.assert_allclose(z[-1],-np.expm1(-np.array([4.,1.,2.,2.,2.,0.])))
    u[-10:] = 0
    z,a = kernel(t,u,1.)
    assert z[-1,2]==z[-11,2] and z[-1,0]<z[-1,3]<z[-1,2]
    u[-5:] = -1
    z,a = kernel(t,u,1.)
    np.testing.assert_allclose(z[1:,4]+z[1:,5],z[1:,2],atol=1e-14)
    u[-2] = np.nan
    z,a = kernel(t,u,1.)
    assert np.isnan(z[-1]).all() and (a[-1]==0).all()


def project(t,x,target,stats):
    assert t[-1]<target[0]
    ref = forecast(t,x,target)
    p = {k:ref[k] for k in ("lunar","memory")}
    mean = ref["lunar"].mean(1)
    v = x.mean(1)
    label = .5*(x[:,0]-x[:,1])
    scale = np.sqrt(np.nanmean(v**2))
    assert np.isfinite(scale) and scale>0
    history,age = kernel(t,v,scale)
    # Initialize from observed means where available. Fill gaps with the
    # fitted historical tidal mean only on this initialization path.
    fill,_ = astronomical(t,x,t,("N2","Q1"),False)
    pre = np.where(np.isfinite(v),v,fill.mean(1))
    path,_ = kernel(np.r_[t,target],np.r_[pre,mean],scale)
    for k,cols in [("half",[0]),("two",[1]),("both",[0,1]),("distance",[2]),
                   ("blend",[3]),("direction",[4,5])]:
        design = np.column_stack([np.ones(len(v)),v,history[:,cols]])
        forward = np.column_stack([np.ones(len(mean)),mean,path[len(t):,cols]])
        ok = (age[:,cols].min(1)>=3-1e-10) & finite(design) & np.isfinite(label)
        assert ok.sum()>=100
        c,_,rank,_ = np.linalg.lstsq(design[ok],label[ok],rcond=None)
        assert rank==len(c)
        p[k] = pair(mean,forward@c)
        stats.append(dict(method=k,scale=scale,meters=scale*3600,fit=int(ok.sum()),
                          offset=c[0],speed=c[1],first=c[2],extra=c[3] if len(c)>3 else np.nan))
    err = max(abs(a.mean(1)-mean).max() for a in p.values())
    assert err<1e-12 and all(finite(a).all() for a in p.values())
    for row in stats:
        row.update(mean_residual=err)
    if finite(x[-1:]).all():
        p["hold"] = np.broadcast_to(x[-1],(len(target),2))
    return p


def run(name,it):
    runs,days,params = [],[],[]
    for site,month,t,x,target,obs in it:
        fits = []
        p = project(t,x,target,fits)
        params.extend(dict(site=site,month=month,**s) for s in fits)
        fortnight.evaluate(site,month,target,obs,p,days,runs,baseline="lunar")
    a = pd.DataFrame(runs)
    old = pd.read_csv(FROZEN/(name+"-issues.csv"))
    keys = ["site","method"]+([] if name=="noaa" else ["month"])
    for k in ("lunar","memory"):
        cols = ["rmse","hits","false","misses","flood_lost","ebb_lost"]
        left = a[a.method==k].set_index(keys).sort_index()[cols]
        right = old[old.method==k].set_index(keys).sort_index()[cols]
        assert left.index.equals(right.index)
        np.testing.assert_allclose(left,right,rtol=1e-8)
    assert len(left)==(27 if name=="usgs" else 4)
    summary = fortnight.summarize(runs,"lunar")
    if name=="noaa":
        summary = summary.drop(columns=["lo","hi"])
    for what,frame in [("days",pd.DataFrame(days)),("scores",a),
                       ("params",pd.DataFrame(params)),("summary",summary)]:
        frame.to_csv("drag-"+name+"-"+what+".csv",index=False,float_format="%.10g")
    print(name,summary.drop(columns=["week1","week2","n","months","median_change",
                                      "flood_n","ebb_n"]).round(6).to_string(index=False))


if __name__=="__main__":
    check()
    fortnight.DAY = 96
    run("usgs",fortnight.forecast_windows([]))
    fortnight.DAY = 240
    run("noaa",((site,str(np.datetime64(int(at[0]),"m"))[:7],t,x,at,obs)
                 for site,t,x,at,obs in field()))
