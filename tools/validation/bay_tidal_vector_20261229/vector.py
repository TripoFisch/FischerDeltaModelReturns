"""Vector stresses and frame tests. Depth x (flood, clockwise transverse) axes."""
from contextlib import chdir
import json
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from cadence import SITES, FROZEN, assemble, layers
from issue import samples, stamp
from slack import bands, bodies, matrix, finite, opposed, sensitivity, aggregate, fortnight


ROOT = Path(os.environ["RESEARCH"])/"build"
PREV = ROOT/"projected-tide"


def readings(speed, angle, inner, off):
    rad = np.deg2rad(angle-off)
    sl = slice(1,-2) if inner else slice(None,-1)
    x = np.stack([layers((speed*a)[:,sl]) for a in (np.cos(rad), np.sin(rad))],axis=-1)
    ok = np.isfinite(x).all((1,2))
    if inner:
        ok &= finite(layers((speed*np.cos(rad))[:,:-1]))
    x[~ok] = np.nan
    return x


def survey():
    for site in SITES:
        with chdir(FROZEN):
            t,speed,angle,start = assemble(site)
        p = t<start+28*1440
        yield "noaa",site,start+28*1440,(t[p],speed[p],angle[p]),(t[~p],speed[~p],angle[~p])
    for path,name,group in [(ROOT/"current-transfer","instrument","noaa"),(PREV,"histories","transfer")]:
        with chdir(path):
            keep = set(pd.read_csv("velocity.csv").query('case=="primary"').site) if group=="noaa" else None
            for m in json.loads(Path(name+".json").read_text()):
                if keep and m["site"] not in keep:
                    continue
                a,b = samples(m,False),samples(m,True)
                yield group,m["site"],stamp(m["start"])+28*1440,a[:3],b[:3]


def turn(x):
    return np.stack([-x[...,1],x[...,0]],axis=-1)


def norm(x):
    return np.sqrt(np.sum(x*x,axis=-1))


def frame(a):
    c,s = np.cos(a),np.sin(a)
    return np.array([[c,-s],[s,c]])


def pca(x):
    _,axes = np.linalg.eigh(np.cov(x,rowvar=False))
    e = axes[:,-1]
    a = np.arctan2(e[1],e[0])
    return (a+np.pi/2)%np.pi-np.pi/2


def local(x,theta):
    mat = frame(theta)
    assert mat.ndim==3
    return np.einsum("tli,ijl->tlj",x,mat)


