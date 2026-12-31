"""Compare depth classes and resolved shear under one conservative transport target."""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np

import column
import patch
from profiles import SITES
from qdiag import load_inputs
from quality import identify,load_tables,source
from sections import Survey,DX,MSL
from wind import uncertainty


def flags(tables,keys,data):
    rows=source(tables,keys,data[:,2])
    return np.array([r.get("bathy_coverage")=="1" for r in rows])


def classify(z,weights,sigma,measured,coords):
    """Best two-level approximation with physical and support checks."""
    if not np.isfinite(z+weights+sigma).all() or np.min(z)<=0:
        return None
    idx=np.argsort(z)
    h=z[idx]
    w=weights[idx]/weights.sum()
    hbar=w@h
    area=np.cumsum(w)[:-1]
    total=np.cumsum(w*h)[:-1]
    cuts=np.flatnonzero((area>=.1)&(area<=.9)&(np.diff(h)>0))
    if not len(cuts):
        return None
    gain=(total[cuts]-area[cuts]*hbar)**2/(area[cuts]*(1-area[cuts]))
    k=cuts[np.argmax(gain)]
    threshold=(h[k]+h[k+1])/2.
    labels=(z>threshold).astype(int)
    fraction=np.bincount(labels,weights)
    group=lambda v:np.bincount(labels,weights*v)/fraction
    means=group(z)
    uncertainty=group(sigma)
    coverage=group(measured)
    X=np.column_stack([np.ones(len(z)),coords])
    coeff=np.linalg.lstsq(np.sqrt(weights)[:,None]*X,np.sqrt(weights)*z,rcond=None)[0]
    slope_error=float(weights@((X@coeff-z)**2))
    piece_error=float(weights@((means[labels]-z)**2))
    distinct=bool((means[1]-means[0]>uncertainty.sum()) and piece_error<slope_error)
    return dict(threshold_m=threshold,mean_depth_m=means.tolist(),area=fraction.tolist(),
                uncertainty_m=uncertainty.tolist(),measured=coverage.tolist(),
                slope_mse=slope_error,class_mse=piece_error,distinct=distinct)


def pair(velocity,z,tide,fraction,width,shear=None,steps=12):
    """Two velocity classes, linked via one pressure and equal/opposite shear forces."""
    n=len(tide)
    mean=z@fraction
    dt=7200./steps
    current=np.zeros((n,2,2))
    current[0]=velocity[0]
    peak=0.
    for j in range(1,n):
        state=current[j-1]
        for k in range(1 if shear is not None else steps,steps+1):
            r=k/steps
            U=(1-r)*velocity[j-1]+r*velocity[j]
            eta=(1-r)*tide[j-1]+r*tide[j]
            target=U*(mean+eta)
            h=np.maximum(z+eta,0.)
            h*=((mean+eta)/(h@fraction))
            area=h*fraction
            if h[0]==0:
                state=np.stack([np.zeros(2),U])
            elif shear is None:
                roots=np.sqrt(h)
                state=roots[:,None]*target/(area@roots)
            else:
                he=np.maximum(h,.001)
                cd=(.4/((1+.001/he)*np.log1p(he/.001)-1))**2
                drag=1.+dt*cd*np.hypot(*state.T)/he
                flux=shear*h[0]*np.hypot(*(state[1]-state[0]))
                a,b=dt*flux/(area*width)
                d0,d1=drag
                # Inverse of the two class response to a common pressure impulse.
                inv=np.array([[d1+b,a],[b,d0+a]])/(d0*d1+a*d1+b*d0)
                free=inv@state
                response=inv.sum(axis=1)
                pressure=(target-area@free)/(area@response)
                state=free+response[:,None]*pressure
            peak=max(peak,float(abs(area@state-target).max()))
        current[j]=state
    if peak>1.e-9 or not np.isfinite(current).all():
        raise ArithmeticError("section conservation")
    return current,peak


