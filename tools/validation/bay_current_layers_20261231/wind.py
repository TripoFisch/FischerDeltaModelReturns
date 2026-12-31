"""Fixed-profile experiments using actual archived 10 m wind forcing and section shape."""
from __future__ import annotations

from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_banded

from fdmr_runner import exchange
import column
import lateral
import sections
from profiles import SITES


def forcing(root,grid,info):
    """Use the same source-to-published geometry map as the pressure study."""
    work=root/"bay/sf-bay-delta"
    m=exchange.Mesh(work/"published/20261230T2100Z","bay")
    take=[info[k]["mesh"]["node"] for k in SITES]
    with np.load(work/"mesh.npz") as f:
        nodes,weights,_=exchange.archive_weights(f["x"],f["y"],f["tri"],m.x,m.y)
    near=nodes[take]
    w=weights[take]
    wind=np.full((len(grid),len(take),2),np.nan)
    for i,t in enumerate(grid):
        name=datetime.fromtimestamp(int(t),timezone.utc).strftime("%Y%m%dT%H%MZ.npz")
        file=work/"archive"/name
        if not file.exists():
            continue
        with np.load(file) as f:
            for j,key in enumerate(("wind_u","wind_v")):
                if key in f:
                    wind[i,:,j]=(f[key][near]*w).sum(1)
    missing=np.flatnonzero(~np.isfinite(wind).all((1,2)))
    if len(missing) and (0 in missing or len(grid)-1 in missing or (np.diff(missing)<2).any()):
        raise ValueError("coverage fails wind criterion")
    wind[missing]=.5*(wind[missing-1]+wind[missing+1])
    speed=np.linalg.norm(wind,axis=2)
    receipt=dict(interpolated=len(missing),samples=len(grid),
                 sha256=sha256(wind.astype("<f8").tobytes()).hexdigest(),
                 max_speed_ms=speed.max(0).tolist(),mean_speed_ms=speed.mean(0).tolist())
    return wind,receipt


def rotate_shear(u,h,w,latitude,n=24,steps=12,z0=.001):
    """Constrain transport, resolve stress at both interfaces, rotate shear exactly."""
    x=(np.arange(n)+.5)/n
    r=np.arange(1,n)/n
    shape=r*(1-r)
    dt=7200./steps
    angle=2.*7.292115e-5*np.sin(np.deg2rad(latitude))*dt
    c,s=np.cos(angle),np.sin(angle)
    turn=np.array([[c,-s],[s,c]])  # row vectors, clockwise in northern latitudes
    series=np.empty((len(h),n,2))
    series[0]=u[0]
    band=np.zeros((3,n))
    rhs=np.ones((n,3))
    peak=0.
    for j in range(1,len(h)):
        state=series[j-1]
        for k in range(1,steps+1):
            f=k/steps
            depth=(1-f)*h[j-1]+f*h[j]
            target=(1-f)*u[j-1]+f*u[j]
            air=(1-f)*w[j-1]+f*w[j]
            stress=(1.21/1025.)*.0013*np.hypot(*air)*air
            dz=depth/n
            speed=np.hypot(*state[0])
            drag=(.4/np.log1p(.5*dz/z0))**2
            scale=np.sqrt(drag*speed**2+np.hypot(*stress))
            coef=dt*(1.e-5+.4*scale*depth*shape)/dz**2
            band[1]=1.
            band[1,:-1]+=coef
            band[1,1:]+=coef
            band[0,1:]=-coef
            band[2,:-1]=-coef
            band[1,0]+=dt*drag*speed/dz
            rhs[:,:2]=state
            rhs[-1,:2]+=dt*stress/dz
            response=solve_banded((1,1),band,rhs,check_finite=False)
            mean=response.mean(0)
            pressure=(target-mean[:2])/mean[2]
            no_turn=response[:,:2]+response[:,2:]*pressure
            state=(no_turn-target)@turn+target
            peak=max(peak,float(depth*abs(state.mean(0)-target).max()))
        series[j]=state
    if not np.isfinite(series).all() or peak>1.e-9:
        raise ArithmeticError("surface transport")
    return x,series,peak


