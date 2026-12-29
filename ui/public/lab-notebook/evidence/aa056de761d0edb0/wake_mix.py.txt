"""Sensitivity to additional positive viscosity in the island wake."""
from pathlib import Path
import json
import numpy as np
from netCDF4 import Dataset
from wake_source import FILE
from wake import timing,drag
import pandas as pd


def variable(v,z,h,dt,nu,rate,bed):
    m = 24
    dz = h/m
    lap = np.diag(np.full(m,-2.))+np.eye(m,k=1)+np.eye(m,k=-1)
    lap[0,0] = -3
    lap[-1,-1] = -1
    eig,basis = np.linalg.eigh(lap)
    assert eig.max()<0
    sample = np.zeros((len(z),m))
    a = z/dz-.5
    for i,j in enumerate(a.astype(int)):
        sample[i,j:j+2] = (1-a[i]+j,a[i]-j)
    lo = sample[:len(z)//2].mean(0)
    mean = sample.mean(0)
    test = mean@basis
    half = (lo-mean)@basis
    ones = basis.sum(0)
    y = ((np.arange(m)+.5)*dz)[:,None]
    length = .4*y*(1-y/h)
    state = ones[:,None]*v[0]
    out = np.zeros_like(v)
    error,peak = 0.,0.
    for i in range(1,len(v)):
        extra = rate[i]
        if bed:
            w = np.sqrt(nu*2*abs(basis[0]@state)/dz)
            factor = -np.expm1(-y*w/(26*nu)) if bed=="damped" else 1.
            extra = extra+w*np.mean(length*factor**2,axis=0)
        assert np.isfinite(extra).all() and extra.min()>=0.
        peak = max(peak,float(extra.max()))
        inv = 1/(1-(dt/4)/dz**2*eig[:,None]*(nu+extra))
        assert (inv>0).all() and (inv<=1.).all()
        pressure = inv*ones[:,None]
        pressure /= test@pressure
        if i==1:
            state = pressure*v[0]
            out[0] = half@state
        for j in range(1,5):
            q = v[i-1]+(v[i]-v[i-1])*(j/4)
            state *= inv
            state += pressure*(q-test@state)
        error = max(error,float(abs(test@state-v[i]).max()))
        out[i] = half@state
    assert error<1.e-12
    return out,error,peak


def run():
    import hashlib
    assert hashlib.sha256(FILE.read_bytes()).hexdigest()==json.loads(Path("wake-source.json").read_text())["sha256"]
    with Dataset(FILE) as d:
        h,scale,period,dt = float(d.h),float(d.U0_bl),float(d.T),2.
        nu = float(scale*d.D/d.Re_D)
        x,y,z,weight = (np.asarray(d[k][:].filled(np.nan),float)
                        for k in ("xn","yn","z","velocity_weight"))
        r = np.hypot(x[:,None],y[None,:])
        a = d["U"][:].filled(np.nan).astype(float)
        b = d["V"][:].filled(np.nan).astype(float)
        n = len(a)//2
        dx,dy = float(d.dx),float(d.dy)
    use = (r>.5)&np.isfinite(a).all(axis=(0,3))&np.isfinite(b).all(axis=(0,3))
    u,w = a.mean(3),b.mean(3)
    u[:,~use] = w[:,~use] = np.nan
    ux,uy = np.gradient(u,dx,dy,axis=(1,2))
    wx,wy = np.gradient(w,dx,dy,axis=(1,2))
    rate = np.sqrt(ux**2+wy**2+.5*(uy+wx)**2)*(.1*h)**2
    keep = use&np.isfinite(rate).all(0)
    report = dict(available=int(use.sum()),complete=int(keep.sum()))
    v = u[:,keep]
    truth = .5*(a[:,keep,:6].mean(2)-a[:,keep,6:].mean(2))
    fields = dict(drag=drag(v,h,dt,False))
    for k,bed,side in [("molecular",None,False),("undamped","full",False),
                       ("damped","damped",False),("side",None,True),("both","damped",True)]:
        fields[k],err,peak = variable(v,z,h,dt,nu,rate[:,keep] if side else np.zeros_like(v),bed)
        report[k] = dict(closure=err,extra_max=peak)
    from wake import diffuse
    check,_ = diffuse(v,z,h,dt,nu,24,4)
    np.testing.assert_allclose(fields["molecular"],check,atol=1e-12)
    zones = dict(near=r[keep]<=1.5,far=r[keep]>1.5)
    rows = []
    for k,mask in zones.items():
        for high in [True,False]:
            chosen = mask&(weight[keep]>=.9) if high else mask
            current = v[n:,chosen]
            original = truth[n:,chosen]
            for method,f in fields.items():
                value = f[n:,chosen]
                assert abs((current+value+current-value)*.5-current).max()<1.e-12
                for ratio in (.02,.05,.1):
                    actual = abs(original)-abs(current)>=ratio*scale
                    pred = abs(value)-abs(current)>=ratio*scale
                    hits = actual&pred&(value*original>0)
                    rows.append(dict(zone=k,high=high,method=method,threshold=ratio,n=current.size,
                                     actual=int(actual.sum()),hits=int(hits.sum()),
                                     false=int((pred&~hits).sum()),rms=np.sqrt(np.mean((value-original)**2))))
    data = pd.DataFrame(rows)
    data.to_csv("mix-scores.csv",index=False,float_format="%.10g")
    Path("mix-check.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report,flush=True)
    print(data.query("not high and threshold==.05").to_string(index=False),flush=True)
    from contextlib import chdir
    Path("mix").mkdir(exist_ok=True)
    with chdir("mix"):
        timing(zones,v,truth,fields,n,dt,period)
    Path("mix-turns.csv").write_bytes(Path("mix/wake-turns.csv").read_bytes())


if __name__=="__main__":
    run()