def prediction(t,x,at,methods):
    n = len(t)
    assert t[-1]<at[0] and (np.diff(t)>0).all()
    good = np.isfinite(x).all((1,2))
    grid = np.r_[t,at]
    (m1,m2),(s1,s2),_ = bodies(grid)
    parts = {k:[] for k in methods}
    cond = 0.

    def regress(D,R,w=1.):
        nonlocal cond
        lhs,rhs = (D[:n]*w)[good],(R*w)[good]
        b,_,rank,s = np.linalg.lstsq(lhs,rhs,rcond=None)
        assert rank==lhs.shape[1] and s[0]/s[-1]<1.e8
        cond = max(cond,float(s[0]/s[-1]))
        return D@b

    def slow(a,kind):
        q = a.mean(1)
        residual = (q[:n]-x.mean(1))[good]
        if kind=="vector":
            scale = np.sqrt(np.mean(norm(residual)**2))
            return (1/np.hypot(norm(q),scale))[:,None]*np.ones((1,2)),np.repeat(scale,2)
        scale = np.sqrt(np.mean(residual**2,axis=0))
        return 1/np.hypot(q,scale),scale

    need_force = "accelerate" in methods
    if need_force:
        # Use no readings outside the window. These are sine and cosine
        # values carried one minute away from each model clock time.
        def harmonic(grid):
            (u,h),(s,f),_ = bodies(grid)
            return bands([u,h,s,f])
        omega=2*np.pi/(60*12.4206)
        omega_grid=grid-grid[0]
        deriv=[(harmonic(grid-1)-harmonic(grid+1))/(2*omega),
               (matrix(omega_grid-1)-matrix(omega_grid+1))/(2*omega)]
    for A,day,semi in [(bands([m1,m2,s1,s2]),[0,2],[1,3]),(matrix(grid-grid[0]),[2,3,6],[0,1,5])]:
        k = A.shape[1]//2
        b = np.linalg.lstsq(A[:n][good],x[good].mean(1),rcond=None)[0]
        z = (A[:,1:k+1]+1j*A[:,1+k:])[:,:,None]*(b[1:k+1]-1j*b[1+k:])
        d,q = z[:,day].sum(1),z[:,semi].sum(1)
        u,v = A@b,z.sum(1).imag
        force = np.column_stack((u*norm(u)[:,None],v*norm(v)[:,None]))
        both = bands([(d*q).sum(1),(q*q).sum(1)])[:,1:]
        spin = np.sum(turn(u)*v,axis=1)[:,None]
        if need_force:
            rate=deriv.pop(0)@b
            area=np.sum(turn(u)*rate,axis=1)[:,None]
        for key in methods:
            def design(j):
                product = bands([d[:,j]*q[:,j],q[:,j]**2])[:,1:]
                if key=="joint":
                    return np.column_stack((A,product,u[:,j]*abs(u[:,j]),v[:,j]*abs(v[:,j])))
                if key=="drag":
                    return np.column_stack((A,product,force[:,[j,2+j]]))
                if key=="common":
                    return np.column_stack((A,product,force))
                D = np.column_stack((A,both,force))
                if key in ("interact","both_bands"):
                    D = np.column_stack((D,bands([np.sum(turn(d)*q,axis=1)])[:,1:]))
                if key in ("accelerate","rate_orbit"):
                    D = np.column_stack((D,area*turn(u)))
                if key=="rate_orbit":
                    D = np.column_stack((D,area*turn(rate)))
                if key in ("spin","orbit","both_bands"):
                    D = np.column_stack((D,spin*turn(u)))
                if key=="orbit":
                    D = np.column_stack((D,spin*turn(v)))
                return D
            Ds = [design(j) for j in range(2)]
            a = np.stack([regress(D,x[:,:,j]) for j,D in enumerate(Ds)],axis=-1)
            w,_ = slow(a,"vector" if key in ("vector","spin","orbit","accelerate","rate_orbit","interact","both_bands") else "axis")
            weighted = np.stack([regress(D,x[:,:,j],w[:n,j:j+1]) for j,D in enumerate(Ds)],axis=-1)
            parts[key].append((a,weighted))
    out = {}
    for key,record in parts.items():
        a,h = np.mean(record,axis=0)
        w,s = slow(a,"vector" if key in ("vector","spin","orbit","accelerate","rate_orbit","interact","both_bands") else "axis")
        gain = ((w*s)**2)[:,None,:]
        assert gain.min()>=0 and gain.max()<=1+1.e-12
        out[key]=(a+(h-a)*gain)[n:]
        if key=="joint":
            out["clocks"]=a[n:]
    if need_force and "joint" in methods:
        for key,label,ctrl,dim in (("spin","slow_spin","joint","axis"),
                                   ("orbit","slow_orbit","joint","axis"),
                                   ("spin","flow_spin","vector","vector"),
                                   ("orbit","flow_orbit","vector","vector")):
            plain=.5*(parts[ctrl][0][0]+parts[ctrl][1][0])
            w,s=slow(plain,dim)
            g=((w*s)**2)[n:,:1]
            assert g.min()>=0 and g.max()<1.0000001
            out[label]=out[ctrl]*g[:,:,None]+out[key]*(1.-g[:,:,None])
    assert all(np.isfinite(p).all() for p in out.values())
    return out,cond


def project(t,x,at,checks=True,follow=False):
    more=["accelerate","rate_orbit","interact","both_bands"] if follow else []
    z,cond=prediction(t,x,at,["joint","drag","common","axis","vector","spin","orbit"]+more)
    good = np.isfinite(x).all((1,2))
    a = pca(x[good].mean(1))
    b = np.array([pca(x[good,i]) for i in range(2)])
    info = dict(condition=cond,mean_axis=np.rad2deg(a),first=np.rad2deg(b[0]),second=np.rad2deg(b[1]))
    for key,theta in [("shared_frame",np.repeat(a,2)),("depth_frame",b)]:
        xx=local(x,theta)
        assert np.max(abs(norm(x[good])-norm(xx[good])))<1.e-12
        pred,_=prediction(t,xx,at,["joint"])
        z[key]=local(pred["joint"],-theta)
    if checks:
        for deg,mods in [(37,["vector","spin","orbit"]+more),(180,["joint"])]:
            phi=np.repeat(np.deg2rad(deg),2)
            p,_=prediction(t,local(x,phi),at,mods)
            err=max(np.max(abs(local(p[k],-phi)-z[k])) for k in mods)
            info["rotation_"+str(deg)]=err
            assert err<1.e-6
    if good[-1]:
        z["hold"]=np.broadcast_to(x[-1],z["joint"].shape)
    return z,info


