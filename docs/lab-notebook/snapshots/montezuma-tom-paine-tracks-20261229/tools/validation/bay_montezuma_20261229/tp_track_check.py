"""Point-connected sounding lines in Tom Paine 185."""
from pathlib import Path
import sys

import numpy as np
import rasterio
import shapely as sh

from axis_profile import shapes,draw,records
from tp_bank_sources import W,DIR
from tp_hydro_section import M_PER_FT,geometry,table,wetted
from tp_sounding_check import source,raw
from node197_geometry import normalize
from marsh import HERE,save,sha


from tp_sweep_check import banks,compare,extract


def support(row,r,center,scale):
    xy=sh.get_coordinates(sh.line_interpolate_point(r,
               np.clip(center+np.array([-scale,0.,scale]),0.,r.length)))
    ax=xy[2]-xy[0]
    ax/=np.linalg.norm(ax)
    n=np.array([-ax[1],ax[0]])
    delta=row[:,1:3]-xy[1]
    x=delta@n
    v=delta@ax
    q=np.stack([x,v],axis=1)
    _,_,vh=np.linalg.svd(q-q.mean(axis=0),full_matrices=False)
    angle=np.degrees(np.arccos(min(abs(vh[0,0]),1.)))
    key=np.rint(x*10).astype(int)
    bed=np.array([(x[key==k].mean(),row[key==k,3].mean()) for k in np.unique(key)])
    signs=np.sign(x[x!=0.])
    strength=np.linalg.svd(q-q.mean(axis=0),compute_uv=False)
    gap=np.diff(bed[:,0]).max() if len(bed)>1 else 100.
    passes=dict(unique=len(bed)>=8 and len(np.unique(row[:,1:3],axis=0))>=8,
             elongated=strength[0]>=4*strength[1],orientation=angle<=30.,straddles=x.min()<0<x.max(),span=np.ptp(x)>=10.65,gap=gap<=4.,
             reverses=np.sum(np.diff(signs)!=0)==1)
    info=dict(n=len(row),points=[int(q) for q in row[:,0]],station=center/r.length,
              position=center,count=len(bed),angle=angle,left_ft=bed[0,1],right_ft=bed[-1,1],
              gap=gap,minimum_ft=row[:,3].min(),low_10_ft=np.quantile(row[:,3],.1),
              support=all(passes.values()),failed=[k for k,v in passes.items() if not v])
    return xy[1],ax,n,info,bed


def unions(points,cut):
    # Use an explicit union routine to keep the memory overhead small.
    labels=np.arange(len(points))
    for i,p in enumerate(points):
        near=np.flatnonzero(np.linalg.norm(points[:i]-p,axis=1)<=cut)
        for j in near:
            if labels[j]!=labels[i]:labels[labels==labels[i]]=labels[j]
    return [labels==i for i in sorted(set(labels))]


def component(row,g,archive,terrain):
    centroid=sh.Point(*row[:,1:3].mean(axis=0))
    ids=[int(q[0]) for q in row]
    item={"points":ids,"samples":{}}
    for name,r in g[185].items():
        if name not in ("native","reduced"):continue
        center=r.project(centroid)
        if name=="native":item.update(position=center,at=center/r.length)
        for scale in (2.,10.65):
            key=name+str(scale)
            record=item["samples"][key]={}
            if not 0.<center<r.length:
                record["stop"]="end"
                continue
            point,a,n,d,bed=support(row,r,center,scale)
            record.update(sample=d)
            if not d["support"]:continue
            ground=banks(terrain,point,a,n,bed)
            record.update(outer=ground,section=compare(archive,d,bed,ground))
    return item


def inspect(values,g,archive,terrain,cut):
    p=sh.points(values[:,1:3])
    inside=np.ones(len(p),dtype=bool)
    for label in ("native","reduced"):
        r=g[185][label]
        at=sh.line_locate_point(r,p)
        d=sh.distance(r,p)
        inside&=(d<=50)&(at>0.)&(at<r.length)
        for j in range(186,195):inside&=d<sh.distance(g[j][label],p)
    rows=values[inside]
    detailed=[]
    excluded=[]
    for ix in unions(rows[:,1:3],cut):
        n=int(ix.sum())
        if n<8:
            excluded.append([int(k) for k in rows[ix,0]])
            continue
        detailed.append(component(rows[ix],g,archive,terrain))
    return dict(available=int(inside.sum()),small=excluded,
               tracks=sorted(detailed,key=lambda y:y["position"]))


def link(family):
    links=[]
    last=-100.
    for track in family[4]["tracks"]:
        u=track["position"]
        if u-last<30.:continue
        last=u
        ids=set(track["points"])
        item={"at":track["at"],"position":u,"components":{}}
        links.append(item)
        items=[]
        for radius in (3,4,5):
            matching=[s for s in family[radius]["tracks"]
                       if len(ids.intersection(s["points"]))>=.8*len(ids)]
            if len(matching)!=1:continue
            rec=matching[0]
            item["components"][radius]=rec["position"]
            items.extend([s["section"] for s in rec["samples"].values() if "section" in s])
        item.update(eligible=len(items),width=len(ids))
        for h in ("2.0","3.0"):
            valid=[s[h] for s in items if "upper" in s[h]]
            primary=len(items)==12
            support=primary and len(valid)==12
            z=dict(direct=primary and all(s[h]["direct"] for s in items),paired=len(valid),
                   exceeds=support and all(q["exceeds"] for q in valid),
                   through=support and all(q["stress_pass"] for q in valid))
            if valid:z.update(minimum_margin=min(t["discrepancy"] for t in valid))
            item[h]=z
        item.update(both=item["2.0"]["exceeds"] and item["3.0"]["exceeds"],
                    stress=item["2.0"]["through"] and item["3.0"]["through"])
    return links


def main():
    f=source("tp-sweep-sources.json")
    values=raw("tp185",f["pages"])
    assert len(values)==302 and np.max(abs(values[:,4]-values[:,3]))<=.01
    axes=shapes()
    maps=records()
    lines={j:draw(j,maps,*axes)[1] for j in range(185,195)}
    archive=geometry()[185]
    terrain=extract(f["terrain"])
    family={k:inspect(values,lines,archive,terrain,k) for k in (3,4,5)}
    links=link(family)
    usable=[t for t in links if t["2.0"]["direct"]]
    high=[t for t in usable if t["3.0"]["paired"]==12]
    both=[t for t in usable if t["both"]]
    stress=[t for t in usable if t["stress"]]
    thirds=sorted(set(int(3*t["at"]) for t in both))
    allowed=len(both)>=3 and len(thirds)==3 and 2*len(high)>=len(usable)
    status=dict(independent=len(links),low=len(usable),high=len(high),both=len(both),stress=len(stress),
                 thirds=thirds,eligible=allowed)
    for x in links:
        print(round(x["position"]),x["width"],x["eligible"],x["2.0"]["direct"],
              x["3.0"]["paired"],x["both"],x["stress"])
    print(status)
    save("tp-track-check.json",normalize(dict(source=sha(HERE/"tp-sweep-sources.json"),
                version=sha(Path(__file__)),status=status,links=links,points=family)))


if __name__=="__main__":main()
