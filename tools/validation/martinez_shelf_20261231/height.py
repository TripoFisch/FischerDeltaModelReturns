"""Conservative section closure with contour or vertical reference changes tested separately."""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np

import column
import dynamics
import lateral
from quality import load_tables
from sections import Survey,MSL
from split import flags
import traces
from wind import uncertainty

SITE=dynamics.SITE


def warp(d,h,x,goal,measured):
    """Pin measured elevations and return the unmodified bed if the shift crosses one."""
    lo,hi=sorted((x,goal))
    if np.any(measured&(d>=lo)&(d<=hi)):
        return h,{"applied":False,"why":"measured elevation would move"}
    left=np.flatnonzero(measured&(d<lo))
    right=np.flatnonzero(measured&(d>hi))
    a=left[-1] if len(left) else 0
    b=right[0] if len(right) else len(d)-1
    if d[a]>=lo or d[b]<=hi:
        return h,{"applied":False,"why":"outside support"}
    original=np.interp(d,[d[a],goal,d[b]],[d[a],x,d[b]])
    original[(d<=d[a])|(d>=d[b])]=d[(d<=d[a])|(d>=d[b])]
    assert np.all(np.diff(original)>0)
    z=np.interp(original,d,h)
    assert np.array_equal(z[measured],h[measured])
    return z,dict(applied=True,anchors_m=[d[a],d[b]],
                  anchored_to_measurements=[bool(len(left)),bool(len(right))],
                  changed_strips=int(np.sum(z!=h)))


def relocate(report,atlas,tables,station,d,h):
    data,src=atlas.sample(station,d)
    measured=flags(tables,src,data)
    cases={}
    shifts={}
    for key in ("8.0","9.189","10.0"):
        cut=MSL-float(key)
        cross=traces.transitions(np.c_[np.zeros(len(d)),d],data[:,0],cut)
        found=[entry["crossings"][key] for entry in report["nominal"] if entry["cross_channel"]]
        usable=[f for f in found if "difference_m" in f]
        pair=[min((f for f in usable if f["sounded"]["along_m"]*s>0),
                  key=lambda f:abs(f["sounded"]["along_m"])) for s in (-1,1)]
        x0,x1=[p["sounded"]["along_m"] for p in pair]
        avg=lambda a,b:(x1*a-x0*b)/(x1-x0)
        diff=avg(*(p["difference_m"] for p in pair))
        at=avg(*(p["sounded"]["cross_m"] for p in pair))
        original=cross["cross_m"]
        for method,target in (("shift",original+diff),("absolute",at)):
            tag=method+"_"+key
            cases[tag],detail=warp(d,h,original,target,measured)
            shifts[tag]=dict(detail,original_m=original,proposed_m=target)
    return cases,shifts


def june_levels(folder,grid):
    evidence=traces.load(folder/"observed.json")
    suffix=""
    offset=0.
    if not evidence:
        evidence=traces.load(folder/"low_water.json")
        if not evidence:
            return None
        suffix="_mllw"
        vals={i["name"]:i["value"] for i in traces.load(folder/"datums.json")["datums"]}
        offset=vals["MLLW"]-vals["MSL"]
    hour=next(iter(evidence))
    p=folder/(hour+suffix+".json")
    assert sha256(p.read_bytes()).hexdigest()==evidence[hour]["sha256"]
    records=traces.load(p)["data"]
    t0=np.datetime64("1970-01-01T00:00:00")
    values={int((np.datetime64(row["t"])-t0)/np.timedelta64(1,"s")):float(row["v"])+offset
            for row in records if row["v"]}
    return np.array([values.get(t,np.nan) for t in grid[:12]])


def sample_factors(d,bins,bed,tide,meta,roll):
    H=np.interp(bins,d,bed)
    h=H[None,:]+tide[:,None]
    assert (h>0).all()
    z=-meta["deployment"]["sensor_depth"]
    dz=np.tan(np.radians(roll))*bins
    result={}
    for name,offset in (("fixed",0.),("floating",tide[:,None]),("rising",dz),("falling",-dz)):
        sigma=(H+z+offset)/h
        valid=(sigma>0)&(sigma<1)
        scale=.001/h
        factor=np.log1p(np.clip(sigma,0,1)/scale)/((1+scale)*np.log1p(1/scale)-1)
        result[name]=(factor,valid)
    return result


