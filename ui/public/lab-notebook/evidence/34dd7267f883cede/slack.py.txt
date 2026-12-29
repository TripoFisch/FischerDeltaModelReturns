"""Reproduce the prelaunch clocks, then compare fixed and slack-dependent combinations."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from astronomy import matrix as bands,bodies
from impedance import arrays,fortnight,iso,finite,pair,opposed,matrix,project
from friction import predict as earlier


ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent/"wake-transport"
CONTROLS = ("lunar","agree","hold","clocks","weight_error","weight_shear")


def source(kind):
    if kind=="noaa":
        for group,meta,t,x,at,y,ref,issue in arrays():
            yield meta["id"],iso(issue)[:10],t,x,at,y,ref,issue,group
    else:
        for site,month,t,x,at,y in fortnight.forecast_windows([]):
            yield site,month,t,x,at,y,project(t,x,at,[]),at[0],"seasonal"


def split(y):
    return (y[:,0]-y[:,1])*.5


def designs(t,x,at):
    assert t.max()<at.min() and np.all(np.diff(t)>0)
    valid = finite(x)
    n = len(t)
    def solve(A):
        beta,_,rank,_ = np.linalg.lstsq(A[:n][valid],x[valid].mean(1),rcond=None)
        assert rank==A.shape[1]
        return beta
    (m1,m2),(s1,s2),_ = bodies(np.r_[t,at])
    for k,A in [("solar",bands([m1,m2,s1,s2])),("seven",matrix(np.r_[t,at]-t[0]))]:
        m = A.shape[1]//2
        b = solve(A)
        waves = (A[:,1:1+m]+1j*A[:,1+m:])*(b[1:1+m]-1j*b[1+m:])
        daily,twice = ([0,2],[1,3]) if m==4 else ([2,3,6],[0,1,5])
        d = waves[:,daily].sum(1)
        q = waves[:,twice].sum(1)
        u = A@b
        w = waves.sum(1).imag
        D = np.column_stack([A,bands([d*q,q*q])[:,1:],u*abs(u),w*abs(w)])
        yield k,D


def fit(A,n,x,weight=None):
    good = finite(x)
    w = np.ones((len(x),1)) if weight is None else weight[:,None]
    X,Y = (A[:n]*w)[good],(x*w)[good]
    b,_,rank,s = np.linalg.lstsq(X,Y,rcond=None)
    assert rank==X.shape[1] and s[0]/s[-1]<1.e8
    return A@b


def blend(u,scale):
    assert np.isfinite(scale) and scale>0
    return scale**2/(u*u+scale**2)


def forecast(site,t,x,at,ref,ext=None):
    old,settings = earlier({"id":site},t,x,at,ref)
    p = {k:old[k] for k in CONTROLS if k in old}
    dual = old["clocks"]
    u,b = dual.mean(1),split(dual)
    check = {}
    def save(key,m,s):
        pred = pair(m,s)
        check[key] = max(abs(pred.mean(1)-m).max(),abs(split(pred)-s).max())
        p[key] = pred
    for suffix in ("error","shear"):
        wt = blend(u,settings[suffix])
        w = p["weight_"+suffix]
        mean = u+wt*(w.mean(1)-u)
        contrast = b+wt*(split(w)-b)
        save("mean_"+suffix,mean,b)
        save("split_"+suffix,u,contrast)
        save("both_"+suffix,mean,contrast)
    good = finite(x)
    n = len(t)
    data = {}
    for name,A in designs(t,x,at):
        a = fit(A,n,x)
        mean = a.mean(1)
        s = np.sqrt(np.mean(((a[:n]-x)[good].mean(1))**2))
        w = fit(A,n,x,1./np.hypot(mean[:n],s))
        target = a[n:]
        key = "local_stress" if name=="solar" else "old_local"
        np.testing.assert_allclose(target,old[key],atol=1.e-11,rtol=0)
        if name=="solar":
            np.testing.assert_allclose(w[n:],old["weight_error"],atol=1.e-11,rtol=0)
        data[name] = (A,a,w,s)
    merged = .5*sum(z[2] for z in data.values())
    unweighted = .5*sum(z[1] for z in data.values())
    scale = np.sqrt(np.mean(((unweighted[:n]-x)[good].mean(1))**2))
    for name,full in [
        ("weighted",merged),
        ("own",.5*sum(a+blend(a.mean(1),s)[:,None]*(w-a) for A,a,w,s in data.values())),
        ("joint",unweighted+blend(unweighted.mean(1),scale)[:,None]*(merged-unweighted)),
    ]:
        y = full[n:]
        save(name,y.mean(1),split(y))
    if ext:
        p = ext(p,data,x,t,at,save)
    assert max(check.values())<1.e-12 and all(np.isfinite(y).all() for y in p.values())
    return p,dict(scale=scale,solar=data["solar"][3],seven=data["seven"][3],
                  shear=settings["shear"],closure=max(check.values()))


def sensitivity(at,y,p,minutes,cut):
    def code(v):
        hit = (v.min(1)<=-cut)&(v.max(1)>=cut)
        return np.where(hit,np.sign(v[:,0]),0)
    actual = code(y)
    pred = code(p)
    ok = finite(y)
    cont = (actual[:-1]==actual[1:])&(np.diff(at)==minutes)
    sustained = (np.r_[cont,False]|np.r_[False,cont])&(actual!=0)
    signed = (actual!=0)&(actual==pred)
    false = (actual==0)&ok&(pred!=0)
    return dict(cut=cut,actual=int((actual!=0).sum()),signed=int(signed.sum()),
                sustained=int(sustained.sum()),kept=int((signed&sustained).sum()),
                isolated=int(((actual!=0)&~sustained).sum()),false=int(false.sum()))


def aggregate(df):
    rows = []
    for (group,key),g in df.groupby(["dataset","method"]):
        ix = ["site","month"]
        ref = df[(df.dataset==group)&(df.method=="clocks")].set_index(ix).loc[g.set_index(ix).index]
        hold = df[(df.dataset==group)&(df.method=="hold")].set_index(ix).reindex(g.set_index(ix).index)
        assert np.array_equal(g.samples,ref.samples)
        change = g.rmse.values/ref.rmse.values-1
        a = dict(dataset=group,method=key,n=len(g),error=g.rmse.mean(),final=g.final.mean(),
                 wins=int((change< -1.e-9).sum()),losses5=int((change>.05).sum()),
                 largest_pct=100*change.max(),obs=(g.hits+g.misses).sum(),hits=g.hits.sum(),
                 signed=g.signed_hits.sum(),false=g.false.sum(),samples=g.samples.sum(),
                 held=int((g.rmse.values<hold.rmse.values).sum()),matched=hold.rmse.count())
        for k in ("flood","ebb"):
            a[k] = np.average(g[k+"_penalty"].fillna(0),weights=g[k+"_n"])
            a[k+"_lost"] = g[k+"_lost"].sum()
        rows.append(a)
    return pd.DataFrame(rows)


def run(label,ext=None):
    scores,inputs,tests = [],[],[]
    for kind,minutes,file in [("noaa",6,"friction"),("usgs",15,"seasons")]:
        fortnight.DAY = 1440//minutes
        for site,month,t,x,at,y,ref,issue,group in source(kind):
            pred,a = forecast(site,t,x,at,ref,ext)
            common = dict(site=site,month=month,dataset=kind)
            inputs.append(dict(**common,**a))
            batch = []
            fortnight.evaluate(site,month,at,y,pred,[],batch,baseline="clocks")
            for r in batch:
                key = r["method"]
                p = pred[key]
                r.update(dataset=kind,group=group,signed_hits=int(
                         (opposed(p)&opposed(y)&(p[:,0]*y[:,0]>0)).sum()))
                for k,lo,hi in [("week1",0,7),("week2",7,14),("final",13,14)]:
                    valid = (at>=issue+1440*lo)&(at<issue+1440*hi)&finite(y)
                    r[k] = (np.sqrt(np.mean((p[valid]-y[valid])**2)) if
                            valid.sum()>=.8*(hi-lo)*fortnight.DAY else np.nan)
                scores.append(r)
                for cut in (.01,.02,.04):
                    a = sensitivity(at,y,p,minutes,cut)
                    if cut==.02:
                        assert a["signed"]==r["signed_hits"] and a["false"]==r["false"]
                    tests.append(dict(**common,method=key,**a))
        d = pd.DataFrame(scores)
        old = pd.read_csv(OLD/(file+"-scores.csv"))
        keys = ["site","month","method"]
        cols = ["rmse","samples","final","week1","week2","hits","false","signed_hits",
                "misses","flood_penalty","ebb_penalty","flood_lost","ebb_lost"]
        a = d[(d.dataset==kind)&d.method.isin(CONTROLS)].set_index(keys)[cols].sort_index()
        b = old[old.method.isin(CONTROLS)].set_index(keys)[cols].sort_index()
        assert a.index.equals(b.index)
        np.testing.assert_allclose(a,b,rtol=1.e-8,equal_nan=True)
    assert len(inputs)==41
    s = aggregate(d)
    view = ["dataset","method","error","final","wins","losses5","signed","false","flood","ebb"]
    print(s[view].round(6).to_string(index=False))
    for k,f in [("scores",d),("stations",pd.DataFrame(inputs)),
                ("sensitivity",pd.DataFrame(tests)),("summary",s)]:
        f.to_csv(ROOT/(label+"-"+k+".csv"),index=False,float_format="%.10g")


if __name__=="__main__":
    run("slack")
