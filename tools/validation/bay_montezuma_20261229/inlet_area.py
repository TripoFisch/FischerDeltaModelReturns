"""Connected-area experiment with source-verified DWR terrain and bank masks."""
import json
import math
import sys

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from scipy import ndimage as ndi
from shapely.geometry import Polygon

from fetch_terrain import WORK
from marsh import HERE,save,sha

USFT=1200/3937
ACRE=4046.8564224
SCALES=(6,4,8)
NAMES=("central","contracted","expanded","narrow")
LEVELS=np.round(np.arange(-5,21)/10.,1)


def terrain(step):
    source=json.loads((WORK/"inlet-terrain.json").read_bytes())
    assert source["mask"]==sha(HERE/"inlet_marks.py") and source["axis"]==sha(HERE/"east_origin.py")
    assert source["zone2"]==sha(WORK/"zone2.json")
    ref=source["files"][str(step)]
    fp=WORK/ref["path"]
    assert sha(fp)==ref["sha256"]
    with rasterio.Env(GDAL_CACHEMAX=8388608),rasterio.open(fp) as f:
        assert f.crs.to_epsg()==6418 and f.count==1
        np.testing.assert_allclose(f.bounds,source["bbox"],rtol=0,atol=.1)
        np.testing.assert_allclose(f.res,[step]*2,rtol=0,atol=.001)
        assert list(f.shape)==ref["shape"]
        z=f.read(1,masked=True).filled(np.nan)
        T=f.transform
    z*=USFT
    z[(z< -15)|(z>30)]=np.nan
    envelope=Polygon(source["envelope"])
    road=Polygon(source["east"])
    assert envelope.is_valid and road.is_valid
    def covered(p):
        return geometry_mask([p],z.shape,T,invert=True)
    domain={k:covered(envelope.buffer(d/USFT)) for k,d in
            [("central",0),("contracted",-10),("expanded",10)]}
    domain["road"]=covered(road)
    valid=np.isfinite(z)
    for m in domain.values():
        assert valid[m].mean()>=.99 and not (m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any())
    xy={k:(~T)*tuple(x) for k,x in source["controls"].items()}
    return source,z,domain,xy


def nearest(mask,p,dx):
    x,y=p
    i,j=math.floor(y),math.floor(x)
    assert 0<=i<len(mask) and 0<=j<mask.shape[1]
    if mask[i,j]:return (i,j)
    d=math.ceil(10/dx)+1
    assert i>=d and j>=d
    yy,xx=np.nonzero(mask[i-d:i+d+1,j-d:j+d+1])
    if not len(yy):return None
    yy+=i-d
    xx+=j-d
    distance=np.hypot(xx+.5-x,yy+.5-y)*dx
    k=int(np.argmin(distance))
    return (int(yy[k]),int(xx[k])) if distance[k]<=10 else None


def curve(z,m,xy,dx,narrow=False,road=False):
    center="road_inside" if road else "inlet"
    edge=m&~ndi.binary_erosion(m)
    if narrow:
        d=math.ceil(5/dx)
        ix=np.arange(-d,d+1)
        kernel=(ix[:,None]**2+ix[None,:]**2)*dx**2<=25.
    result=[]
    prior=0.
    integrated=0.
    maps={}
    for k,level in enumerate(LEVELS):
        raw=m&(z<=level)
        test=ndi.binary_erosion(raw,kernel) if narrow else raw
        seed=nearest(test,xy[center],dx)
        if seed is not None:
            index,count=ndi.label(test)
            assert index[seed]>0
            use=index==index[seed]
            if narrow:use=raw&ndi.binary_dilation(use,kernel)
        else:use=np.zeros_like(raw)
        area=float(np.sum(use)*dx**2)
        assert area+1e-5>=prior, "changing seed selects unrelated basin"
        if k:integrated+=.05*(prior+area)
        prior=area
        support={key:nearest(use,pt,dx) is not None for key,pt in xy.items()}
        row=dict(level=level,seed=None if seed is None else list(seed),connected_m2=area,
                 low_m2=np.sum(raw)*dx*dx,low_isolated_m2=np.sum(raw&~use)*dx*dx,
                 touches_boundary=int(np.sum(edge&use)),probe=support,
                 volume_since_low_m3=integrated,above_footprint=area>630*ACRE)
        if road:
            row["road_crossed"]=support["road_inside"] and support["road_outside"]
        result.append(row)
        if not road and not narrow and level in (.5,1.,1.5):
            maps[str(level)]=(raw.astype(np.uint8)+use.astype(np.uint8))
    return result,maps


def study(step):
    source,z,domain,xy=terrain(step)
    dx=step*USFT
    base=domain["central"]
    vals,counts=np.unique(z[base&np.isfinite(z)],return_counts=True)
    flats=[dict(m=vals[i],area_m2=counts[i]*dx**2) for i in counts.argsort()[-10:][::-1]
           if counts[i]>base.sum()*.001]
    r=dict(source=source,dx_m=dx,coverage=float(np.isfinite(z[base]).mean()),
           masks_m2={k:v.sum()*dx**2 for k,v in domain.items()},
           flat_levels=flats,curves={})
    for name in (*NAMES,"road"):
        curve_rows,graph=curve(z,domain["central" if name=="narrow" else name],xy,dx,
                               narrow=name=="narrow",road=name=="road")
        r["curves"][name]=curve_rows
        actual=[(x["level"],round(x["connected_m2"]/ACRE,1),x["probe"]["road_outside"])
                for x in curve_rows if x["level"] in (.5,1.,1.5)]
        print(step,name,actual,flush=True)
        if name=="central" and step==6:
            np.savez_compressed(WORK/"inlet-central.npz",base=base,**graph)
    save("inlet-area-"+str(step)+".json",r)


def report():
    data={s:json.loads((HERE/("inlet-area-"+str(s)+".json")).read_bytes()) for s in SCALES}
    scores={}
    reliable=True
    for level in (1.,1.5):
        def grab(s,k):return next(x for x in data[s]["curves"][k] if x["level"]==level)
        primary=grab(6,"central")["connected_m2"]
        values=[{"step":s,"mask":name,"ratio":grab(s,name)["connected_m2"]/primary,
             "road":grab(s,"road")["road_crossed"],"probes":grab(s,name)["probe"],
             "over":grab(s,name)["above_footprint"]} for s in SCALES for name in NAMES]
        test=all(abs(x["ratio"]-1)<=.1 and not x["over"] and x["probes"]["inlet"]
                 for x in values if x["mask"] in ("central","narrow"))
        reliable &= test
        scores[str(level)]=dict(base_m2=primary,within_limit=test,rows=values)
    save("inlet-stability.json",dict(agreement=reliable,levels=scores))
    print("Within spatial tolerance",reliable)


if __name__=="__main__":
    if sys.argv[1]=="report":report()
    else:
        step=int(sys.argv[1])
        assert step in SCALES
        study(step)
