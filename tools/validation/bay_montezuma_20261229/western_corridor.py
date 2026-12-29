"""Use the same six segments at both sampling origins, keeping the hydraulic grid separate."""
import json
import sys
from itertools import groupby
from pathlib import Path
import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString,Point,box,mapping
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from scipy.ndimage import binary_erosion,label

from marsh import HERE,sha,save
from western_tiles import BASE,RES,NX,NY,WORK
from western_xsections import LEVELS,ROUTE
from flow_truth import channels

FT=1200/3937
SPAN=np.arange(-140,141,dtype=float)
XFORM=Transformer.from_crs(26910,6418,always_xy=True)


def prepare(k):
    records=json.loads((WORK/"west-clips.json").read_bytes())
    assert records["metadata_digest"]==sha(WORK/"zone2.json")
    for item in records["forks"].values():assert sha(WORK/item["file"])==item["sha256"]
    geo=channels()
    s,axis=geo[k]
    local=LineString(list(zip(*XFORM.transform(*np.asarray(axis.coords).T))))
    del geo
    # Clip the analysis window to bound memory while processing each reach.
    base=np.array(BASE)
    bounds=np.asarray(local.bounds).reshape(2,2)
    start=base+RES*np.floor(((bounds[0]-base)-153./FT)/RES)
    end=base+RES*np.ceil(((bounds[1]-base)+153./FT)/RES)
    nx,ny=np.rint((end-start)/RES).astype(int)
    to_xy=from_origin(start[0],end[1],RES,RES)
    z=np.full((ny,nx),np.nan,dtype=np.float32)
    for rec in records["tiles"].values():
        path=WORK/rec["file"]
        assert sha(path)==rec["sha256"]
        ai,bi,ci,di=rec["bbox"]
        u,v=np.maximum([ai,bi],start)
        w,t=np.minimum([ci,di],end)
        if u>=w or v>=t:continue
        c,r=map(round,~to_xy*(u,t))
        width,height=int((w-u)/RES),int((t-v)/RES)
        with rasterio.open(path) as src:
            assert src.crs.to_epsg()==6418 and src.shape==(NY,NX) and src.res==(RES,RES)
            np.testing.assert_allclose(src.bounds,rec["bbox"],atol=.1,rtol=0)
            data=src.read(1,window=from_bounds(u,v,w,t,src.transform),masked=True)
            z[r:r+height,c:c+width]=data.filled(np.nan)
            del data
    z*=FT
    z[(z<-15)|(z>30)]=np.nan
    return s,local,z,to_xy,records


def corridor(line,z,xy,width):
    # Connected components through a clipped corridor. A finite disk at
    # either terminus includes the junction without forcing axis centering.
    radius=max(35.,width)/FT
    def mask(g):return rasterize([(mapping(g),1)],out_shape=z.shape,transform=xy,dtype="uint8").astype(bool)
    start=np.where(mask(Point(line.coords[0]).buffer(radius)))
    end=np.where(mask(Point(line.coords[-1]).buffer(radius)))
    rows={}
    for half in (75,40,120):
        inside=mask(line.buffer(half/FT))
        missing=inside&(~np.isfinite(z))
        data=rows[str(half)]=dict(missing=missing.sum(),samples=inside.sum())
        del missing
        for level in LEVELS:
            low=(z<level)&inside
            status=data[str(level)]={}
            for margin in (0,2,4):
                if margin:
                    d=np.arange(-5,6)*FT*RES
                    disk=d[:,None]**2+d[None,:]**2<=margin**2
                    q=binary_erosion(low,structure=disk)
                else:q=low
                cc,_=label(q)
                common=(set(cc[start])&set(cc[end]))-{0}
                status[str(margin)]=len(common)
                del cc,q
    return rows


