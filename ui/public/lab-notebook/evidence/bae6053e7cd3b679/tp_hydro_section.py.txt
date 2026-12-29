"""Check the artificial low coordinate and measured submerged conveyance separately."""
from hashlib import sha256
import json
import math
from pathlib import Path

import h5py
import numpy as np
import shapely as sh

from axis_profile import records,draw,shapes
from chadbourne_section import fields
from marsh import HERE,MC,package,save,sha
from tp_sounding_check import raw,profiles,source
from node197_geometry import normalize

M_PER_FT=1200./3937
SURFACES=(-.5,0.,1.,1.3,2.,2.2,3.,5.)


def slope_width(profile,foot):
    z,w,p=profile
    if foot>w.max():return np.nan
    ids=np.flatnonzero(w>0. if foot==0. else w>=foot)
    if not len(ids):return np.nan
    k=ids[0]
    if k==0:return z[0]
    return z[k-1]+(z[k]-z[k-1])*(foot-w[k-1])/(w[k]-w[k-1])


def geometry():
    p=package("aug19")/"run/output/hist_fc_mss.h5"
    meta=source("tp-hydro-shapes.json")
    assert meta["same"]==list(range(185,195))
    history=meta["packages"]["aug19"]
    assert sha(p)==history["digest"]
    records={}
    with h5py.File(p) as g:
        mapping=list(g["hydro/input/channel"][:]["chan_no"])
        keys={k:mapping.index(k)+1 for k in range(185,195)}
        table=g["hydro/geometry/virtual_xsect"]
        rows=[]
        for i in range(0,len(table),2400):
            part=table[i:i+2400]
            rows.append(part[np.isin(part["chan_no"],list(keys.values()))])
        body=np.concatenate(rows)
        for k,j in keys.items():
            channel=history["channels"][str(k)]
            q=body[body["chan_no"]==j]
            digest=sha256(b"".join(q[col].tobytes() for col in q.dtype.names)).hexdigest()
            assert digest==channel["sha"]
            sections=[]
            for vi,expected in zip(sorted(set(q["vsecno"])),channel["sections"],strict=True):
                s=q[q["vsecno"]==vi]
                ii=np.r_[True,np.diff(s["elevation"])>1.e-6]
                profile=tuple(np.maximum(v[ii],0.) if i else v[ii] for i,v in
                              enumerate((s["elevation"],s["width"],s["wet_p"])))
                np.testing.assert_array_equal(fields(profile,2.),expected["values"]["2.0"])
                sections.append(profile)
            stations=np.asarray(channel["points_ft"])
            locations=np.empty(2*len(stations)-1)
            locations[::2]=stations
            locations[1::2]=(stations[1:]+stations[:-1])/2
            assert len(locations)==len(sections) and np.all(np.diff(locations)>0)
            records[k]=(sections,locations/stations[-1])
    return records


def sample(x,p,r,w,b):
    """Select the same soundings as the admission screen and project on one normal."""
    use=profiles(x,p,r,w)
    a=use["center"]
    s=sh.points(x[:,1:3])
    u=sh.line_locate_point(r,s)
    ds=u-a
    k=b["start_m"]
    ix=(u>0.)&(u<r.length)&(sh.distance(s,r)<=max(.75*w,20.))&(ds>=k)&(ds<k+10)
    assert ix.sum()==b["n"]
    pt=np.clip(a+k+5,0.,r.length)
    z=sh.get_coordinates(sh.line_interpolate_point(r,np.clip(pt+np.array([-2.,0.,2.]),0.,r.length)))
    direction=z[2]-z[0]
    tangent=direction/np.linalg.norm(direction)
    xy=x[ix,1:3]-z[1]
    normal=xy@np.array([-tangent[1],tangent[0]])
    axial=xy@tangent
    design=np.column_stack([normal,axial])
    _,_,vh=np.linalg.svd(design-design.mean(axis=0),full_matrices=False)
    angle=math.degrees(math.acos(min(abs(vh[0,0]),1.)))
    bins=np.rint(normal*10).astype(int)
    points=np.array([(normal[bins==j].mean(),x[ix,3][bins==j].mean()) for j in np.unique(bins)])
    deviation=np.diff(points[:,0]).max() if len(points)>1 else float("inf")
    support=bool(len(points)>=4 and deviation<=4 and angle<=30 and points[0,0]<0<points[-1,0])
    return points,dict(count=len(points),position=pt,angle=angle,support=support,gap=deviation,
                  station=pt/r.length,left_ft=points[0,1],right_ft=points[-1,1],
                  minimum_ft=b["minimum"],low_10_ft=b["low_10"])