def blocks(n):
    """Whole-day circular bootstrap in paired 14-day blocks after spin-up."""
    length=12*14
    assert n%12==0
    rng=np.random.default_rng(219)
    indices=rng.integers(n//12,size=(2000,(n+length-1)//length))*12
    ends=np.minimum(length,n-np.arange(indices.shape[1])*length)
    return indices,ends


def uncertainty(err,ref,valid):
    """Bootstrap paired daily errors with full gaps, using a prefix sum per block."""
    a,b=err[84:],ref[84:]
    ok=valid[84:]&np.isfinite(a)&np.isfinite(b)
    if ok.sum()<24:
        return None
    start,length=blocks(len(a))
    def totals(values):
        vals=np.where(ok,values,0.)
        acc=np.r_[0.,np.cumsum(np.tile(vals,2))]
        return (acc[start+length]-acc[start]).sum(1)
    count=totals(ok)
    k=count>0
    diff=np.sqrt(totals(a)[k]/count[k])-np.sqrt(totals(b)[k]/count[k])
    return dict(paired_n=int(ok.sum()),draws=int(k.sum()),delta=float(np.sqrt(a[ok].mean())-
                np.sqrt(b[ok].mean())),interval=np.percentile(diff,[2.5,97.5]).tolist())

def evaluate(site,meta,geometry,arrays,cache,wind):
    tide=column.anomaly(cache[site+"_level"])
    sensor=meta["deployment"]["measured_depth"]+tide
    observation=cache[site+"_measured"].copy()
    primary=int(meta["realtime"])-1
    sigma=column.sigma(meta,sensor)
    observation[~np.isfinite(sigma)]=np.nan
    periods=column.groups(cache[site+"_sturgeon"],column.reference(meta))
    pair=column.bin_pair(observation,periods)
    side=meta["deployment"]["orientation"]=="side"
    lat=geometry["1"]["station"][1]
    methods={}
    errors={}
    fractions={}
    for origin in ("raw","sturgeon"):
        u=cache[site+"_"+origin]
        report=methods[origin]={}
        errors[origin]={}
        worst=0.

        def record(name,pred,primary_only=False):
            if primary_only:
                pred=pred[:,primary:primary+1]
                obs=observation[:,primary:primary+1]
                score=column.score(obs,pred,periods,0,[])
                score["side_primary_only"]=True
                y=pred[:,0]
            else:
                score=column.score(observation,pred,periods,primary,pair)
                y=pred[:,primary]
            errors[origin][name]=((100*(y-observation[:,primary]))**2).sum(1)
            report[name]=score

        def stress(name,velocity,w,only=False,**kw):
            nonlocal worst
            x,profile,peak=rotate_shear(velocity,sensor,w,lat,**kw)
            worst=max(worst,peak)
            record(name,column.sample(x,profile,sigma),only)

        record("uniform",column.analytic(u,sensor,sigma,"uniform"))
        x,profile,peak=column.vertical(u,sensor,column.reference(meta))
        worst=max(worst,peak)
        record("shear",column.sample(x,profile,sigma))
        stress("rotation",u,np.zeros_like(wind))
        stress("wind",u,wind)
        stress("opposite",u,-wind)
        if site=="s08010":
            stress("fine",u,wind,n=48,steps=24)
        # The instrument is at one range or has multiple vertical measurements.
        log=column.analytic(np.ones_like(u),sensor,sigma,.001)
        for width in (1,2):
            section=arrays[site,width]
            if section is None:
                continue
            z,idx,available=section
            if not available[primary]:
                continue
            z=z*meta["mesh"]["depth_m"]/z.mean()
            ordered=np.sort(z)
            quarter=max(1,len(z)//4)
            ratio=ordered[:quarter].mean()/ordered[-quarter:].mean()
            fractions[str(width)]=float(1-ratio)
            field,peak=lateral.momentum(u,z,tide)
            worst=max(worst,peak)
            blended=ratio*u[:,None,:]+(1.-ratio)*field
            h=lateral.area(z,tide[:,None])
            delta=(h[:,:,None]*blended).mean(1)-u*h.mean(axis=1,keepdims=True)
            worst=max(worst,float(abs(delta).max()))
            assert np.all(h[:,idx[primary]]>0) and np.all(available)
            for key,model in (("full",field),("blend",blended)):
                name=key+str(width)
                record(name,model[:,idx])
                record(name+"_log",model[:,idx]*log)
                stress(name+"_wind",model[:,idx[primary]],wind,side)
        if worst>1.e-9:
            raise ArithmeticError("section and surface closure")
        report["max_residual"]=worst
        print(site,origin,round(worst,13),flush=True)
    ci={}
    for key,series in errors["sturgeon"].items():
        against={"uniform":errors["sturgeon"]["uniform"],"raw":errors["raw"]["uniform"],
                 "matched_raw":errors["raw"][key],"shear":errors["sturgeon"]["shear"]}
        ci[key]={k:uncertainty(series,v,periods["all"]) for k,v in against.items()}
    return dict(nominal_bin=primary+1,comparison_bins=[i+1 for i in pair],
                pressure_fraction=fractions,methods=methods,block_differences=ci)


def manufactured():
    h=np.ones(30)*15.
    zero=np.zeros((len(h),2))
    wind=np.ones_like(zero)
    x,y,peak=rotate_shear(zero,h,wind,0.)
    assert peak<1.e-9 and np.all(y[-1,-1]>0) and np.all(y[-1,0]<0)
    assert np.max(abs(y-(-rotate_shear(zero,h,-wind,0.)[1])))<1.e-11
    t=np.arange(len(h))
    u=np.c_[.5*np.sin(t),.1*np.cos(t)]
    assert np.max(abs(rotate_shear(u,h,zero,0.)[1]-column.vertical(u,h,np.array([1.,0.]))[1]))<1.e-11
    e=np.ones(2160)
    e[::10]=np.nan
    test=uncertainty(4*e,e,np.ones(len(e),bool))
    assert test["interval"]==[1.,1.] and test["draws"]==2000
    return True


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"layers219"
    flow=json.loads((dest.parent/"flowpack.json").read_bytes())
    report,arrays=sections.load(root,folder,flow)
    assert json.loads(json.dumps(report))==json.loads((dest.parent/"sections.json").read_bytes())
    assert manufactured()
    with np.load(folder/"vectors.npz") as cache:
        wind,receipt=forcing(root,cache["grid"],flow)
        print(receipt,flush=True)
        results={"forcing":receipt,"stations":{}}
        for j,site in enumerate(SITES):
            results["stations"][site]=evaluate(site,flow[site],report["sections"][site],
                                               arrays,cache,wind[:,j])
    encoded=json.dumps(results,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
