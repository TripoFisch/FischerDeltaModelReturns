"""Terrain checks along the frozen aerial traces. No submerged depth is inferred."""
import gc
import json
from itertools import groupby

import numpy as np
import shapely as sh
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.ndimage import label,distance_transform_edt

from chadbourne_lidar import FILE,TRACE,REG,FT,WORK,sha,save,locations,project,AERIAL

LEVELS=(.5,1.,1.5)
MARGINS=(0.,1.,2.,4.)
CLOSED=4   # over one metre of higher land
STEPS=np.arange(-198,199)*FT
DISK=10.


def read():
    meta=json.loads(FILE.read_bytes())
    assert meta["sources"]==dict(trace=sha(TRACE),plan=sha(REG),aerial=sha(AERIAL),scene=sha(WORK/"zone2.json"))
    dx,dy=meta["dx"],meta["dy"]
    z=np.full((2*dy,2*dx),np.nan,dtype=np.float32)
    x,y=meta["origin"]
    assert len(meta["tiles"])==4
    with rasterio.Env(GDAL_CACHEMAX=4_000_000,GDAL_NUM_THREADS="1"):
        for j in range(2):
            for i in range(2):
                part=meta["tiles"][f"chad-{i}-{j}"]
                p=WORK/part["file"]
                assert sha(p)==part["sha256"]
                with rasterio.open(p) as f:
                    assert f.crs.to_epsg()==6418 and f.res==(1.,1.) and f.shape==(dy,dx)
                    np.testing.assert_allclose(f.bounds,[x+i*dx,y+j*dy,x+(i+1)*dx,y+(j+1)*dy],atol=.001,rtol=0.)
                    a=f.read(1,masked=True)
                    assert a.dtype=="float32"
                    z[(1-j)*dy:(2-j)*dy,i*dx:(i+1)*dx]=a.filled(np.nan)
    z*=FT
    z[(z < -15)|(z>30)]=np.nan
    seams={}
    for key,t in (("horizontal",z),("vertical",z.T)):
        n=len(t)//2
        d=abs(t[n]-t[n-1])
        seams[key]=dict(median=float(np.nanmedian(d)),p90=float(np.nanpercentile(d,90)),missing=(~np.isfinite(d)).sum())
    return z,from_origin(x,y+2*dy,1.,1.),seams


def sample(points,z,affine):
    q,r=(~affine)*np.asarray(points).T
    i,j=np.floor(q).astype(int),np.floor(r).astype(int)
    assert i.min()>=0 and j.min()>=0 and i.max()<z.shape[1] and j.max()<z.shape[0]
    return z[j,i]


