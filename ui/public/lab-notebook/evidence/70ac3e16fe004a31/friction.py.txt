"""Separate the contributions of the astronomical clock and the friction basis."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from impedance import arrays,fortnight,iso,finite,aggregate,opposed,matrix,RATES,project
from orbit import predict as original
from astronomy import matrix as bands


def alternatives(t,x,at,good,p,info,stress,local,quad):
    n = len(t)
    H = matrix(np.r_[t,at]-t[0])
    assert abs(2*np.pi/(RATES[4]*60)-6.2103005)<1.e-5
    old = np.linalg.lstsq(H[:n][good],x[good].mean(1),rcond=None)[0]
    waves = (H[:,1:8]+1j*H[:,8:])*(old[1:8]-1j*old[8:])
    daily = waves[:,[2,3,6]].sum(1)
    twice = waves[:,[0,1,5]].sum(1)
    u = H@old
    np.testing.assert_allclose(u[n:],p["lunar"].mean(1),atol=1.e-10,rtol=0)
    w = waves.sum(1).imag
    force = np.column_stack([u*abs(u),w*abs(w)])
    prods = bands([daily*twice,twice**2])[:,1:]
    prior = np.linalg.lstsq(stress[:n][good],x[good].mean(1),rcond=None)[0]
    fit = stress@prior
    error = np.sqrt(np.mean((fit[:n][good]-x[good].mean(1))**2))
    shear = np.sqrt(np.mean(((x[good,0]-x[good,1])*.5)**2))
    info.update(error=error,shear=shear)
    for key,D,scale in [
        ("old_drag",np.column_stack([H,force]),None),
        ("old_local",np.column_stack([H,prods,force]),None),
        ("refit",np.column_stack([local,fit*abs(fit),quad*abs(quad)]),None),
        ("weight_error",stress,error),("weight_shear",stress,shear)
    ]:
        weight = np.ones(good.sum()) if scale is None else 1./np.hypot(fit[:n][good],scale)
        beta,_,rank,s = np.linalg.lstsq(D[:n][good]*weight[:,None],x[good]*weight[:,None],rcond=None)
        assert rank==D.shape[1]
        info[key] = s[0]/s[-1]
        p[key] = D[n:]@beta
    p["clocks"] = .5*(p["old_local"]+p["local_stress"])
    for y in p.values():
        np.testing.assert_allclose(y[:,0],y.mean(1)+.5*(y[:,0]-y[:,1]),atol=1.e-12,rtol=0)


def predict(meta,t,x,at,ref):
    return original(meta,t,x,at,ref,True)


def run():
    fortnight.DAY = 240
    rows,assumptions = [],[]
    for group,meta,t,x,at,y,ref,issue in arrays():
        site = meta["id"]
        p,a = predict(meta,t,x,at,ref)
        assumptions.append(a)
        chunk = []
        fortnight.evaluate(site,iso(issue)[:10],at,y,p,[],chunk,baseline="lunar")
        for row in chunk:
            pred = p[row["method"]]
            row.update(case="primary",group=group,
                       signed_hits=int((opposed(pred)&opposed(y)&(pred[:,0]*y[:,0]>0)).sum()))
            for key,lo,hi in [("week1",0,7),("week2",7,14),("final",13,14)]:
                keep = (at>=issue+1440*lo)&(at<issue+1440*hi)&finite(y)
                assert keep.sum()>=.8*(hi-lo)*240
                row[key] = np.sqrt(np.mean((pred[keep]-y[keep])**2))
            rows.append(row)
    assert len(assumptions)==14
    f = pd.DataFrame(rows)
    summary = aggregate(f)
    for name,a in [("stations",pd.DataFrame(assumptions)),("scores",f),("summary",summary)]:
        a.to_csv("friction-"+name+".csv",index=False,float_format="%.10g")
    print(summary.query('group=="all"').round(6).to_string(index=False))
    print(pd.DataFrame(assumptions).round(5).to_string(index=False))



def seasons():
    fortnight.DAY = 96
    rows,details = [],[]
    for site,month,t,x,at,y in fortnight.forecast_windows([]):
        p,a = predict({"id":site},t,x,at,project(t,x,at,[]))
        a.update(month=month)
        details.append(a)
        chunk = []
        fortnight.evaluate(site,month,at,y,p,[],chunk,baseline="lunar")
        for row in chunk:
            pred = p[row["method"]]
            row["signed_hits"] = int((opposed(pred)&opposed(y)&(pred[:,0]*y[:,0]>0)).sum())
            rows.append(row)
    data = pd.DataFrame(rows)
    old = pd.read_csv(Path("../current-transfer/return-usgs-scores.csv"))
    for key in ("lunar","agree","hold"):
        ix = ["site","month"]
        cols = ["rmse","final","week1","week2","hits","misses","false","ebb_lost","flood_lost"]
        left = data[data.method==key].set_index(ix).sort_index()[cols]
        right = old[old.method==key].set_index(ix).sort_index()[cols]
        assert left.index.equals(right.index)
        np.testing.assert_allclose(left,right,rtol=1.e-8,equal_nan=True)
    for name,frame in [("scores",data),("stations",pd.DataFrame(details)),
                       ("summary",fortnight.summarize(rows,"lunar"))]:
        frame.to_csv("seasons-"+name+".csv",index=False,float_format="%.10g")


if __name__=="__main__":
    (seasons if sys.argv[1]=="usgs" else run)()
