"""Profile and connectivity checks on DWR static post-construction terrain."""
import json
import numpy as np
from pyproj import Transformer
from scipy.ndimage import label,binary_erosion,median_filter
import rasterio

from marsh import MC,HERE,save,sha
from bradmoor import load_footprint
from design_snap import vectors

USFT=1200/3937
BASE=MC/"registration"
X=np.arange(-200,201)
Y=np.arange(-120,121)


def read_height(key,window,p,basis):
    path=BASE/(key+"-native.tif")
    assert sha(path)==window["sha256"]
    transform=Transformer.from_crs(26910,6418,always_xy=True)
    t,n=basis
    x,y=np.meshgrid(X,Y)
    dx=p[0]+t[0]*x+n[0]*y
    dy=p[1]+t[1]*x+n[1]*y
    with rasterio.Env(GDAL_CACHEMAX=8388608),rasterio.open(path) as src:
        assert src.crs.to_epsg()==6418 and src.count==1 and src.res==(1.,1.)
        np.testing.assert_allclose(src.bounds,window["bbox"],rtol=0,atol=.1)
        assert src.shape==(1600,1600)
        col,row=np.floor(~src.transform*transform.transform(dx,dy)).astype(int)
        assert min(col.min(),row.min())>=0 and max(col.max(),row.max())<1600
        z=src.read(1,masked=True).filled(np.nan)[row,col].astype(float)*USFT
        z[(z<-15)|(z>30)]=np.nan
        meta=dict(bounds=list(src.bounds),crs=6418,nodata=src.nodata,analysis_cells=z.size,
                  valid=np.isfinite(z).sum(),min_m=np.nanmin(z),max_m=np.nanmax(z))
    return z,meta


def low_spans(y,z):
    sections,n=label(y<z)
    out=[]
    for i in range(1,n+1):
        jj=np.flatnonzero(sections==i)
        a,b=X[jj[0]],X[jj[-1]]
        d=dict(start_m=a,end_m=b,width_m=len(jj),low_m=y[jj].min(),crest_m=np.median(y[jj]))
        lower=y[(X<a)&(X>=a-100)]
        upper=y[(X>b)&(X<=b+100)]
        d["central"]=a<=60 and b>=-60
        d["high_banks"]=False
        if min(len(lower),len(upper))>=20 and np.isfinite(lower).all() and np.isfinite(upper).all():
            d["rises_m"]=[np.percentile(u,90)-d["crest_m"] for u in (lower,upper)]
            d["high_banks"]=min(d["rises_m"])>=.5
        d["passes"]=bool(d["central"] and d["high_banks"] and d["width_m"]>=10)
        out.append(d)
    return out


def crossing(z):
    out={}
    for half in (25,40,55):
        y=z[np.abs(Y)<=half].max(axis=0)
        controls={str(x):h if np.isfinite(h) else None for x,h in zip(X,y,strict=True) if x in (-100,0,100)}
        out[str(half)]=dict(controls_m=controls,intervals={str(h):low_spans(y,h) for h in (.5,1.,1.5)})
    primary=out["40"]["intervals"]["1.5"]
    for d in primary:
        d["supported"]=False
        if not d["passes"]:
            continue
        repeat=[]
        for half in ("25","55"):
            for r in out[half]["intervals"]["1.5"]:
                if not r["passes"]:
                    continue
                overlap=min(d["end_m"],r["end_m"])-max(d["start_m"],r["start_m"])+1
                if overlap>=.5*min(d["width_m"],r["width_m"]):
                    repeat.append(half)
        d["repeats"]=repeat
        d["supported"]=bool(repeat)
    return dict(checks=out,passes=any(k["supported"] for k in primary))


def winding(z,p,basis,centers):
    result={}
    for erosion in (5,3):
        mask=binary_erosion(z<1.5,iterations=erosion)
        cut=(abs(X)<=60)[None,:]&(abs(Y)<=40)[:,None]
        regions,_=label(cut&mask)
        connected=(set(regions[Y==-40].ravel())&set(regions[Y==40].ravel()))-{0}
        result[str(erosion)]=dict(count=len(connected),mapped={})
        for tag,q in centers.items():
            delta=q-p
            if np.linalg.norm(delta)>60:
                continue
            u,v=[w@delta for w in basis]
            test=(X[None,:]-u)**2+(Y[:,None]-v)**2<=60**2
            result[str(erosion)]["mapped"][tag]=dict(along_m=u,out_m=v,meets=bool(connected&set(regions[test])))
    return result


def main():
    grid=(BASE/"zone2-log.json")
    sources=json.loads(grid.read_bytes())
    assert sources["service_sha256"]==sha(BASE/"zone2.json")
    assert sources["design_sha256"]==sha(HERE/"design-location.json")
    design=json.loads((HERE/"design-location.json").read_bytes())
    _,at,utm=load_footprint()
    basis=vectors(design,at,utm)
    surveys=json.loads((HERE/"map-comparison.json").read_bytes())
    centers={chr(65+n):np.array([v["ref"]["x"],v["ref"]["y"]]) for n,v in enumerate(surveys)}
    results=dict(sources=sources,spots={})
    fields={}
    for key,d in design["positions"].items():
        p=np.array(d["UTM10"])
        t,n=basis[key]
        z,meta=read_height(key,sources["windows"][key],p,basis[key])
        fields[key]=z
        smooth=median_filter(z,size=3,mode="nearest")
        if not np.isfinite(z).all():
            from scipy.ndimage import binary_dilation
            smooth[binary_dilation(~np.isfinite(z),structure=np.ones((3,3)))]=np.nan
        raw=crossing(z)
        tests=winding(z,p,basis[key],centers)
        alt=crossing(smooth)
        results["spots"][key]=dict(surface=meta,tangent=t.tolist(),outer=n.tolist(),raw=raw,
                                    median=alt,turns=tests)
        main=raw["checks"]["40"]
        print(key,"valid",meta["valid"],"status",raw["passes"],alt["passes"],"controls",main["controls_m"],
              "spans",[(int(v["start_m"]),int(v["end_m"]),bool(v["high_banks"])) for v in main["intervals"]["1.5"]],
              "winding",{x:y["count"] for x,y in tests.items()})
    f=BASE/"surface-fields.npz"
    np.savez_compressed(f,x=X,y=Y,**fields)
    results["analysis_sha256"]=sha(f)
    save("terrain-paths.json",results)


if __name__=="__main__":
    main()