def crossing(x,z,limit,water):
    hits=[]
    low=np.isfinite(z)&(z<water)
    for state,positions in groupby(range(len(x)),key=lambda i:low[i]):
        if not state:continue
        ix=list(positions)
        a,b=ix[0],ix[-1]
        if abs(x[ix]).min()>limit:continue
        if a<3 or b+3>=len(x):continue
        sides=np.r_[z[a-3:a],z[b+1:b+4]]
        if not np.isfinite(sides).all() or not (sides>=water).all():continue
        hits.append((float(abs(x[ix]).min()),int(a),int(b)))
    if not hits:return None
    _,a,b=min(hits)
    return dict(width_m=float(b-a+1),left_m=x[a],right_m=x[b],lowest_m=z[a:b+1].min())


def survey(s,line,z,xy):
    sections=HERE/"west-transects.json"
    prior=json.loads(sections.read_bytes())["stations"][str(s["id"])]
    positions=np.asarray(prior["hydraulic_m"])
    widths=np.asarray(prior["width_m"])
    L=line.length*FT
    limit=max(s["width_m"]/2,20.)
    out={}
    for offset in (0,25):
        slices=[]
        for d in np.arange(100+offset,L-100+.01,50):
            center=np.asarray(line.interpolate(d/FT).coords[0])
            near=lambda q:np.asarray(line.interpolate((d+q)/FT).coords[0])
            delta=near(17.5)-near(-17.5)
            norm=np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
            points=center[:,None]+norm[:,None]*(SPAN[None,:]/FT)
            col,row=np.floor(~xy*(points[0],points[1])).astype(int)
            assert min(row.min(),col.min())>=0 and row.max()<z.shape[0] and col.max()<z.shape[1]
            stripe=z[row,col]
            record=dict(x_m=d,projected_ft=center.tolist(),valid=np.isfinite(stripe).sum(),levels={})
            for i,h in enumerate(LEVELS):
                model=np.interp(d/L*positions[-1],positions,widths[:,i])
                measured=crossing(SPAN,stripe,limit,h)
                if measured:measured.update(modeled_m=model,ratio=measured["width_m"]/model)
                record["levels"][str(h)]=measured
            slices.append(record)
        summary={}
        for h in LEVELS:
            use=[q["levels"][str(h)] for q in slices if q["levels"][str(h)]]
            a=summary[str(h)]=dict(accepted=len(use),total=len(slices),fraction=len(use)/len(slices))
            if use:
                for key in ("width_m","modeled_m","ratio"):
                    a[key]=np.median([r[key] for r in use])
                a["extent_m"]=[min(r["width_m"] for r in use),max(r["width_m"] for r in use)]
                a["narrowest"]=min((q for q in slices if q["levels"][str(h)]),
                                  key=lambda q:q["levels"][str(h)]["width_m"])["projected_ft"]
        out[str(offset)]=dict(summary=summary,sections=slices)
    test=[d["summary"][str(h)] for d in out.values() for h in (1.,1.5)]
    supported=min(v["fraction"] for v in test)>=.5
    change=None
    if supported:
        if max(v["ratio"] for v in test)<=.85:change="narrower"
        if min(v["ratio"] for v in test)>=1.15:change="wider"
    return out,change


def one(k):
    with rasterio.Env(GDAL_CACHEMAX=4194304):
        s,line,z,xy,info=prepare(k)
        paths=corridor(line,z,xy,s["width_m"])
        results,change=survey(s,line,z,xy)
    score=dict(channel=k,stage_support=paths,transects=results,hypothesis=change,
               map_length_m=line.length*FT,hydraulic_m=s["end_m"],low_m=np.nanmin(z),high_m=np.nanmax(z))
    save(f"corridor-{k}.json",score)
    print(k,change,"primary",paths["75"]["1.5"],"width ratios",
          [[round(v.get("ratio",-1),2) for v in d["summary"].values()] for d in results.values()],flush=True)


def collect():
    proof=json.loads((WORK/"west-clips.json").read_bytes())
    details={k:json.loads((HERE/f"corridor-{k}.json").read_bytes()) for k in ROUTE}
    save("western-links.json",dict(source=proof,sections=sha(HERE/"west-transects.json"),results=details))


if __name__=="__main__":
    if sys.argv[1]=="collect":collect()
    else:
        k=int(sys.argv[1]);assert k in ROUTE
        one(k)
