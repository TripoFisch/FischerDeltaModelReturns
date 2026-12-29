"""Can the island pressure response describe the observed field layers?"""
from contextlib import chdir
import json
from pathlib import Path
import os
import numpy as np
import pandas as pd
from cadence import field
from observed import finite
from observation import stamp,iso,checked,load
from outlook import OMEGA
from lunar import COMPONENTS
from windows import pair
from spread import project
from issue import samples,profile,sealed
from download import checked as read
from response import opposed
from verify_profiles import aggregate
import fortnight


ROOT = Path(os.environ["RESEARCH"])/"build"
RATES = np.r_[OMEGA,[COMPONENTS[k]*np.pi/10800 for k in ("N2","Q1")]]


def arrays():
    for site,t,x,at,y in field():
        checked(site+".json")
        meta = load(site+".json")["stations"][0]
        ref = project(t,x,at,[])
        yield "older",meta,t,x,at,y,ref,at[0]//1440*1440
    with chdir(ROOT/"current-transfer"):
        proof = json.loads(Path("predictions.json").read_text())
        names = set(pd.read_csv("velocity.csv").query('case=="primary"').site)
        for m in json.loads(Path("instrument.json").read_text()):
            site = m["site"]
            if site not in names:
                continue
            a,b = samples(m,False),samples(m,True)
            x = dict(profile(site,a))["primary"]
            y = dict(profile(site,b))["primary"]
            issue = stamp(m["start"])+28*1440
            ref = {k:v[b[0]-issue] for k,v in sealed(site,"primary",proof).items()}
            meta = read(site+".json")["stations"][0]
            yield "recent",meta,a[0],x,b[0],y,ref,issue


def matrix(at):
    a = at[:,None]*RATES
    return np.column_stack([np.ones(len(at)),np.cos(a),np.sin(a)])


def predict(meta,t,x,at,ref):
    assert t[-1]<at[0] and np.all(np.diff(t)>0)
    d = meta["deployments"]
    h = float(d["measured_depth"])
    z = h-np.array([b["depth"] for b in meta["bins"]["bins"][:-1]])
    offset = z[0]-d["height_from_bottom"]-meta["center_bin_1_dist"]
    assert d["units"]=="meters" and z[0]>0 and z[-1]<h and np.all(np.diff(z)>0)
    assert abs(offset)<=.05,(meta["id"],offset)
    old = finite(x)
    X = matrix(t[old]-t[0])
    Y = matrix(at-t[0])
    u = x[old].mean(1)
    s = (x[old,0]-x[old,1])*.5
    coef,_,rank,_ = np.linalg.lstsq(X,np.column_stack([u,s]),rcond=None)
    assert rank==15
    speed = np.sqrt(np.mean(u*u))
    cd = 9.81/50**2
    visc = .4*h*np.sqrt(cd)*speed/6.
    raw = Y@coef
    p = {k:ref[k] for k in ("lunar","agree","hold")}
    np.testing.assert_allclose(pair(raw[:,0],raw[:,1]),p["lunar"],atol=1.e-10,rtol=0)
    n = len(z)
    weight = np.clip(n/2.-np.arange(n),0,1)/(n/2.)
    amplitude = coef[1:8,0]-1j*coef[8:,0]

    def harmonic(factor,slip):
        nu = visc*factor
        k = np.sqrt(1j*RATES/60./nu)
        slip_length = nu/(2*cd*speed) if slip else 0.
        denom = np.cosh(k*h)+slip_length*k*np.sinh(k*h)
        assert abs(1-np.cosh(k*h)/denom-slip_length*k*np.sinh(k*h)/denom).max()<1.e-12
        f = 1-np.cosh(k[:,None]*(h-z))/denom[:,None]
        a = f/f.mean(1)[:,None]
        assert abs(a.mean(1)-1).max()<1.e-12
        contrast = (a@weight-1)*amplitude
        return np.r_[coef[0,1],contrast.real,-contrast.imag]

    options = [(np.mean((X@c-s)**2),factor,c) for factor in 2.**np.arange(-3,4)
               for c in [harmonic(factor,False)]]
    _,factor,best = min(options,key=lambda q:q[0])
    physical = harmonic(1.,False)
    residual = np.linalg.lstsq(X,s-X@physical,rcond=None)[0]
    add = physical+residual
    closure = abs(Y@(add-coef[:,1])).max()
    assert closure<1.e-12
    for name,c in [("fixed",physical),("slip",harmonic(1.,True)),("trained",best),("add",add)]:
        p[name] = pair(raw[:,0],Y@c)
    err = max(abs(y.mean(1)-raw[:,0]).max() for k,y in p.items() if k!="hold")
    assert err<1.e-12
    return p,dict(site=meta["id"],h=h,bottom=z[0],top=z[-1],sampled=len(z),
                  offset=offset,mean_error=err,additive_error=closure,nu=visc,chosen=factor)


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
        a.to_csv("impedance-"+name+".csv",index=False,float_format="%.10g")
    print(summary.query('group=="all"').round(6).to_string(index=False))
    print(pd.DataFrame(assumptions).round(5).to_string(index=False))


if __name__=="__main__":
    run()
