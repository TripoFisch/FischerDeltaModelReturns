"""Physical signatures of the slough entrance and downstream bends, no calibration."""
from collections import Counter
import hashlib
import json
import sys

import numpy as np
from marsh import HERE, MC, package, save

REACHES=(511,512,513,515,516,517,522)
LEVELS=(.5,1.,1.5)
FT=.3048
PHOTO="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.907,38.055,-121.845,38.099&bboxSR=4326&imageSR=3857&size=1050,948&format=jpg&f=image"


def properties(w,a,p):
    assert w>0 and a>0 and p>0
    return dict(width=w,area=a,perimeter=p,inertia=1/a,
                horizontal=1/(a*a*(a/w)**(4/3)),friction=1/(a*a*(a/p)**(4/3)))


def weighted(sec,weights):
    return {k:np.average([r[k] for r in sec],weights=weights) for k in sec[0]}


def table_section(d,level):
    order=np.argsort(d["elevation"])
    z,w,p,a=[d[k][order]*scale for k,scale in
             (("elevation",FT),("width",FT),("wet_p",FT),("area",FT*FT))]
    keep=np.r_[True,np.diff(z)>1e-6]
    z,w,p,a=[x[keep] for x in (z,w,p,a)]
    assert np.all(np.diff(z)>1e-6) and z[0]<level<=z[-1]
    top=np.interp(level,z,w)
    area=np.trapezoid(np.r_[w[z<level],top],np.r_[z[z<level],level])
    row=properties(top,area,np.interp(level,z,p))
    row["dsm2_supplied_area"]=np.interp(level,z,a)
    return row


def tables():
    import h5py
    result={}
    for c in ("aug19","nov19"):
        folder=package(c)/("run" if c=="aug19" else "20261119T1200Z-asof")
        with h5py.File(folder/"output/hist_fc_mss.h5","r") as h:
            chan=h["hydro/input/channel"][:]
            v=h["hydro/geometry/virtual_xsect"][:]
            for k in REACHES:
                j=list(chan["chan_no"]).index(k)
                rows=v[v["chan_no"]==j+1]
                digest=hashlib.sha256(b"".join(rows[n].tobytes() for n in rows.dtype.names)).hexdigest()
                r=dict(length_m=chan["length"][j]*FT,manning=chan["manning"][j],rows_sha256=digest)
                if c=="nov19":
                    assert all(r[n]==result[str(k)][n] for n in r),(k,r,{n:result[str(k)][n] for n in r})
                    continue
                result[str(k)]=r
                blocks=[rows[rows["vsecno"]==s] for s in sorted(set(rows["vsecno"]))]
                weights=[1]+[4 if i%2 else 2 for i in range(1,len(blocks)-1)]+[1]
                assert len(blocks)%2==1
                r["levels"]={}
                for level in LEVELS:
                    sec=[table_section(d,level) for d in blocks]
                    r["levels"][str(level)]={"mean":weighted(sec,weights),"sections":sec}
    save("marsh-hydraulic-tables.json",result)


def transect(line,d,sample,others):
    import shapely as sh
    start=np.asarray(line.interpolate(d-45).coords[0])
    end=np.asarray(line.interpolate(d+45).coords[0])
    v=(end-start)/np.linalg.norm(end-start)
    offset=np.arange(-550.,551.,5.)
    xy=np.asarray(line.interpolate(d).coords[0])+np.outer(offset,[-v[1],v[0]])
    z=sample(xy)
    # Reject a wet trace crossing a different mapped axis' nearest region.
    points=sh.points(xy)
    cross=sh.distance(points,others)<sh.distance(points,line)
    rows={}
    for level in LEVELS:
        can=(z<level)&np.isfinite(z)&~cross
        mid=len(z)//2
        if not can[mid]:
            rows[str(level)]="center unsupported"
            continue
        lo=hi=mid
        while lo>0 and can[lo-1]:
            lo-=1
        while hi+1<len(can) and can[hi+1]:
            hi+=1
        if lo==0 or hi+1==len(can):
            rows[str(level)]="open edge"
            continue
        side=np.array([lo-1,hi+1])
        if not np.isfinite(z[side]).all() or np.any(cross[side] & (z[side]<level)):
            rows[str(level)]="other channel or gap"
            continue
        depth=level-z[lo:hi+1]
        bed=np.r_[0.,depth,0.]
        p=np.sum(np.hypot(np.diff(bed),np.r_[2.5,np.full(len(depth)-1,5.),2.5]))
        rows[str(level)]=properties(5*len(depth),5*np.sum(depth),p)
    return rows