def strip(station,tables,atlas,section,meta,cache,site):
    start,end=section["offset_minmax_m"]
    d=np.arange(start,end+DX,DX)
    values,src=atlas.sample(station,section["sign"]*(section["centre_range_m"]+d))
    z=MSL-values[:,0]
    assert sha256(z.astype("<f8").tobytes()).hexdigest()==section["depth_checksum"]
    measured=flags(tables,src,values)
    cls=classify(z,np.full(len(d),1./len(d)),values[:,1],measured,d)
    i=int(-start/DX)
    activate=False
    if cls:
        mask=z>cls["threshold_m"]
        group=int(mask[i])
        cls.update(class_at_sensor=group,bank_at_margin=bool(not (mask[0] and mask[-1])))
        activate=cls["distinct"] and cls["bank_at_margin"]
    tide=column.anomaly(cache[site+"_level"])
    if activate:
        selected=cls["mean_depth_m"][group]*meta["mesh"]["depth_m"]/np.mean(z)
        cls["sensor_always_wet"]=bool(selected+tide.min()>0.)
        activate=cls["sensor_always_wet"]
    strict=bool(activate and measured[i] and min(cls["measured"])>=.5)
    record=dict(classes=cls,exploratory_active=activate,strict_active=strict)
    currents={}
    peak=0.
    for origin in ("raw","sturgeon"):
        U=cache[site+"_"+origin]
        signals=currents[origin]={"uniform":U}
        for label,coefficient in (("chezy",None),("drag",0.),("exchange",.01)):
            local=U
            if activate:
                f=np.array(cls["area"])
                h=np.array(cls["mean_depth_m"])*meta["mesh"]["depth_m"]/np.mean(z)
                candidate,residual=pair(U,h,tide,f,len(d)*DX,coefficient)
                peak=max(peak,residual)
                local=candidate[:,group]
            signals[label]=local
            signals[label+"_strict"]=local if strict else U
    record["max_transport_residual"]=peak
    return record,currents

def matching(lam,group,at):
    represented=lam*(group[None,:]==at[:,None])
    total=represented.sum(1,keepdims=True)
    return np.divide(represented,total,where=total>1.e-12,out=lam.copy())


def response(xy,lam,weight,depth,mode,delta):
    """Mean-removal and edge-preserving projections of the same survey grouping."""
    H=lam@depth
    r=patch.basis(lam,xy,mode)
    A=np.einsum("nkd,nld,n->kl",r,r,weight/H,optimize=True)
    rhs=np.einsum("nkd,n,ni,nj->kijd",r,weight/H,lam,delta,optimize=True)
    op=np.linalg.solve(A,rhs.reshape(len(A),-1))
    return op,np.einsum("nkd,n->dk",r,weight),patch.normals(xy,mode)


def boundary(xy,geo,vertices,atlas,threshold,groups,U,h,mean):
    """Peak pointwise change of through-flow along the edges for the direct group map."""
    peak=0.
    for k in range(3):
        j=(k+1)%3
        lam=np.zeros((65,3))
        lam[:,k]=np.linspace(0,1,len(lam))
        lam[:,j]=1-lam[:,k]
        data,_=identify(atlas,*(lam@geo[vertices]).T)
        assert np.isfinite(data[:,0]).all()
        d=matching(lam,groups,(MSL-data[:,0]>threshold).astype(int))-lam
        t=xy[j]-xy[k]
        normal=np.array([t[1],-t[0]])/np.linalg.norm(t)
        change=((U@normal)@d.T-(mean@normal)[:,None])*(h@lam.T)
        peak=max(peak,float(abs(change).max()))
    return peak


def triangle(m,case,f,raw,vertices,atlas,tables,n):
    _,nodes,xy,at=case
    lonlat=np.c_[m.lon,m.lat]
    loc=lonlat[nodes]
    ix=np.searchsorted(vertices,nodes)
    depth=m.depth[nodes].astype(float)
    h=f["level"][:,nodes].astype(float)+depth
    assert np.all(h>0.)
    lam,w=patch.quadrature(n)
    data,src=identify(atlas,*(lam@loc).T)
    measured=flags(tables,src,data)
    z=MSL-data[:,0]
    cls=classify(z,w,data[:,1],measured,lam@xy)
    probe,key=identify(atlas,*np.vstack([loc,at@loc]).T)
    covers=flags(tables,key,probe)
    activate=strict=False
    if cls and np.isfinite(probe).all():
        threshold=cls["threshold_m"]
        group=(MSL-probe[:3,0]>threshold).astype(int)
        sensor=int(MSL-probe[3,0]>threshold)
        cls.update(vertex_classes=group.tolist(),class_at_sensor=sensor)
        activate=bool(cls["distinct"] and len(np.unique(group))==2)
        strict=bool(activate and covers[3] and min(cls["measured"])>=.5 and
                    len(np.unique(group[covers[:3]]))==2)
    record=dict(classes=cls,exploratory_active=activate,strict_active=strict)
    signals={}
    peak=0.
    direct_edge=0.
    for origin,source_values in raw.items():
        U=source_values[:,ix]
        initial=np.einsum("ntd,t->nd",U,at)
        out=signals[origin]={"linear":initial}
        direct=initial
        closed={}
        if activate:
            delta=matching(lam,group,(z>threshold).astype(int))-lam
            here=matching(at[None],group,np.array([sensor]))[0]-at
            # Integral over every point on one triangle of H (U_group - U_linear).
            C=(lam.T*w)@delta
            change=np.einsum("ti,ij,tjd->td",h,C,U)
            normalizer=(h@(lam.T@w))[:,None]
            mean=change/normalizer
            direct=initial+np.einsum("tnd,n->td",U,here)-mean
            peak=max(peak,float(abs(change-mean*normalizer).max()))
            direct_edge=max(direct_edge,boundary(xy,lonlat,nodes,atlas,threshold,group,U,h,mean))
            delta=np.c_[delta,-np.ones(len(lam))]
            lifted=np.concatenate([U,mean[:,None,:]],axis=1)
            products=(h[:,:,None,None]*lifted[:,None,:,:]).reshape(len(h),-1)
            for degree in (0,2):
                op,area,side=response(xy,lam,w,depth,degree,delta)
                a=products@op.T
                peak=max(peak,float(abs(a@area.T).max()),float(abs(a@side.T).max()))
                new=(a@patch.basis(at[None],xy,degree)[0])/(h@at)[:,None]
                closed[degree]=initial+new
        for key,trial in (("group",direct),("closed0",closed.get(0,initial)),
                          ("closed2",closed.get(2,initial))):
            out[key]=trial
            out[key+"_strict"]=trial if strict else initial
    if peak>1.e-9:
        raise ArithmeticError("triangle conservation")
    record.update(max_transport_residual=peak,direct_max_edge_change=direct_edge)
    return record,signals