def compare(U,obs,periods,old,conditions,june,primary):
    result={}
    for mode,(factor,wet) in conditions.items():
        matched=wet&np.isfinite(obs).all(2)
        missing=~wet&np.isfinite(obs).all(2)
        support=dict(omitted_pairs=int(missing[periods["all"]].sum()),
                     observed_pairs=int(np.isfinite(obs[periods["all"]]).all(2).sum()),
                     omitted_primary=int(missing[periods["all"],primary].sum()),
                     omitted_outer=int(missing[periods["all"],-1].sum()))
        if june:
            ok=june[mode][1]
            seen=np.isfinite(obs[:12]).all(2)
            support["header_day"]=dict(omitted_pairs=int((seen&~ok).sum()),observed_pairs=int(seen.sum()),
                                  omitted_primary=int((seen&~ok)[:,primary].sum()),
                                  omitted_outer=int((seen&~ok)[:,-1].sum()))
        signal={}
        for origin,field in U.items():
            signal[origin]={"prior":field*old[:,:,None],"trial":field*factor[:,:,None],
                            "fixed":field*conditions["fixed"][0][:,:,None]}
        scores=dynamics.evaluate(signal,{"prior":"prior","trial":"prior","fixed":"prior"},
                                 obs,periods,primary,matched)
        trial=signal["sturgeon"]
        sq=lambda k:((100*(trial[k][:,primary]-obs[:,primary]))**2).sum(1)
        scores["versus_fixed"]=uncertainty(sq("trial"),sq("fixed"),matched[:,primary]&periods["all"])
        result[mode]=dict(scores,support=support)
    return result

def assess(root,dest):
    folder=root.parent/"martinez219"
    prior=root.parent/"layers219"
    base=dest.parent.parent/"bay_current_layers_20261231"
    report=traces.load(dest.parent/"traces.json")
    reference=traces.load(dest.parent/"dynamics.json")
    study=traces.load(base/"sections.json")
    station=traces.load(prior/(SITE+".json"))["stations"][0]
    meta=traces.load(base/"flowpack.json")[SITE]
    primary=int(meta["realtime"])-1
    lines=dynamics.crossing_pair(folder,report)
    bins=np.array([x["distance"] for x in meta["bins"]])
    roll=abs(report["header"]["header_june"]["r"]["median"])
    tables,_=load_tables(prior)
    out={"observed":traces.load(folder/"observed.json"),"low_water":traces.load(folder/"low_water.json"),"widths":{}}
    with np.load(prior/"vectors.npz") as cache,ExitStack() as stack:
        atlas=Survey(prior,study["provenance"],stack)
        periods=column.groups(cache[SITE+"_sturgeon"],column.reference(meta))
        tide=column.anomaly(cache[SITE+"_level"])
        surface=june_levels(folder,cache["grid"])
        if surface is None or not np.isfinite(surface).all():
            surface=tide[:12]
            out["header_day_surface"]="model spin-up"
        else:
            out["header_day_surface"]="observed"
        sensor=meta["deployment"]["measured_depth"]+tide
        obs=cache[SITE+"_measured"]
        old=column.analytic(np.ones_like(cache[SITE+"_raw"]),sensor,column.sigma(meta,sensor),.001)[:,:,0]
        for width,geometry in study["sections"][SITE].items():
            _,d,depths=dynamics.profiles(atlas,station,geometry,report["water_level_navd88_m"],lines)
            index=abs(d[:,None]-bins).argmin(0)
            changes,summary=relocate(report,atlas,tables,station,d,depths["chart"])
            trial=out["widths"][width]={"shifts":summary,"elevation":{}}
            for name in ("chart","bracket"):
                z=depths[name]
                U={}
                residual=0.
                for origin in ("raw","sturgeon"):
                    field,peak=lateral.momentum(cache[SITE+"_"+origin],z*(meta["mesh"]["depth_m"]/z.mean()),tide)
                    residual=max(residual,peak)
                    assert peak<1.e-9
                    U[origin]=field[:,index]
                gains=sample_factors(d,bins,z,tide,meta,roll)
                day=sample_factors(d,bins,z,surface,meta,roll)
                scored=compare(U,obs,periods,old,gains,day,primary)
                trial["elevation"][name]=dict(residual=residual,methods=scored)
                got=scored["fixed"]["methods"]["sturgeon"]["prior"]["all"]
                target=reference["pressure"][width]["methods"]["sturgeon"][name+"_log"]["all"]
                assert got["n"]==target["n"] and abs(got["rmse"]-target["rmse"])<1.e-8
            controls={"chart":depths["chart"]}
            controls.update({k:v for k,v in changes.items() if summary[k]["applied"]})
            trial["repositioned"]=dynamics.hydraulic_trial(d,controls,bins,tide,cache,meta,
                               np.broadcast_to(old[:,:,None],obs.shape),periods)
    return out


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    encoded=json.dumps(assess(root,dest),indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