def cut():
    import rasterio
    import shapely as sh
    from pyproj import Transformer
    from flow_truth import ROOT,channels
    from west_geometry import DEM_SHA,EXTRACT_SHA,digest,terrain
    assert digest(ROOT/"dem.zip")==DEM_SHA and digest(ROOT/"extract.zip")==EXTRACT_SHA
    axes=channels()
    wgs=Transformer.from_crs(26910,4326,always_xy=True).transform
    archive=dict(dem_sha=DEM_SHA,extract_sha=EXTRACT_SHA,aerial=PHOTO,reaches={})
    with rasterio.open("zip://"+str(ROOT/"dem.zip")+"!dem_delta_10m_20250312.tif") as dem:
        assert dem.crs.to_epsg()==26910
        for k in REACHES:
            s,line=axes[k]
            other=sh.union_all([l for j,(_,l) in axes.items() if j!=k and line.distance(l)<1200])
            sample=terrain(dem,line,320,[wgs(*line.coords[0])])
            cuts=[]
            for d in np.arange(100.,line.length-99.,50.):
                cuts.append(dict(d=d,sections=transect(line,d,sample,other)))
            r=archive["reaches"][str(k)]=dict(axis_m=line.length,nominal_width=s["width_m"],cuts=cuts)
            if k==511:
                widths=[row["sections"]["1.0"] for row in cuts]
                for j in range(len(widths)-3):
                    if all(isinstance(x,dict) and x["width"]<2*s["width_m"] for x in widths[j:j+4]):
                        start=cuts[j]["d"]
                        r.update(narrow_m=start,mouth_wgs84=wgs(*line.interpolate(start).coords[0]))
                        break
                assert "narrow_m" in r
            print(k,len(cuts),flush=True)
    save("marsh-transects.json",archive)


def summarize():
    cuts=json.loads((HERE/"marsh-transects.json").read_bytes())["reaches"]
    tables=json.loads((HERE/"marsh-hydraulic-tables.json").read_bytes())
    out={}
    for key,r in cuts.items():
        L=tables[key]["length_m"]
        start=r.get("narrow_m",0.)
        result=out[key]=dict(length=L,axis_m=r["axis_m"],start_m=start,
                             narrow_m=r["axis_m"]-start,levels={})
        for lev in ("1.0","0.5","1.5"):
            sec=[c["sections"][lev] for c in r["cuts"] if c["d"]>=start]
            valid=[s for s in sec if isinstance(s,dict)]
            table=tables[key]["levels"][lev]["mean"]
            record=result["levels"][lev]=dict(valid=len(valid),invalid=dict(Counter(s for s in sec if isinstance(s,str))),
                                              fraction=len(valid)*50/L,table=table,metrics={})
            assert len(valid)>0
            for name in valid[0]:
                vec=np.sort([s[name] for s in valid])
                i=len(vec)//4
                common=vec[i:len(vec)-i]
                ratios=np.array([vec.mean(),common.mean(),vec[:-1].mean()])/table[name]
                record["metrics"][name]=dict(mean=vec.mean(),quartiles=np.quantile(vec,[.25,.5,.75]).tolist(),
                                              ratios_mean_middle_dropmax=ratios.tolist(),
                                              stable=np.all(ratios>1) or np.all(ratios<1))
        m=result["levels"]["1.0"]
        print(key,round(result["narrow_m"]),round(m["fraction"],2),{k:round(s["ratios_mean_middle_dropmax"][0],2) for k,s in m["metrics"].items()})
    save("marsh-sections.json",out)


if __name__=="__main__":
    dict(tables=tables,cut=cut,summarize=summarize)[sys.argv[1]]()