def evaluate(record,signals,meta,site,cache):
    sensor=meta["deployment"]["measured_depth"]+column.anomaly(cache[site+"_level"])
    primary=int(meta["realtime"])-1
    obs=cache[site+"_measured"][:,primary]
    y=column.sigma(meta,sensor)[:,primary:primary+1]
    log=column.analytic(np.ones_like(obs),sensor,y,.001)[:,0]
    assert np.isfinite(log).all()
    periods=column.groups(cache[site+"_sturgeon"],column.reference(meta))
    scores=record["results"]={}
    errors={}
    for origin,methods in signals.items():
        reports=scores[origin]={}
        err=errors[origin]={}
        for name,velocity in methods.items():
            for key,value in ((name,velocity),(name+"_log",velocity*log)):
                reports[key]={k:column.velocity_score(value[t],obs[t]) for k,t in periods.items()}
                err[key]=((100*(value-obs))**2).sum(1)
    pairs=record["paired"]={}
    base=next(iter(signals["sturgeon"]))
    for key,e in errors["sturgeon"].items():
        if "_strict" in key:
            continue
        suffix="_log" if key.endswith("_log") else ""
        refs=dict(parent=errors["sturgeon"][base+suffix],source=errors["raw"][key])
        pairs[key]={k:uncertainty(e,ref,periods["all"]) for k,ref in refs.items()}
    return record


def manufactured():
    x=np.arange(100.)
    level=np.where(x<40,3.,13.)
    flags=np.ones(len(x),bool)
    for z,expected in ((level,True),(1.+.2*x,False)):
        test=classify(z,np.full(100,.01),np.ones(len(x)),flags,x)
        assert test["distinct"]==expected
    t=np.arange(50.)
    U=np.c_[np.sin(t),.4*np.cos(t)]
    for d in (None,0.,.01):
        for z in (np.array([.3,10.]),np.array([10.,10.])):
            u,peak=pair(U,z,np.sin(t),np.array([.25,.75]),300.,d)
            assert peak<1.e-9
            if np.ptp(z)==0.:
                assert abs(u-U[:,None,:]).max()<1.e-12
    return True


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"layers219"
    info=json.loads((dest.parent/"flowpack.json").read_bytes())
    geo=json.loads((dest.parent/"sections.json").read_bytes())
    assert manufactured()
    m,f,grid,index,_,_,support=load_inputs(root,"20261230T2100Z")
    cases={k:patch.patch(m,geo["sections"][k]["1"])[0] for k in SITES}
    vertices=np.unique(np.concatenate([c[1] for c in cases.values()]))
    columns=patch.compress(m,f,index,support["step_s"],vertices)
    tables,_=load_tables(folder)
    results={}
    with np.load(folder/"vectors.npz") as cache,ExitStack() as stack:
        assert np.array_equal(grid,cache["grid"])
        atlas=Survey(folder,geo["provenance"],stack)
        for k in SITES:
            station=json.loads((folder/(k+".json")).read_bytes())["stations"][0]
            section=results[k]={}
            for size,g in geo["sections"][k].items():
                report,signals=strip(station,tables,atlas,g,info[k],cache,k)
                section["strip"+size]=evaluate(report,signals,info[k],k,cache)
            for n in (32,64):
                report,signals=triangle(m,cases[k],f,columns,vertices,atlas,tables,n)
                section["triangle"+str(n)]=evaluate(report,signals,info[k],k,cache)
            print(k,[(key,v["exploratory_active"],v["strict_active"]) for key,v in section.items()],flush=True)
    encoded=json.dumps(results,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
