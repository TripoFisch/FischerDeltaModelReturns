"""Independent dry-land bounds for complete sounding lines in Tom Paine 185."""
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


def extract(ref):
    p=DIR/ref["file"]
    assert sha(p)==ref["sha256"]
    with rasterio.Env(GDAL_CACHEMAX=8388608),rasterio.open(p) as d:
        assert d.shape==(ref["height"],ref["width"])
        assert d.crs.to_epsg()==6420 and d.count==1
        np.testing.assert_allclose(d.bounds,ref["bbox"],rtol=0,atol=.1)
        np.testing.assert_allclose(d.res,[1.,1.],rtol=0,atol=.0001)
        img=d.read(1)
        img[np.abs(img)>200]=np.nan
        return ~d.transform,img


def support(row,r,center):
    xy=sh.get_coordinates(sh.line_interpolate_point(r,
               np.clip(center+np.array([-2.,0.,2.]),0.,r.length)))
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
    gap=np.diff(bed[:,0]).max() if len(bed)>1 else 100.
    passes=dict(unique=len(bed)>=8 and len(np.unique(row[:,1:3],axis=0))>=8,
             orientation=angle<=30.,straddles=x.min()<0<x.max(),span=np.ptp(x)>=10.65,gap=gap<=4.,
             reverses=np.sum(np.diff(signs)!=0)==1)
    info=dict(n=len(row),points=[int(q) for q in row[:,0]],station=center/r.length,
              position=center,count=len(bed),angle=angle,left_ft=bed[0,1],right_ft=bed[-1,1],
              gap=gap,minimum_ft=row[:,3].min(),low_10_ft=np.quantile(row[:,3],.1),
              support=all(passes.values()),failed=[k for k,v in passes.items() if not v])
    return xy[1],ax,n,info,bed


def banks(terrain,center,ax,n,bed):
    inverse,img=terrain
    x=np.arange(-164,165)
    rays=center+M_PER_FT*(n*x[:,None]+np.array([-3.,0.,3.])[:,None,None]*ax)
    col,row=np.floor(inverse*W.transform(*rays.transpose(2,0,1))).astype(int)
    assert min(row.min(),col.min())>=0 and row.max()<img.shape[0] and col.max()<img.shape[1]
    z=img[row,col]
    q={"x":(bed[[0,-1],0]/M_PER_FT).tolist()}
    if not np.all(np.isfinite(z)):return dict(q,stop="terrain missing")
    for tag,line in (("point",z[1]),("median",np.median(z,axis=0))):
        widths=q[tag]=[]
        below=(x>=q["x"][0])&(x<=q["x"][1])
        if np.any(np.lib.stride_tricks.sliding_window_view(line[below]>5.3,5).all(axis=1)):
            return dict(q,stop="possible crossing")
        for bank,sign in zip(q["x"],(-1,1)):
            legal=sign*(x-bank)>=0.
            high=legal&(line>5.3)
            index=np.flatnonzero(np.lib.stride_tricks.sliding_window_view(high,5).all(axis=1))
            if not len(index):return dict(q,stop="no high land")
            location=x[index[-1]+4] if sign<0 else x[index[0]]
            widths.append(location)
    width=[np.ptp(q[k]) for k in ("point","median")]
    if max(width)>min(width)*1.2:return dict(q,stop="width disagreement")
    ext=[]
    for j,sign in enumerate((-1,1)):
        extent=max(sign*(q[k][j]-q["x"][j]) for k in ("point","median"))
        ext.append(extent+2./M_PER_FT)
    return dict(q,added_width=ext)


def compare(archive,meta,bed,outside):
    neutral=dict(meta,left_ft=6.,right_ft=6.)
    ref=table(archive,neutral,bed,21.3)
    result={}
    for level in (2.,2.2,3.,5.):
        data=ref["surfaces"][str(level)]
        a=data["model"][1]
        floor=min(meta["left_ft"],meta["right_ft"])
        safe=floor>level+.1
        ext="added_width" in outside and level==3.
        low=min(data[str(dx)][1] for dx in (-.1,0.,.1))
        item=result[str(level)]=dict(model=data["model"],endpoint_ft=floor,
                  lower=low,direct=safe,central=data["0.0"] if floor>level else None)
        if not safe and not ext:continue
        if safe:
            upper=stress=max(data[str(dx)][1] for dx in (-.1,0.,.1))
        else:
            width=sum(outside["added_width"])
            known=data["-0.1"][1]
            upper=known+width*max(level-floor+.1,0.)
            stress=known+width*max(level-meta["minimum_ft"]+.1,0.)
        item.update(upper=upper,stress=stress,discrepancy=1.-upper/a,exceeds=1.-upper/a>.10,
                    stress_pass=1.-stress/a>.1)
    return result


