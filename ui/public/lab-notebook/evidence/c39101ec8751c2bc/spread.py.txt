"""Check the sensitivity of a shear correction to disagreement among earlier tides."""
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from cadence import field, FROZEN
from drag import kernel
from lunar import astronomical
from windows import pair
from observed import finite
import fortnight


def tide(t,x,at):
    return astronomical(t,x,at,("N2","Q1"),False)[0]


def project(t,x,target,audit):
    assert t[-1]<target[0]
    clock = np.r_[t,target]
    n = len(t)
    ok = finite(x)
    fit = tide(t,x,clock)
    v = fit.mean(1)
    base = fit[n:]
    shear = .5*(base[:,0]-base[:,1])
    r = x-fit[:n]
    remaining = .5*(r[:,0]-r[:,1])
    p = {"lunar":base}
    scale = np.sqrt(np.nanmean(x.mean(1)**2))
    history,age = kernel(clock,v,scale)
    # Unsplit distance is the exact sum of the two directional columns.
    np.testing.assert_allclose(history[1:,2],history[1:,4]+history[1:,5],atol=1.e-12)
    for k,cols in [("time",[0,1])]:
        keep = ok & (age[:n,cols].min(1)>=3-1e-10)
        a = history[:,cols]
        delta = a-tide(t[keep],a[:n][keep],clock)
        residual = delta[:n][keep]
        err = abs(tide(t[keep],residual,t)).max()
        assert err<1.e-11
        co,_,rank,_ = np.linalg.lstsq(residual,remaining[keep],rcond=None)
        assert rank==len(cols)
        change = delta[n:]@co
        p[k] = pair(v[n:],shear+change)
        audit.append(dict(method=k,count=int(keep.sum()),orthogonal_error=err,
                          peak=abs(change).max()))
    # Evaluate the harmonic model at actual lagged times, even on a shifted clock.
    series = np.column_stack([tide(t,x,clock-lag*60).mean(1) for lag in range(4)])
    for hours in (3,):
        ix = np.flatnonzero(ok & (t>=t[0]+60*hours))
        assert t[ix].max()<target[0] and t[ix].min()-60*hours>=t[0]
        tree = cKDTree(series[ix,:hours+1])
        for percent in (1,):
            k = "path%d_%d"%(hours,percent)
            neighbors = int(np.ceil(len(ix)*percent/100))
            dist,j = tree.query(series[n:,:hours+1],k=neighbors,workers=1)
            change = remaining[ix[j]].mean(1)
            p[k] = pair(v[n:],shear+change)
            audit.append(dict(method=k,count=len(ix),neighbors=neighbors,peak=abs(change).max(),
                              typical=np.median(dist[:,-1]),worst=dist[:,-1].max()))
    rr = remaining[ix[j]]
    quartile = np.percentile(rr,[25,50,75],axis=1)
    spread = quartile[2]-quartile[0]
    median = shear+quartile[1]
    candidate = shear+change
    stress = .5*(p["time"][:,0]-p["time"][:,1])
    agreed = np.where(median*stress>0,np.sign(median)*np.minimum(abs(median),abs(stress)),0.)
    groups = np.floor((t[ix[j]]-t[0])/(12.4206*60)).astype(int)
    # The tree returns nearest matches first. Only the first in each
    # nonoverlapping tidal interval contributes to the cycle estimate.
    reps = [np.unique(g,return_index=True)[1] for g in groups]
    means = np.array([a[idx].mean() for idx,a in zip(reps,rr)])
    for key,z in [("median",median),("cycle",shear+means),("agree",agreed),
                  ("quarter",np.sign(candidate)*np.maximum(abs(candidate)-.25*spread,0)),
                  ("half",np.sign(candidate)*np.maximum(abs(candidate)-.50*spread,0))]:
        p[key] = pair(v[n:],z)
    audit.append(dict(method="dispersion",typical_spread=np.median(spread),
                      cycles_min=min(map(len,reps)),cycles_mean=np.mean(list(map(len,reps)))))
    err = max(abs(a.mean(1)-v[n:]).max() for a in p.values())
    assert err<1e-12 and all(finite(a).all() for a in p.values())
    for row in audit:
        row.update(mean_residual=err)
    if ok[-1]:
        p["hold"] = np.broadcast_to(x[-1],base.shape)
    return p


def run(name,it):
    runs,days,rows = [],[],[]
    for site,month,t,x,target,obs in it:
        audit = []
        p = project(t,x,target,audit)
        rows.extend(dict(site=site,month=month,**r) for r in audit)
        fortnight.evaluate(site,month,target,obs,p,days,runs,baseline="lunar")
    a = pd.DataFrame(runs)
    old = pd.read_csv(FROZEN/(name+"-issues.csv"))
    keys = ["site"]+([] if name=="noaa" else ["month"])
    metrics = ["rmse","hits","false","misses","flood_lost","ebb_lost"]
    left = a[a.method=="lunar"].set_index(keys).sort_index()[metrics]
    right = old[old.method=="lunar"].set_index(keys).sort_index()[metrics]
    assert left.index.equals(right.index) and len(left)==(27 if name=="usgs" else 4)
    np.testing.assert_allclose(left,right,rtol=1e-8)
    earlier = pd.read_csv("extra-"+name+"-scores.csv")
    for law in ("path3_1","time"):
        left = a[a.method==law].set_index(keys).sort_index()[metrics]
        right = earlier[earlier.method==law].set_index(keys).sort_index()[metrics]
        assert left.index.equals(right.index)
        np.testing.assert_allclose(left,right,rtol=1e-8)
    summary = fortnight.summarize(runs,"lunar")
    if name=="noaa":
        summary = summary.drop(columns=["lo","hi"])
    for what,frame in [("days",pd.DataFrame(days)),("scores",a),
                       ("audit",pd.DataFrame(rows)),("summary",summary)]:
        frame.to_csv("spread-"+name+"-"+what+".csv",index=False,float_format="%.10g")
    print(name,summary.drop(columns=["week1","week2","n","months","median_change",
                                      "flood_n","ebb_n"]).round(6).to_string(index=False))


if __name__=="__main__":
    fortnight.DAY = 96
    run("usgs",fortnight.forecast_windows([]))
    fortnight.DAY = 240
    run("noaa",((s,str(np.datetime64(int(at[0]),"m"))[:7],t,x,at,obs)
                 for s,t,x,at,obs in field()))
