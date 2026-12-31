"""Current at a measurement bin under conservative pressure sharing across a surveyed section."""
from __future__ import annotations

from pathlib import Path
import json
import sys

import numpy as np

import column
from profiles import SITES
import sections


def area(z,h):
    """Unit-width depth targets. Strip areas always sum to the inherited wet area."""
    raw=np.maximum(z+h,0.)
    if not np.all(raw.mean(axis=-1)>0):
        raise ArithmeticError("dry section")
    return raw*((z.mean()+h)/raw.mean(axis=-1,keepdims=True))


def steady(u,h,power):
    rel=h**power
    target=u*h.mean(axis=1,keepdims=True)
    result=rel[:,:,None]*(target/(h*rel).mean(1,keepdims=True))[:,None,:]
    delta=(result*h[:,:,None]).mean(axis=1)-target
    return result,float(np.max(abs(delta)))


def momentum(u,z,tide,steps=12,z0=.001):
    """Independent nonlinear strip drag, a common pressure acceleration for each component."""
    result=np.zeros((len(u),len(z),2))
    result[0]=u[0]
    dt=7200./steps
    peak=0.
    n=len(z)
    mean=z.mean()
    for j in range(1,len(u)):
        state=result[j-1]
        for k in range(1,steps+1):
            r=k/steps
            eta=(1-r)*tide[j-1]+r*tide[j]
            speed=(1-r)*u[j-1]+r*u[j]
            h=np.maximum(z+eta,0.)
            h*=n*(mean+eta)/h.sum()
            # Roughness-integrated bed drag. A dry strip has no pressure response.
            h_eff=np.maximum(h,z0)
            cd=(.4/((1+z0/h_eff)*np.log1p(h_eff/z0)-1))**2
            response=np.where(h>0,1/(1+dt*cd*np.hypot(*state.T)/h_eff),0.)
            wet=h*response
            target=(mean+eta)*speed
            impulse=(n*target-wet@state)/wet.sum()
            state=response[:,None]*(state+impulse)
            peak=max(peak,float(abs(h@state/n-target).max()))
        result[j]=state
    return result,peak


def reconstruct(u,z,tide):
    h=area(z,tide[:,None])
    for mode,power in (("uniform",0.),("chezy",.5),("manning",2./3.),("momentum",None)):
        if power is None:
            field,peak=momentum(u,z,tide)
        else:
            field,peak=steady(u,h,power)
        if not np.isfinite(field).all() or peak>1.e-9:
            raise ArithmeticError("unclosed section")
        yield mode,field,peak

def evaluate(meta,cache,ranges):
    z,idx,available=ranges
    name=meta["site"]
    z=z*(meta["mesh"]["depth_m"]/z.mean())
    tide=column.anomaly(cache[name+"_level"])
    # Sensor heights are measured at the deployment. The survey supplies relative
    # strip depths only. Use the same instrument mapping as the column-only test.
    sensor=meta["deployment"]["measured_depth"]+tide
    sigma=column.sigma(meta,sensor)
    wet=area(z,tide[:,None])[:,idx]>0
    use=available[None,:]&wet&np.isfinite(sigma)
    obs=np.where(use[:,:,None],cache[name+"_measured"],np.nan)
    periods=column.groups(cache[name+"_sturgeon"],column.reference(meta))
    pair=column.bin_pair(obs,periods)
    primary=int(meta["realtime"])-1
    result=dict(nominal_bin=primary+1,contrast_bins=[i+1 for i in pair],methods={})
    log=column.analytic(np.ones((len(sensor),2)),sensor,sigma,.001)
    for origin in ("raw","sturgeon"):
        modes={}
        worst=0.
        for mode,field,peak in reconstruct(cache[name+"_"+origin],z,tide):
            worst=max(worst,peak)
            matched=field[:,idx,:]
            modes[mode]=column.score(obs,matched,periods,primary,pair)
            modes[mode+"_log"]=column.score(obs,matched*log,periods,primary,pair)
        result[origin+"_max_transport_residual"]=worst
        result["methods"][origin]=modes
    return result


def manufactured():
    t=np.arange(100)*2.
    tide=np.sin(2*np.pi*t/12.42)
    u=np.c_[.4*tide,.1*np.cos(2*np.pi*t/12.42)]
    for z in (np.array([.5,.6,1.1,3.,5.,10.]),np.full(6,5.)):
        h=area(z,tide[:,None])
        assert np.all(h>=0) and np.max(abs(h.mean(1)-tide-z.mean()))<1.e-12
        for mode,field,peak in reconstruct(u,z,tide):
            assert peak<1.e-9
            if np.ptp(z)==0.:
                assert np.max(abs(field-u[:,None,:]))<1.e-12
    return True


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"layers219"
    flow=json.loads((dest.parent/"flowpack.json").read_bytes())
    support,arrays=sections.load(root,folder,flow)
    assert json.loads(json.dumps(support))==json.loads((dest.parent/"sections.json").read_bytes())
    assert manufactured()
    results={}
    with np.load(folder/"vectors.npz") as cache:
        for k in SITES:
            results[k]={}
            for width in (1,2):
                entry=arrays[k,width]
                if entry is not None:
                    results[k][str(width)]=evaluate(dict(flow[k],site=k),cache,entry)
                print(k,width,"scored" if entry else "unsupported",flush=True)
    encoded=json.dumps(results,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
