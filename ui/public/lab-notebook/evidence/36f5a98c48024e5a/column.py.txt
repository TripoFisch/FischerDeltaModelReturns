"""Conservative vertical velocity trials, driven by a prescribed depth average."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_banded

from profiles import SITES


def anomaly(level):
    # Thirteen samples at two-hour intervals span the previous 24 hours.
    i=np.arange(len(level))
    at=np.maximum(i-12,0)
    acc=np.r_[0,np.cumsum(level)]
    return level-(acc[i+1]-acc[at])/(i-at+1)


def reference(info):
    theta=np.radians(info["deployment"]["flood_direction_degrees"])
    return np.array([np.sin(theta),np.cos(theta)])


def sigma(info,h):
    """Height above bed as a fraction of instantaneous total depth."""
    d=info["deployment"]
    if d["orientation"]=="down":
        y=1-np.array([row["depth"] for row in info["bins"]])[None,:]/h[:,None]
    else:
        assert d["orientation"]=="side"
        y=(d["height_from_bottom"]/h[:,None])*np.ones((1,len(info["bins"])))
    return np.where((y>0)&(y<1),y,np.nan)


def vertical(velocity,h,axis,*,alpha=0.,n=24,steps=12,z0=.001):
    """Implicit stress diffusion with a common pressure increment for each component."""
    dt=7200/steps
    x=(np.arange(n)+.5)/n
    face=np.arange(1,n)/n
    shape=face*(1-face)
    series=np.empty((len(h),n,2))
    series[0]=velocity[0]
    peak=0.
    band=np.zeros((3,n))
    rhs=np.ones((n,3))
    for j in range(1,len(velocity)):
        state=series[j-1]
        for k in range(1,steps+1):
            r=k/steps
            depth=(1-r)*h[j-1]+r*h[j]
            target=(1-r)*velocity[j-1]+r*velocity[j]
            dz=depth/n
            speed=np.hypot(*state[0])
            drag=(.4/np.log1p(.5*dz/z0))**2
            ustar=np.sqrt(drag)*speed
            factor=2.**(alpha*np.clip(target@axis/.1,-1,1)) if alpha else 1.
            nu=1.e-5+.4*ustar*depth*shape*factor
            off=dt*nu/dz**2
            band[1]=1
            band[1,:-1]+=off
            band[1,1:]+=off
            band[0,1:]=-off
            band[2,:-1]=-off
            band[1,0]+=dt*drag*speed/dz
            rhs[:,:2]=state
            response=solve_banded((1,1),band,rhs,check_finite=False)
            mean=response.mean(0)
            pressure=(target-mean[:2])/mean[2]
            state=response[:,:2]+response[:,2:]*pressure
            peak=max(peak,float(depth*abs(state.mean(0)-target).max()))
        series[j]=state
    if not np.isfinite(series).all() or peak>1.e-9:
        raise ArithmeticError("column closure")
    return x,series,peak


def sample(x,values,y):
    pos=np.nan_to_num(y,nan=0.).clip(x[0],x[-1])*len(x)-.5
    a=pos.astype(int).clip(0,len(x)-2)
    u=values[np.arange(len(y))[:,None],a]
    v=values[np.arange(len(y))[:,None],a+1]
    return np.where(np.isfinite(y[:,:,None]),u+(pos-a)[:,:,None]*(v-u),np.nan)


def analytic(velocity,h,y,mode):
    if mode=="power":
        f=(8./7.)*y**(1./7.)
    elif mode=="uniform":
        f=1.+0*y
    else:
        scale=mode/h[:,None]
        f=np.log1p(y/scale)/((1+scale)*np.log1p(1/scale)-1)
    return f[:,:,None]*velocity[:,None,:]


def candidates(velocity,h,info,fine=False):
    y=sigma(info,h)
    for name,shape in (("uniform","uniform"),("log",.001),("smooth",.0002),("rough",.005),("power","power")):
        yield name,analytic(velocity,h,y,shape),0.
    for name,alpha in (("shear",0.),("flood",1.),("ebb",-1.)):
        x,profile,peak=vertical(velocity,h,reference(info),alpha=alpha)
        yield name,sample(x,profile,y),peak
    if fine:
        x,profile,peak=vertical(velocity,h,reference(info),n=48,steps=24)
        yield "fine",sample(x,profile,y),peak


def velocity_score(x,y):
    k=np.isfinite(y).all(axis=-1)&np.isfinite(x).all(axis=-1)
    n=int(k.sum())
    if n<24:
        return dict(n=n)
    diff=100*(x[k]-y[k])
    return dict(n=n,rmse=float(np.sqrt(np.mean((diff**2).sum(-1)))),
                bias=diff.mean(0).tolist())


def groups(sturgeon,axis):
    valid=np.arange(len(sturgeon))>=84
    late=np.arange(len(sturgeon))>=len(sturgeon)//2
    q=sturgeon@axis
    rev=np.r_[False,q[:-1]*q[1:]<=0]
    return dict(all=valid,early=valid&~late,late=valid&late,
                flood=valid&(q>.1),ebb=valid&(q<-.1),slack=valid&(abs(q)<=.1),reversal=valid&rev)


def bin_pair(observed,periods):
    good=np.isfinite(observed).all(2)
    use=np.ones(good.shape[1],bool)
    for name in ("early","late"):
        avail=good[periods[name]]
        use &= avail.sum(0)>=max(24,.2*avail.any(1).sum())
    k=np.flatnonzero(use)
    return [int(k[0]),int(k[-1])] if len(k)>1 else []


def score(obs,pred,periods,bin_no,pair):
    result={}
    for k,which in periods.items():
        result[k]=velocity_score(pred[which,bin_no],obs[which,bin_no])
        if k in ("all","early","late"):
            bins=[velocity_score(pred[which,j],obs[which,j]) for j in range(obs.shape[1])]
            valid=[t["rmse"] for t in bins if "rmse" in t]
            result[k]["mean_bin_rmse"]=float(np.mean(valid)) if valid else None
            if k=="all":
                result[k]["bins"]=[(v["n"],v.get("rmse")) for v in bins]
            if pair:
                a,b=pair
                result[k]["shear"]=velocity_score(pred[which,a]-pred[which,b],obs[which,a]-obs[which,b])
    return result

def evaluate(folder,info):
    result={}
    with np.load(folder/"vectors.npz") as cache:
        for station in SITES:
            meta=info[station]
            level=anomaly(cache[station+"_level"])
            h=meta["deployment"]["measured_depth"]+level
            mesh=meta["mesh"]["depth_m"]+level
            observations=cache[station+"_measured"]
            periods=groups(cache[station+"_sturgeon"],reference(meta))
            pair=bin_pair(observations,periods)
            primary=int(meta["realtime"])-1
            report=dict(nominal_bin=primary+1,comparison_bins=[v+1 for v in pair],methods={})
            for origin in ("raw","sturgeon"):
                velocity=cache[station+"_"+origin]
                profiles={}
                worst=0.
                for name,pred,peak in candidates(velocity,h,meta,station=="s08010"):
                    worst=max(worst,peak)
                    profiles[name]=score(observations,pred,periods,primary,pair)
                # Recheck the log profile at the shallower model depth, keeping
                # the same support for both versions in that comparison.
                y=sigma(meta,mesh)
                shared=np.where(np.isfinite(y[:,:,None]),observations,np.nan)
                profiles["mesh_log"]=score(shared,analytic(velocity,mesh,y,.001),periods,primary,pair)
                profiles["nominal_log_shared"]=score(shared,analytic(velocity,h,sigma(meta,h),.001),periods,primary,pair)
                report["methods"][origin]=profiles
                report[origin+"_max_transport_residual"]=worst
                print(station,origin,round(worst,13),flush=True)
            result[station]=report
    return result


def manufactured():
    info=dict(deployment=dict(orientation="down",flood_direction_degrees=90.),
              bins=[dict(depth=1.),dict(depth=2.),dict(depth=11.)])
    t=np.arange(100)*2.
    h=10.+np.sin(2*np.pi*t/12.42)
    v=np.c_[.7*np.sin(2*np.pi*t/12.42),.1*np.cos(2*np.pi*t/12.42)]
    for name,pred,peak in candidates(v,h,info):
        assert np.isnan(pred[:,2]).all()
        assert np.isfinite(pred[:,:2]).all()
        assert peak<1.e-9
    for shape in (.001,.005,.0002,"power"):
        x=(np.arange(100000)+.5)/100000
        f=analytic(np.ones((1,2)),np.array([15.]),x[None],shape)
        assert abs(f.mean()-1)<1.e-6
    return True


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    assert manufactured()
    meta=json.loads((dest.parent/"flowpack.json").read_bytes())
    results=evaluate(root.parent/"layers219",meta)
    with dest.open("x") as fp:
        json.dump(results,fp,indent=2,allow_nan=False)
        fp.write("\n")
