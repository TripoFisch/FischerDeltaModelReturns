"""Independent velocity check on Branson's UWA oscillatory island wake, run 24."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from netCDF4 import Dataset
from wake_source import FILE


def drag(v,h,dt,stabilize):
    # The same lagged friction and implicit bottom stress as the network.
    cd = 9.81/50**2
    w = np.sqrt(cd)*abs(v[0])
    s = np.zeros_like(v)
    for j in range(1,len(v)):
        u = v[j]
        eq = np.sqrt(cd)*abs(u)
        w += (eq-w)*(-np.expm1(-dt*np.maximum(w,eq)/h))
        slope = np.zeros_like(u)
        freq = np.zeros_like(u)
        gate = (s[j-1]*slope>0)&(freq>0)&stabilize
        factor = np.minimum(1.,np.divide(w,.1*h*freq,out=np.ones_like(u),where=gate))
        a = 1/dt+8*w*factor/(15*h)
        rhs = s[j-1]/dt+a*u
        s[j] = 2*rhs/(a+np.sqrt(a*a+4*cd/h*abs(rhs)))-u
    return s


def harmonic(t,v,z,h,period,nu,n):
    omega = 2*np.pi/period
    k = np.sqrt(1j*omega/nu)
    def f(x):
        return 1-np.cosh(k*(h-x))/np.cosh(k*h)
    assert abs(f(0))<1.e-12 and abs(np.sinh(k*(h-h)))<1.e-12
    curve = f(z)/f(z).mean()
    assert abs(curve.mean()-1)<1.e-12
    basis = np.column_stack([np.ones(len(t)),np.cos(omega*t),np.sin(omega*t)])
    c = np.linalg.lstsq(basis[:n],v[:n],rcond=None)[0]
    coef = (c[1]-1j*c[2])*(curve[:len(z)//2].mean()-1.)
    return np.real(np.exp(1j*omega*t[:,None])*coef[None,:])


def diffuse(v,z,h,dt,nu,m,n):
    # Cell-centred implicit diffusion. Odd reflection below the bed gives
    # zero velocity there. Even reflection above the top gives zero stress.
    dz = h/m
    lap = np.diag(np.full(m,-2.))+np.eye(m,k=1)+np.eye(m,k=-1)
    lap[0,0] = -3
    lap[-1,-1] = -1
    step = np.linalg.inv(np.eye(m)-nu*dt/n/dz**2*lap)
    sample = np.zeros((len(z),m))
    a = z/dz-.5
    for i,j in enumerate(a.astype(int)):
        assert 0<=j<m-1
        sample[i,j:j+2] = (1-a[i]+j,a[i]-j)
    lo = sample[:len(z)//2].mean(0)
    mean = sample.mean(0)
    pressure = step@np.ones(m)
    pressure /= mean@pressure
    target = pressure[:,None]
    evolve = step-np.outer(pressure,mean@step)
    assert abs(mean@pressure-1)<1.e-12 and abs(mean@evolve).max()<1.e-12
    current = target*v[0]
    out = np.zeros_like(v)
    out[0] = (lo-mean)@current
    error = 0.
    for i in range(1,len(v)):
        for j in range(1,n+1):
            q = v[i-1]+(v[i]-v[i-1])*(j/n)
            current = evolve@current+target*q
        error = max(error,float(abs(mean@current-v[i]).max()))
        out[i] = (lo-mean)@current
    assert error<1.e-12
    return out,error


def events(a,n):
    out = {}
    for sign in (1,-1):
        v = sign*a
        ix = np.flatnonzero((v[:-1]<0)&(v[1:]>=0))
        ix = ix[(ix>=n)&(ix<len(a)-2)]
        ix = ix[(v[ix-1]<0)&(v[ix+2]>0)]
        out[sign] = ix-v[ix]/(v[ix+1]-v[ix])
    return out


def timing(zones,v,truth,models,n,dt,period):
    # Unique same-direction layer turns within one quarter cycle of the
    # measured column turn. Keep both missed and timed counts.
    window = period/(4*dt)
    rows = []
    for key,mask in zones.items():
        for col in np.flatnonzero(mask):
            u = v[:,col]
            centers = events(u,n)
            def pairs(s):
                a = events(u+s,n)
                b = events(u-s,n)
                result = {}
                for sign,clock in centers.items():
                    for item in clock:
                        yy = []
                        for arm in (a,b):
                            r = arm[sign][abs(arm[sign]-item)<=window]
                            if len(r)==1 and (abs(clock-r[0])<=window).sum()==1:
                                yy.append(r[0])
                        if len(yy)==2:
                            result[sign,item] = np.array(yy)
                return result
            measured = pairs(truth[:,col])
            for law,p in models.items():
                got = pairs(p[:,col])
                for sign in (1,-1):
                    ks = [k for k in measured if k[0]==sign]
                    matches = [k for k in ks if k in got]
                    rows.append((key,law,sign,len(ks),len(matches),
                                sum(np.mean(abs(measured[k]-got[k]))*dt for k in matches),
                                sum((measured[k][1]-measured[k][0])*dt for k in matches),
                                sum((got[k][1]-got[k][0])*dt for k in matches)))
    df = pd.DataFrame(rows,columns=["zone","method","toward","observed","matched",
                                   "total_error","observed_lead","modeled_lead"])
    frame = df.groupby(["zone","method","toward"]).sum().reset_index()
    frame["mae_s"] = frame.total_error/frame.matched
    frame["penalty_s"] = (frame.total_error+(frame.observed-frame.matched)*period/4)/frame.observed
    frame["measured_s"] = frame.observed_lead/frame.matched
    frame["simulated_s"] = frame.modeled_lead/frame.matched
    frame.to_csv("wake-turns.csv",index=False,float_format="%.10g")


def run():
    import hashlib
    assert hashlib.sha256(FILE.read_bytes()).hexdigest()==json.loads(Path("wake-source.json").read_text())["sha256"]
    with Dataset(FILE) as d:
        h,period,scale = map(float,(d.h,d.T,d.U0_bl))
        nu = float(scale*d.D/d.Re_D)
        t = np.asarray(d["time"][:],float)
        dt = float(t[1]-t[0])
        assert np.all(np.diff(t)==dt)
        x,y,z,w = (np.asarray(d[k][:].filled(np.nan),float)
                   for k in ("xn","yn","z","velocity_weight"))
        assert d['U'].units=="m/s" and (np.diff(z)>0).all()
        assert d['U'].dimensions==("time","x","y","z")
        assert np.allclose(d["zn"][:],z/h)
        r = np.hypot(x[:,None],y[None,:])
        a = d["U"][:].filled(np.nan).astype(float)
        n = len(t)//2
        transverse = d["V"][:n].filled(np.nan)
        assert np.nanmean(a[:n],axis=(1,2,3)).std()>np.nanmean(transverse,axis=(1,2,3)).std()
    assert len(z)==12
    # Strictly complete spatial sample for every method, across both halves.
    use = (r>.5)&np.isfinite(a).all(axis=(0,3))
    q = a[:,use,:]
    bottom,top = q[:,:,:6].mean(2),q[:,:,6:].mean(2)
    v = .5*(bottom+top)
    truth = .5*(bottom-top)
    shear = drag(v,h,dt,False)
    assert np.array_equal(shear,drag(v,h,dt,True))
    coarse,e1 = diffuse(v,z,h,dt,nu,24,4)
    fine,e2 = diffuse(v,z,h,dt,nu,48,8)
    answers = dict(uniform=np.zeros_like(shear),drag=shear,
                   fundamental=harmonic(t,v,z,h,period,nu,n),diffusion=coarse,refined=fine)
    zones = dict(near=r[use]<=1.5,far=r[use]>1.5)
    zones.update({k+"_high":m&(w[use]>=.9) for k,m in list(zones.items())})
    report = dict(columns=int(use.sum()),outside=int((r>.5).sum()),points=int(r.size),
                  missing_fraction=float(1-np.isfinite(a[:,r>.5,:]).mean()),
                  reference=scale,h=h,z=z.tolist(),diameter=.1,seconds=dt,period=period,
                  history=n,testing=len(v)-n,nu=nu,closure=max(e1,e2),
                  refinement=float(np.sqrt(np.mean((coarse[n:]-fine[n:])**2))),
                  neutral_identity=True)
    rows = []
    for zone,mask in zones.items():
        assert mask.any()
        for average in [False,True]:
            def select(f):
                g = f[n:,mask]
                return g.mean(1) if average else g
            u = select(v)
            b = select(truth)
            for law,f in answers.items():
                p = select(f)
                assert abs(.5*((u+p)+(u-p))-u).max()<1.e-12
                for ratio in (.02,.05,.10):
                    actual = abs(b)-abs(u)>=ratio*scale
                    predicted = abs(p)-abs(u)>=ratio*scale
                    hits = actual&predicted&(p*b>0)
                    rows.append(dict(zone=zone,average=average,method=law,threshold=ratio,
                             n=u.size,columns=int(mask.sum()),actual=int(actual.sum()),
                             hits=int(hits.sum()),false=int((predicted&~hits).sum()),
                             misses=int((actual&~hits).sum()),rms=float(np.sqrt(np.mean((p-b)**2)))))
    pd.DataFrame(rows).to_csv("wake-scores.csv",index=False,float_format="%.10g")
    print(report,flush=True)
    Path("wake-check.json").write_text(json.dumps(report,indent=2)+"\n")
    timing({k:zones[k] for k in ("near","far")},v,truth,answers,n,dt,period)


if __name__=="__main__":
    run()