def survey(ref,terrain,archive,values,axes,name,shift):
    x=sh.points(values[:,1:3])
    r=axes[185][name]
    dst=sh.distance(x,r)
    at=sh.line_locate_point(r,x)
    keep=(dst<=50.)&(at>0.)&(at<r.length)
    for j in range(186,195):
        keep&=dst<sh.distance(x,axes[j][name])
    bands=np.floor((at-shift)/10).astype(int)
    results=[]
    for i in sorted(np.unique(bands[keep])):
        pick=(bands==i)&keep
        if pick.sum()<8:continue
        s=shift+i*10+5
        if s<=0 or s>=r.length:continue
        center,axis,n,meta,bed=support(values[pick],r,s)
        item={"sample":meta}
        results.append(item)
        if not meta["support"]:continue
        grounds=banks(terrain,center,axis,n,bed)
        item.update(outer=grounds,section=compare(archive,meta,bed,grounds))
    return results


def link(allrows):
    groups={}
    for label,rows in allrows.items():
        groups[label]=[v for v in rows if "section" in v]
    results=[]
    last=-100
    for q in groups["native0"]:
        at=q["sample"]["position"]
        if at-last<30.:continue
        last=at
        ids=set(q["sample"]["points"])
        sample=dict(at=at,station=q["sample"]["station"],links={})
        results.append(sample)
        chosen=[]
        for label,rows in groups.items():
            hits=[]
            for j,z in enumerate(rows):
                offset=abs(at-z["sample"]["position"])
                overlap=len(ids.intersection(z["sample"]["points"]))
                if offset<=15 or overlap:hits.append((-overlap,offset,j))
            if not hits:continue
            neg,gap,index=min(hits)
            m=rows[index]
            sample["links"][label]=[m["sample"]["position"],-neg]
            chosen.append(m["section"])
        def every(h,k):
            return len(chosen)==4 and all(t[h].get(k,False) for t in chosen)
        for h in ("2.0","3.0"):
            metrics={k:every(h,k) for k in ("direct","exceeds","stress_pass")}
            metrics["bounded"]=len(chosen)==4 and all("upper" in t[h] for t in chosen)
            metrics["ratios"]=[t[h].get("discrepancy") for t in chosen]
            sample[h]=metrics
        sample.update(both=all(sample[h]["exceeds"] for h in ("2.0","3.0")),
            low=sample["2.0"]["direct"],robust=all(sample[h]["stress_pass"] for h in ("2.0","3.0")))
    return results


def main():
    ref=source("tp-sweep-sources.json")
    data=raw("tp185",ref["pages"])
    assert np.max(abs(data[:,4]-data[:,3]))<=.01
    assert len(np.unique(data[:,0]))==len(data)
    assert len(np.unique(data[:,1:3],axis=0))==len(data)
    g=shapes()
    maps=records()
    axes={j:draw(j,maps,*g)[1] for j in range(185,195)}
    archive=geometry()[185]
    terrain=extract(ref["terrain"])
    out={a+str(s):survey(ref,terrain,archive,data,axes,a,s) for a in ("native","reduced") for s in (0,5)}
    linked=link(out)
    valid=[q for q in linked if q["low"]]
    passed=[q for q in linked if q["both"]]
    direct=sum(q["3.0"]["direct"] for q in valid)
    complete=sum(q["3.0"]["bounded"] for q in valid)
    thirds=sorted(set(int(3*q["station"]) for q in passed))
    counts=dict(low=len(valid),direct=direct,supported=complete,exceeds=len(passed),
            stress=sum(q["robust"] for q in passed),thirds=thirds,
            reach_test=(len(passed)>=3 and 2*complete>=len(valid) and len(thirds)==3))
    print(counts)
    for q in linked:
        print(q["at"],q["low"],q["3.0"]["bounded"],q["both"],q["robust"])
    save("tp-sweep-check.json",normalize(dict(inputs=sha(HERE/"tp-sweep-sources.json"),
         version=sha(Path(__file__)),results=out,matched=linked,counts=counts)))


if __name__=="__main__":main()
