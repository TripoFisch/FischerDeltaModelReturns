"""Test the same astronomical driver on NOAA's 28-day training clock."""
import numpy as np
import pandas as pd
from astronomy import bodies,matrix
from impedance import arrays,fortnight,iso,finite,pair,aggregate,opposed


def predict(meta,t,x,at,ref,extra=False):
    assert t[-1]<at[0] and np.all(np.diff(t)>0)
    n = len(t)
    good = finite(x)
    p = {k:ref[k] for k in ("lunar","agree","hold") if k in ref}
    info = dict(site=meta["id"])
    (m1,m2),(s1,s2),_ = bodies(np.r_[t,at])
    d,q = m1+.46*s1,m2+.46*s2
    A = matrix([m1,m2,s1,s2])
    beta = np.linalg.lstsq(A[:n][good],x[good].mean(1),rcond=None)[0]
    waves = (A[:,1:5]+1j*A[:,5:])*(beta[1:5]-1j*beta[5:])
    daily = waves[:,0]+waves[:,2]
    twice = waves[:,1]+waves[:,3]
    a = daily+twice
    u = beta[0]+a.real
    np.testing.assert_allclose(u,A@beta,atol=1e-12,rtol=0)
    local = np.column_stack([A,matrix([daily*twice,twice*twice])[:,1:]])
    stress = np.column_stack([local,u*abs(u),a.imag*abs(a.imag)])
    for name,D in [("common",matrix([d,q])),("separate",A),
                   ("compound",matrix([m1,m2,s1,s2,d*q,q*q])),
                   ("delayed",local),("local_stress",stress)]:
        b,_,rank,s = np.linalg.lstsq(D[:n][good],x[good],rcond=None)
        assert rank==D.shape[1]
        p[name] = D[n:]@b
        info[name] = s[0]/s[-1]

    def split(y):
        return (y[:,0]-y[:,1])*.5
    use = p["local_stress"]
    mean = use.mean(1)
    base = p["lunar"].mean(1)
    p["old_split"] = pair(mean,split(p["lunar"]))
    p["agree_split"] = pair(mean,split(p["agree"]))
    p["half_split"] = pair(mean,.5*(split(use)+split(p["agree"])))
    p["old_mean"] = pair(base,split(use))
    info["closure"] = max(abs(y-pair(y.mean(1),split(y))).max() for y in p.values())
    info["mean_error"] = max(abs(p[k].mean(1)-mean).max() for k in
                             ("old_split","agree_split","half_split"))
    assert max(info["closure"],info["mean_error"],abs(p["old_mean"].mean(1)-base).max())<1.e-12
    if extra:
        from friction import alternatives
        alternatives(t,x,at,good,p,info,stress,local,a.imag)
    return p,info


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
        a.to_csv("orbit-"+name+".csv",index=False,float_format="%.10g")
    print(summary.query('group=="all"').round(6).to_string(index=False))
    print(pd.DataFrame(assumptions).round(5).to_string(index=False))


if __name__=="__main__":
    run()
