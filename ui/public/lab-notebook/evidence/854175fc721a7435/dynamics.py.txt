"""A bounded, conditional velocity study from two independently sounded sections."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys

import numpy as np

import column
import lateral
import patch
from qdiag import load_inputs
from sections import Survey,DX,MSL
import traces
from wind import uncertainty

SITE="s06010"
# Each case fixes the along-wharf bearing, beam angle and distance convention.
ANGLES={"nominal":(60.,25.,False),"header":(56.8,25.,False),"minus5":(55.,25.,False),
        "plus5":(65.,25.,False),"minus15":(45.,25.,False),"plus15":(75.,25.,False),
        "shallower_angle":(60.,20.,False),"slant":(60.,25.,True)}


def crossing_pair(folder,report):
    uv,data,keep,*_=traces.soundings(folder)
    runs=traces.segments(uv,data,keep,25.)
    crossings=[]
    for idx,record in zip(runs,report["nominal"],strict=True):
        if record["cross_channel"]:
            at=record["crossings"]["9.189"]["sounded"]
            if at:
                crossings.append((at["along_m"],idx))
    result=[]
    for sign in (-1,1):
        _,take=min((sign*x,idx) for x,idx in crossings if sign*x>0)
        pos=uv[take]
        y,inverse=np.unique(pos[:,1],return_inverse=True)
        x=np.bincount(inverse,pos[:,0])/np.bincount(inverse)
        z=np.bincount(inverse,data[take,3]*traces.FOOT)/np.bincount(inverse)
        result.append((y,x,z))
    return result


def interpolation(line,offset):
    y,x,z=line
    i=np.searchsorted(y,offset)
    use=(i>0)&(i<len(y))
    step=np.diff(y)
    use&=step[(i-1).clip(0,len(step)-1)]<=10.
    return np.interp(offset,y,x),np.interp(offset,y,z),use


def profiles(atlas,station,section,msl,lines):
    start,end=section["offset_minmax_m"]
    d=section["centre_range_m"]+np.arange(start,end+DX,DX)
    chart,_=atlas.sample(station,d)
    original=chart[:,0]
    x0,z0,ok0=interpolation(lines[0],d)
    x1,z1,ok1=interpolation(lines[1],d)
    use=ok0&ok1&(x0<0)&(x1>0)
    weighted=(x1*z0-x0*z1)/(x1-x0)
    h=msl-original
    depths={"gate_reference":MSL-original,"chart":h}
    details=dict(strips=len(h),hybrid_strips=int(use.sum()),
                 supported_fraction=float(use.mean()),range_m=d[use][[0,-1]].tolist())
    for name,survey in (("west",z0),("east",z1),("bracket",weighted)):
        trial=msl-np.where(use,survey,original)
        depths[name]=trial
    assert np.isfinite(h).all() and all(np.min(v)>0 for v in depths.values())
    return details,d,depths


def evaluate(cases,reference,obs,periods,primary,valid):
    matched=np.where(valid[:,:,None],obs,np.nan)
    pair=column.bin_pair(matched,periods)
    result={"methods":{},"comparison_bins":[i+1 for i in pair]}
    errors={}
    for origin,series in cases.items():
        scores=result["methods"][origin]={}
        errors[origin]={}
        for name,velocity in series.items():
            scores[name]=column.score(matched,velocity,periods,primary,pair)
            diff=velocity[:,primary]-matched[:,primary]
            errors[origin][name]=((100*diff)**2).sum(1)
    paired=result["paired"]={}
    for key,velocity in errors["sturgeon"].items():
        base=errors["sturgeon"][reference[key]]
        source=errors["raw"][key]
        paired[key]={"control":uncertainty(velocity,base,periods["all"]),
                     "source":uncertainty(velocity,source,periods["all"])}
    return result


def hydraulic_trial(d,depths,bins,tide,cache,meta,log,periods):
    index=abs(d[:,None]-bins).argmin(0)
    assert np.max(abs(d[index]-bins))<=DX/2.
    signal={}
    peak=0.
    controls={}
    valid=np.ones(log.shape[:2],bool)
    for origin in ("raw","sturgeon"):
        U=cache[SITE+"_"+origin]
        methods=signal[origin]={}
        for key,z in depths.items():
            h=z*(meta["mesh"]["depth_m"]/z.mean())
            field,residual=lateral.momentum(U,h,tide)
            peak=max(peak,residual)
            valid&=lateral.area(h,tide[:,None])[:,index]>0
            methods[key]=field[:,index]
            methods[key+"_log"]=field[:,index]*log
            controls[key]="chart"
            controls[key+"_log"]="chart_log"
        print(len(d),origin,"transport",peak,flush=True)
    if peak>=1.e-9:
        raise ArithmeticError("pressure closure")
    result=evaluate(signal,controls,cache[SITE+"_measured"],periods,
                    int(meta["realtime"])-1,valid)
    return dict(result,max_transport_residual=peak)


def locations(m,bins,angle,slant,slant_range):
    """Return point/plus/minus beam barycentric weights for every range."""
    alpha=np.deg2rad(angle)
    theta=np.deg2rad(slant)
    along=np.array([np.sin(alpha),np.cos(alpha)])
    normal=np.array([-along[1],along[0]])
    rays=normal*np.cos(theta)+np.array([[1.],[-1.]])*along*np.sin(theta)
    distance=bins if slant_range else bins/np.cos(theta)
    points=distance[None,:,None]*np.vstack([normal*np.cos(theta),rays])[:,None,:]
    xy=(np.c_[m.lon,m.lat].astype(float)-traces.LONLAT)*traces.METERS_PER_DEGREE
    corners=xy[m.tri]
    select=np.flatnonzero((corners.max(1)>=points.min((0,1))).all(1)&
                          (corners.min(1)<=points.max((0,1))).all(1))
    matrices=np.concatenate([np.ones((len(select),3,1)),corners[select]],axis=2)
    inv=np.linalg.inv(matrices)
    weights=np.zeros((3,len(bins),3))
    indices=np.zeros((3,len(bins),3),int)
    for ray in range(3):
        for j,p in enumerate(points[ray]):
            w=np.r_[1.,p]@inv
            hits=np.flatnonzero(w.min(1)>=-1.e-10)
            if len(hits):
                k=hits[0]
                weights[ray,j]=w[k]
                indices[ray,j]=m.tri[select[k]]
    return rays,indices,weights

def recover(a,b,rays):
    q=np.stack([a@rays[0],b@rays[1]],axis=-1)
    return q@np.linalg.inv(rays.T)


def beams(case,columns,vertices,fields,m,cache,meta,log,periods):
    rays,nodes,weights=case
    ix=np.searchsorted(vertices,nodes)
    assert (vertices[ix]==nodes).all()
    height=m.depth[nodes]+fields["level"][:,nodes]
    valid=(weights.sum(2)>.99).all(0)[None,:]&(height>0).all((1,3))
    methods={}
    controls={"point":"point","point_log":"point_log","dual":"point","dual_log":"point_log"}
    for origin,u in columns.items():
        v=(u[:,ix]*weights[None,:,:,:,None]).sum(3)
        point=v[:,0]
        reconstructed=recover(v[:,1],v[:,2],rays)
        assert abs(recover(point,point,rays)-point).max()<1.e-12
        methods[origin]={"point":point,"point_log":point*log,
                         "dual":reconstructed,"dual_log":reconstructed*log}
    score=evaluate(methods,controls,cache[SITE+"_measured"],periods,
                   int(meta["realtime"])-1,valid)
    return dict(score,valid_bins=(np.flatnonzero(valid.all(0))+1).tolist(),
                radial_directions=rays.tolist())


def simulate(root,dest):
    folder=root.parent/"martinez219"
    prior=root.parent/"layers219"
    base=dest.parent.parent/"bay_current_layers_20261231"
    report=traces.load(dest.parent/"traces.json")
    study=traces.load(base/"sections.json")
    station=traces.load(prior/(SITE+".json"))["stations"][0]
    meta=traces.load(base/"flowpack.json")[SITE]
    m,f,grid,index,_,_,support=load_inputs(root,"20261230T2100Z")
    lines=crossing_pair(folder,report)
    bins=np.array([x["distance"] for x in meta["bins"]])
    primary=int(meta["realtime"])-1
    tilt=np.deg2rad(abs(report["header"]["header_june"]["r"]["median"]))
    scenarios={k:locations(m,bins,*case) for k,case in ANGLES.items()}
    vertices=np.unique(np.concatenate([v[1].ravel() for v in scenarios.values()]))
    columns=patch.compress(m,f,index,support["step_s"],vertices)
    results=dict(tilt_bound_m=[float(np.tan(tilt)*x) for x in [bins[primary],bins[-1]]],
                 separation_m=2*bins[primary]*np.tan(np.deg2rad(25.)),
                 pressure={},beams={})
    with np.load(prior/"vectors.npz") as cache,ExitStack() as stack:
        assert np.array_equal(cache["grid"],grid)
        tide=column.anomaly(cache[SITE+"_level"])
        sensor=meta["deployment"]["measured_depth"]+tide
        periods=column.groups(cache[SITE+"_sturgeon"],column.reference(meta))
        log=column.analytic(np.ones((len(tide),2)),sensor,column.sigma(meta,sensor),.001)
        for case,config in scenarios.items():
            results["beams"][case]=beams(config,columns,vertices,f,m,cache,meta,log,periods)
        atlas=Survey(prior,study["provenance"],stack)
        for width,geometry in study["sections"][SITE].items():
            details,d,depths=profiles(atlas,station,geometry,report["water_level_navd88_m"],lines)
            cols=hydraulic_trial(d,depths,bins,tide,cache,meta,log,periods)
            results["pressure"][width]=dict(cols,geometry=details)
    former=traces.load(base/"lateral.json")[SITE]
    linear=traces.load(base/"patch.json")[SITE]["bin"]
    for origin in ("raw","sturgeon"):
        for width in ("1","2"):
            got=results["pressure"][width]["methods"][origin]["gate_reference_log"]["all"]
            expected=former[width]["methods"][origin]["momentum_log"]["all"]
            assert got["n"]==expected["n"] and abs(got["rmse"]-expected["rmse"])<1.e-8
        got=results["beams"]["nominal"]["methods"][origin]["point_log"]["all"]
        expected=linear["results"][origin]["p1_log"]["all"]
        assert got["n"]==expected["n"] and abs(got["rmse"]-expected["rmse"])<1.e-8
    return results


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    encoded=json.dumps(simulate(root,dest),indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