def span(center,direction,z,T,h):
    d=direction/np.linalg.norm(direction)
    probe=center+np.outer(STEPS/FT,d)
    v=sample(probe,z,T)
    wet=v<h
    options=[]
    for ok,indices in groupby(range(len(v)),key=lambda j:wet[j]):
        if not ok:continue
        ids=list(indices)
        a,b=ids[0],ids[-1]
        if a<CLOSED or b+CLOSED>=len(v):continue
        edge=np.r_[v[a-CLOSED:a],v[b+1:b+CLOSED+1]]
        if not np.all(edge>=h):continue
        options.append(dict(width=(b-a+1)*FT,min_distance=min(abs(STEPS[ids])),
               midpoint=.5*(STEPS[a]+STEPS[b]),minimum=float(v[a:b+1].min())))
    best=min(options,key=lambda v:v["min_distance"]) if options else None
    good=bool(best and best["min_distance"]<=4.)
    return dict(center=float(v[len(v)//2]) if np.isfinite(v[len(v)//2]) else None,
                detected=len(options),accepted=good,closest=best)


def section(line,s,z,T,h):
    a=np.array(line.interpolate(max(0.,s-6.)/FT).coords[0])
    b=np.array(line.interpolate(min(line.length*FT,s+6.)/FT).coords[0])
    p=np.array(line.interpolate(s/FT).coords[0])
    return dict(at=s,**span(p,np.array([a[1]-b[1],b[0]-a[0]]),z,T,h))


def vector(points):
    t=np.diff(points,axis=0)
    t=t/np.linalg.norm(t,axis=1)[:,None]
    angles=np.arctan2(t[:-1,0]*t[1:,1]-t[:-1,1]*t[1:,0],np.sum(t[:-1]*t[1:],axis=1))
    return dict(total_turn_rad=abs(angles).sum(),absolute_net=abs(angles.sum()),
                   width_free_vector_cost=np.sum(np.diff(t,axis=0)**2),maximum=np.degrees(max(abs(angles))))


def widths(line,z,T,h):
    rows={}
    for step in (15.,22.5):
        tests=[section(line,s,z,T,h) for s in np.arange(step,line.length*FT-10.,15.)]
        x=[r["closest"]["width"] for r in tests if r["accepted"]]
        rows[str(step)]=dict(total=len(tests),closed=len(x),median=np.median(x) if x else None,
                  min_width=min(x) if x else None,multiple=sum(r["detected"]>1 for r in tests),sections=tests)
    return rows


def geometry(name,paths,T,shape):
    link=paths[name]
    alt=paths["south" if name=="north" else "north"]
    def mask(g):
        return rasterize([(sh.geometry.mapping(g),1)],out_shape=shape,transform=T,dtype="uint8").astype(bool)
    trace=mask(link.buffer(25./FT))
    other=mask(alt.buffer(25./FT))
    own=trace.copy()
    west,east=sh.Point(link.coords[0]),sh.Point(link.coords[-1])
    shared=mask(west.buffer(20./FT)|east.buffer(20./FT))
    jj,ii=np.where(trace&other&~shared)
    # Limit memory used in the high-precision overlap calculation.
    for s in range(0,len(jj),40000):
        j,i=jj[s:s+40000],ii[s:s+40000]
        points=sh.points(*((T)*(i+.5,j+.5)))
        own[j,i]=sh.distance(points,link)<sh.distance(points,alt)
    def cut(s):
        p=np.array(link.interpolate(s/FT).coords[0])
        u=p-np.array(link.interpolate((s-2.)/FT).coords[0])
        v=np.array([-u[1],u[0]])/np.linalg.norm(u)*15./FT
        return np.where(mask(sh.LineString([p-v,p+v]).buffer(.7)))
    ends=(np.where(mask(west.buffer(DISK/FT))),np.where(mask(east.buffer(DISK/FT))))
    cuts=(cut(10.),cut(link.length*FT-10.))
    return own,trace,ends,cuts


def clearance(wet):
    # Exact through 4 m. A fifteen-pixel halo is larger than the
    # maximum eroded radius, so each chunk sees all relevant land.
    steps=np.zeros(wet.shape,dtype=np.uint8)
    for j in range(0,len(wet),96):
        before=max(0,j-15)
        end=min(len(wet),j+96)
        area=wet[before:end+15]
        if not area.any():continue
        a=distance_transform_edt(area)[j-before:end-before]*FT
        steps[j:end]=np.searchsorted(MARGINS,a,side="left")
    return steps


def passage(clear,ends,cuts):
    paths={}
    def connected(groups, a, b):
        return len((set(groups[a])&set(groups[b]))-{0})
    for i,r in enumerate(MARGINS):
        groups,_=label(clear>i)
        paths[str(r)]=dict(ends=connected(groups, *ends),inside=connected(groups, *cuts))
        del groups
    return paths


def original(axes):
    data=json.loads(AERIAL.read_bytes())
    checks={}
    for k,r in data["native_axes"].items():
        p=sh.LineString(project(r["xy"]))
        s={}
        for name,line in axes.items():
            at=np.arange(20.,line.length*FT-20.,2.)
            q=sh.line_interpolate_point(line,at/FT)
            distances=sh.distance(q,p)*FT
            s[name]=dict(axis_gap_median_m=np.median(distances),inside_10m=np.mean(distances<10.),
                         inside_4m=np.mean(distances<4.),inside_20m=np.mean(distances<20.))
        checks[k]=s
    return checks


def trial(key,paths,T,z):
    line=paths[key]
    out=dict(length=line.length*FT,**vector(np.asarray(line.coords)),levels={})
    own,tr,ends,cuts=geometry(key,paths,T,z.shape)
    out.update(shared_rejected=(tr&~own).sum(),missing=(own&~np.isfinite(z)).sum())
    for h in LEVELS:
        low=z<h
        allroutes=passage(clearance(tr&low),ends,cuts)
        direct=passage(clearance(own&low),ends,cuts)
        out["levels"][str(h)]=dict(sections=widths(line,z,T,h),direct=direct,
                       shared=allroutes)
        print(key,h,direct,flush=True)
    return out


def main():
    z,T,seams=read()
    p=locations()
    paths={k:sh.LineString(p[k]) for k in ("north","south")}
    trace=json.loads(TRACE.read_bytes())
    external={}
    for k,point in enumerate(p["crossing"]):
        ref=trace["crossing"][k]
        bank=project(np.array(ref)+np.array(trace["along_bank"])*30.)[0]-point
        external[str(k)]={str(h):span(point,bank,z,T,h) for h in LEVELS}
    r=dict(tiles=sha(FILE),trace=sha(TRACE),units="metres",seams=seams,
           represented=original(paths),crossing=external,arms={})
    with rasterio.Env(GDAL_CACHEMAX=4_000_000,GDAL_NUM_THREADS="1"):
        for key in paths:
            r["arms"][key]=trial(key,paths,T,z)
            gc.collect()
    r["wet_screen"]=all(all(a["levels"][str(h)]["direct"]["1.0"].values())
                     for a in r["arms"].values() for h in (1.,1.5))
    save("chadbourne-support.json",r)


if __name__=="__main__":main()
