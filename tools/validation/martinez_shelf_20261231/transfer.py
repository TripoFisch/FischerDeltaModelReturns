"""Verified tide support and four-site tests of the measurement-height rule."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

import column
import dynamics
import height
import lateral
from profiles import SITES
from quality import load_tables
from sections import Survey,DX,MSL,stats
import traces
from wind import uncertainty


def six_minutes(folder,prior,flow):
    station=flow[dynamics.SITE]
    ranges=np.array([row["distance"] for row in station["bins"]])
    primary=int(station["realtime"])-1
    submergence=station["deployment"]["sensor_depth"]
    datum={r["name"]:r["value"] for r in traces.load(folder/"datums.json")["datums"]}
    zero=datum["MLLW"]-datum["MSL"]
    seconds=lambda t:int((np.datetime64(t)-np.datetime64("1970-01-01"))/np.timedelta64(1,"s"))
    observed=traces.load(folder/"water_level_mllw.json")
    surface={seconds(r["t"]):float(r["v"])+zero for r in observed["data"]
             if r["q"]=="v" and r["v"] and set(r["f"].split(","))=={"0"}}
    headers={seconds(r["time"]):r for r in traces.load(folder/"header_june.json")["data"]}
    path=prior/"s06010_2026-06-19_2026-06-25.json.gz"
    raw=gzip.decompress(path.read_bytes())
    assert sha256(raw).hexdigest()==station["sources"][path.name]
    support={time:np.zeros(len(ranges),bool) for time in headers}
    for row in json.loads(raw)["data"]:
        at=seconds(row["t"])
        if at not in headers:
            continue
        try:
            speed,direction=float(row["s"]),float(row["d"])
        except (TypeError,ValueError):
            continue
        if np.isfinite(speed) and speed>=0 and 0<=direction<=360:
            support[at][int(row["b"])-1]=True
    times=[t for t in headers if t-180 in surface and t+180 in surface]
    if not times:
        raise ValueError("verified support required")
    wet=np.array([support[t] for t in times])
    h=np.array([.5*(surface[t-180]+surface[t+180])+submergence for t in times])
    roll=np.abs(np.radians([float(headers[t]["r"]) for t in times]))
    pitch=np.radians([float(headers[t]["p"]) for t in times])
    result=dict(headers=len(headers),paired_times=len(times),pairs=int(wet.sum()),
                outer_seen=int(wet[:,-1].sum()),primary_seen=int(wet[:,primary].sum()),
                surface_above_transducer_m=stats(h),alternatives={})
    theta=np.radians(25.)
    for name,L in (("projected",ranges),("slant",ranges*np.cos(theta))):
        for direction in (-1,1):
            gradient=(direction*np.tan(roll)[:,None]+np.tan(pitch)[:,None]*
                      np.array([1.,-1.])*np.tan(theta))
            gain=gradient[:,None,:]*L[None,:,None]
            in_air=gain>=h[:,None,None]
            key=name+("_up" if direction>0 else "_down")
            item=result["alternatives"][key]={}
            for test,s in (("either",in_air.any(2)),("both",in_air.all(2))):
                hits=s&wet
                item[test]=dict(all_reported=int(hits.sum()),primary=int(hits[:,primary].sum()),
                                outer=int(hits[:,-1].sum()),by_range=hits.sum(0).tolist())
    return result


def chart_factor(meta,bins,d,h,tide):
    """Use survey water depth at each range, still fixing the existing transport."""
    H=np.interp(bins,d,h)
    z=H[None,:]+tide[:,None]
    if meta["deployment"]["orientation"]=="side":
        numerator=H[None,:]-meta["deployment"]["sensor_depth"]
        sigma=numerator/z
    else:
        depth=np.array([b["depth"] for b in meta["bins"]])
        sigma=1.-depth[None,:]/z
    in_water=(sigma>0)&(sigma<1)
    r=.001/z
    gain=np.log1p(np.clip(sigma,0,1)/r)/((1+r)*np.log1p(1/r)-1)
    return gain,in_water


def compare(meta,obs,old,new,valid,currents,periods):
    primary=int(meta["realtime"])-1
    matched=np.where(valid[:,:,None],obs,np.nan)
    pair=column.bin_pair(matched,periods)
    outcome=dict(paired_bins=[i+1 for i in pair],methods={})
    outcome["available"]=int(np.isfinite(obs[periods["all"]]).all(2).sum())
    outcome["paired"]=int(np.isfinite(matched[periods["all"]]).all(2).sum())
    outcome["prior_wet"]=int((np.isfinite(old[periods["all"]])&
                              np.isfinite(obs[periods["all"]]).all(2)).sum())
    errors={}
    for origin,V in currents.items():
        if V.ndim==2:
            V=V[:,None,:]
        methods=outcome["methods"][origin]={}
        diff=errors[origin]={}
        for key,factor in (("deployment",old),("physical",new)):
            pred=V*factor[:,:,None]
            methods[key]=column.score(matched,pred,periods,primary,pair)
            diff[key]=((100*(pred[:,primary]-matched[:,primary]))**2).sum(1)
    here=errors["sturgeon"]["physical"]
    outcome["change"]=uncertainty(here,errors["sturgeon"]["deployment"],periods["all"])
    outcome["versus_raw"]=uncertainty(here,errors["raw"]["physical"],periods["all"])
    return outcome,errors

def study(root,dest):
    folder=root.parent/"martinez219"
    prior=root.parent/"layers219"
    base=dest.parent.parent/"bay_current_layers_20261231"
    flow=traces.load(base/"flowpack.json")
    geo=traces.load(base/"sections.json")
    report=traces.load(dest.parent/"traces.json")
    original=traces.load(dest.parent/"height.json")
    tables,_=load_tables(prior)
    results=dict(header_day=six_minutes(folder,prior,flow),sites={})
    with np.load(prior/"vectors.npz") as cache,ExitStack() as stack:
        atlas=Survey(prior,geo["provenance"],stack)
        for site in SITES:
            station=traces.load(prior/(site+".json"))["stations"][0]
            primary=site==dynamics.SITE
            msl=report["water_level_navd88_m"] if primary else MSL
            meta=flow[site]
            bins=np.array([b["distance"] or 0. for b in meta["bins"]])
            tide=column.anomaly(cache[site+"_level"])
            sensor=meta["deployment"]["measured_depth"]+tide
            old=column.analytic(np.ones((len(tide),2)),sensor,column.sigma(meta,sensor),.001)[:,:,0]
            periods=column.groups(cache[site+"_sturgeon"],column.reference(meta))
            obs=cache[site+"_measured"]
            mean={key:cache[site+"_"+key] for key in ("raw","sturgeon")}
            widths=results["sites"][site]={}
            for width,section in geo["sections"][site].items():
                start,end=section["offset_minmax_m"]
                d=section["centre_range_m"]+np.arange(start,end+DX,DX)
                elev,_=atlas.sample(station,section["sign"]*d)
                assert sha256((MSL-elev[:,0]).astype("<f8").tobytes()).hexdigest()==section["depth_checksum"]
                index=abs(d[:,None]-bins).argmin(0)
                h=msl-elev[:,0]
                cases={"chart":h}
                if primary:
                    others,shifts=height.relocate(report,atlas,tables,station,d,h)
                    for key in ("absolute_9.189","shift_9.189"):
                        assert shifts[key]["applied"]
                        cases[key]=others[key]
                records=widths[width]={}
                for key,data in cases.items():
                    factor,ok=chart_factor(meta,bins,d,data,tide)
                    valid=ok&np.isfinite(old)
                    if key=="chart":
                        records["no_partition"],_=compare(meta,obs,old,factor,valid,mean,periods)
                    z=data*(meta["mesh"]["depth_m"]/data.mean())
                    assert np.all(lateral.area(z,tide[:,None])[:,index]>0)
                    location={}
                    peak=0.
                    for origin,U in mean.items():
                        field,residual=lateral.momentum(U,z,tide)
                        location[origin]=field[:,index]
                        peak=max(peak,residual)
                    assert peak<1.e-9
                    entry,errors=compare(meta,obs,old,factor,valid,location,periods)
                    entry["max_transport_residual"]=peak
                    records[key]=entry
                    if key=="chart":
                        control=errors["sturgeon"]["physical"]
                        if primary:
                            previous=original["widths"][width]["elevation"]["chart"]["methods"]["fixed"]
                            for origin in mean:
                                a=entry["methods"][origin]["physical"]["all"]
                                b=previous["methods"][origin]["trial"]["all"]
                                assert a["n"]==b["n"] and abs(a["rmse"]-b["rmse"])<1.e-8
                    else:
                        entry["vs_unshifted"]=uncertainty(errors["sturgeon"]["physical"],
                                                          control,periods["all"])
                print(site,width,records["chart"]["paired"],flush=True)
    return results


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    encoded=json.dumps(study(root,dest),indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