def wetted(points,h):
    span=area=bank=0.
    for (x0,z0),(x1,z1) in zip(points,points[1:]):
        if min(z0,z1)>=h:continue
        inside=1. if max(z0,z1)<=h else (h-min(z0,z1))/abs(z1-z0)
        dx=(x1-x0)/M_PER_FT
        span+=inside*dx
        bank+=inside*math.hypot(dx,z1-z0)
        area+=inside*dx*.5*(max(h-z0,0.)+max(h-z1,0.))
    return np.asarray([span,area,bank])


def convey(v):
    w,a,p=v
    return [w,a,p,a*(a/p)**(2/3) if min(a,p)>0 else 0.]


def table(section,data,bed,reference):
    parts,stations=section
    f=data["station"]
    i=min(max(np.searchsorted(stations,f),1),len(parts)-1)
    left,right=parts[i-1],parts[i]
    beta=(f-stations[i-1])/(stations[i]-stations[i-1])
    def interpolate(fn):
        return (1-beta)*fn(left)+beta*fn(right)
    def shape(z):
        return interpolate(lambda s:fields(s,z))
    result={"position":data,"limits_ft":{},"surfaces":{}}
    result["model_floor_ft"]=interpolate(lambda s:s[0][0])
    for top in (0.,1.,5.,10.,reference*.25/M_PER_FT):
        z=interpolate(lambda s:slope_width(s,top))
        result["limits_ft"][str(top)]=z if np.isfinite(z) else None
    area=shape(2.)[1]
    result["below_minimum"]=shape(data["minimum_ft"])[1]/area
    result["below_low_10"]=shape(data["low_10_ft"])[1]/area
    if not data["support"]:return result
    for h in SURFACES:
        if min(data["left_ft"],data["right_ft"])<=h:continue
        out=result["surfaces"][str(h)]={"model":convey(shape(h))}
        for delta in (0.,-.1,.1):
            if min(data["left_ft"],data["right_ft"])+delta<=h:continue
            out[str(delta)]=convey(wetted(bed,h-delta))
    return result


def main():
    archive=geometry()
    files={}
    inputs=["tp-bathy-"+n+".json" for n in ("small","more","pages1","pages2","fields")]
    for name in inputs:files.update(source(name))
    data=source("tp-bathy-sites.json")
    maps=records()
    g=shapes()
    out={}
    for k,p in data["points"].items():
        j=p["channel"]
        width=maps[j][0]["width_m"]
        _,axes=draw(j,maps,*g)
        values=raw("point-57-"+k,files)
        if not len(values):continue
        dest=out[k]={"channel":j}
        for a in ("native","reduced"):
            r=axes[a]
            splits=profiles(values,p,r,width)
            dest[a]=[]
            for b in splits["bins"]:
                if not b["valid"]:continue
                bed,d=sample(values,p,r,width,b)
                t=table(archive[j],d,bed,width)
                dest[a].append(t)
            print(k,a,len(dest[a]),sum(t["position"]["support"] for t in dest[a]),
                  sum("2.0" in t["surfaces"] for t in dest[a]))
    save("tp-hydro-area.json",normalize(dict(inputs={f:sha(HERE/f) for f in inputs+[
        "tp-bathy-sites.json","tp-hydro-shapes.json","tp-bathy-check.json"]},
        profiles=out,version=sha(Path(__file__)))))


if __name__=="__main__":main()