def score(group, site, issue, at, y, z, label, rows, sens):
    fortnight.DAY=240
    batch=[]
    aa=y[:,:,0]
    ok=finite(aa)
    mm=str(np.datetime64(int(issue),"m"))[:10]
    fortnight.evaluate(site,mm,at,aa,{k:q[:,:,0] for k,q in z.items()},[],batch,baseline="clocks")
    for r in batch:
        key=r["method"]
        q=z[key][:,:,0]
        r.update(dataset=group,label=label,signed_hits=int((opposed(aa)&opposed(q)&(aa[:,0]*q[:,0]>0)).sum()),
                 vector=np.sqrt(np.mean(norm(z[key][ok]-y[ok])**2)))
        for measure,a,b in [("week1",0,7),("week2",7,14),("final",13,14)]:
            v=ok&(at>=issue+a*1440)&(at<issue+b*1440)
            r[measure]=np.sqrt(np.mean((aa[v]-q[v])**2)) if v.sum()>=.8*(b-a)*240 else np.nan
        rows.append(r)
        if label=="primary":
            for cut in (.01,.02,.04):
                sens.append(dict(dataset=group,site=site,method=key,**sensitivity(at,aa,q,6,cut)))


def run(follow=False):
    scores,extra,checks=[],[],[]
    for group,site,issue,h,a in survey():
        t,s,d=h
        at,s2,d2=a
        assert t[-1]<issue<=at[0]
        print(group,site,flush=True)
        for label,off in [("primary",0),("inner",0),("plus",10),("minus",-10)]:
            if follow and label!="primary":
                continue
            if label=="inner" and s.shape[1]<7:
                continue
            x=readings(s,d,label=="inner",off)
            z,details=project(t,x,at,label=="primary",follow)
            checks.append(dict(dataset=group,site=site,label=label,**details))
            y=readings(s2,d2,label=="inner",off)
            score(group,site,issue,at,y,z,label,scores,extra)
    df=pd.DataFrame(scores)
    ref=pd.read_csv(PREV/"angle-scores.csv").query('dataset!="usgs"')
    def controls(a):
        q=a[a.method.isin(["clocks","joint","hold"])]
        return q.set_index(["site","month","method"]).sort_index()[
            ["rmse","final","hits","signed_hits","false","samples","flood_penalty","ebb_penalty"]]
    a,b=controls(df.query('label=="primary"')),controls(ref)
    assert a.index.equals(b.index), (a.index.difference(b.index),b.index.difference(a.index))
    np.testing.assert_allclose(a,b,rtol=1.e-8,atol=1.e-11,equal_nan=True)
    sums=[]
    for label,part in df.groupby("label"):
        q=aggregate(part)
        q["label"]=label
        for i,r in q.iterrows():
            tab=part[part.dataset==r.dataset]
            p=tab.pivot(index="site",columns="method",values="rmse")
            q.loc[i,"wins_joint"]=(p[r.method]<p.joint-1.e-10).sum()
            q.loc[i,"losses_joint"]=(p[r.method]>1.05*p.joint).sum()
            q.loc[i,"max_joint"]=100*(p[r.method]/p.joint-1).max()
            q.loc[i,"vector"]=tab[tab.method==r.method].vector.mean()
        sums.append(q)
    s=pd.concat(sums)
    if follow:
        original=pd.read_csv("vector-scores.csv").query('label=="primary"')
        index=["site","month","method"]
        first=original.set_index(index).sort_index()
        now=df[df.method.isin(original.method)].set_index(index).sort_index()
        assert first.index.equals(now.index)
        np.testing.assert_allclose(first.select_dtypes("number"),now.select_dtypes("number"),rtol=1.e-8,atol=1.e-11,equal_nan=True)
    prefix="turn" if follow else "vector"
    for key,d in [("scores",df),("summary",s),("condition",pd.DataFrame(checks)),("cuts",pd.DataFrame(extra))]:
        d.to_csv(ROOT/"tidal-vector"/(prefix+"-"+key+".csv"),index=False,float_format="%.10g")
    print(s.query('label=="primary"')[["dataset","method","error","final","vector","wins_joint","losses_joint","signed","false","flood","ebb"]].round(6).to_string(index=False))


if __name__=="__main__":
    run("--follow" in sys.argv)
