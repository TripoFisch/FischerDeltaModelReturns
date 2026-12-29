"""Trace and test a clearance-weighted route without using observation values."""
from heapq import heappush,heappop
import json
import math
import sys
import numpy as np
from scipy.ndimage import distance_transform_edt,label
from shapely.geometry import Point,LineString,mapping
from rasterio.features import rasterize
import rasterio
from pyproj import Transformer

from marsh import HERE,MC,save,sha
from western_marks import POINTS
from western_corridor import FT,RES,prepare
from turning_costs import curves,cost

TESTS={"center":(75.,2),"broad":(120.,2),"linear":(75.,1)}
SEPARATION=RES*FT
OUT=MC/"registration"
TO_UTM=Transformer.from_crs(6418,26910,always_xy=True)
TO_XY=Transformer.from_crs(4326,6418,always_xy=True)


def photo(k):
    data=json.loads((HERE/"western-banks.json").read_bytes())
    selected={}
    for j,(n,p) in enumerate(POINTS):
        if n!=k:continue
        q=data["places"]["slough-check-"+str(j)]
        assert q["sha256"]==sha(OUT/q["file"]) and q["height"]==q["width"]==800
        a,b,c,d=q["bbox"]
        assert c-a==d-b==2000
        selected[j]=[Point(a+x*2.5,d-y*2.5) for x,y in p]
    return selected


def geometry(k):
    model=json.loads((HERE/"west-transects.json").read_bytes())["stations"][str(k)]
    return np.median(np.asarray(model["width_m"])[:,1])


def stripcost(wet,width,power):
    # Restrict temporary EDT buffers to a 40-row strip. Distances within
    # 150 m of either bank already exceed half the broadest corridor.
    out=np.zeros(wet.shape,np.float32)
    for j in range(0,len(out),40):
        e=min(len(out),j+40)
        low=max(0,j-165)
        hi=min(len(out),e+165)
        field=distance_transform_edt(wet[low:hi])[j-low:e-low]
        amt=(.5*width/(SEPARATION*np.maximum(1.,field)))**power
        out[j:e]=(1.+amt)*wet[j:e]
    return out


def endpoint(pt,xy,cost):
    x,y=~xy*pt
    j,i=int(y),int(x)
    c=cost[j-40:j+41,i-40:i+41]
    rows,cols=np.nonzero(c)
    radius=np.hypot(rows+j-40+.5-y,cols+i-40+.5-x)*SEPARATION
    rank=np.where(radius<=35.,radius+SEPARATION*c[rows,cols],np.inf)
    m=rank.argmin()
    assert rank[m]<np.inf
    return (int(rows[m]+j-40),int(cols[m]+i-40)),float(radius[m])


def solve(cost,start,end):
    n=cost.shape[1]
    m=int(cost.size)
    speed=memoryview(cost.ravel())
    assert not cost[[0,-1]].any() and not cost[:,[0,-1]].any()
    # A* unit-length lower bound. A route must be wet on both sides of
    # a diagonal step. The whole trial still requires four-neighbor access.
    source=int(start[0]*n+start[1])
    target=int(end[0]*n+end[1])
    previous=memoryview(np.full(m,-1,np.int32))
    effort=memoryview(np.full(m,np.inf,np.float64))
    pending=[(0.,0.,source)]
    effort[source]=0.
    delta=((1,0,0,1.),(-1,0,0,1.),(n,0,0,1.),(-n,0,0,1.),
           (n+1,n,1,math.sqrt(2)),(n-1,n,-1,math.sqrt(2)),
           (-n+1,-n,1,math.sqrt(2)),(-n-1,-n,-1,math.sqrt(2)))
    while pending:
        _,g,u=heappop(pending)
        if g>effort[u]:continue
        if u==target:break
        for d,p,q,scale in delta:
            v=u+d
            if not speed[v]:continue
            if p and (not speed[u+p] or not speed[u+q]):continue
            new=g+.5*(speed[v]+speed[u])*scale
            if new>=effort[v]:continue
            effort[v]=new
            previous[v]=u
            i,j=divmod(v,n)
            heappush(pending,(new+math.hypot(end[0]-i,end[1]-j),new,v))
    assert effort[target]<math.inf
    path=[target]
    while path[-1]!=source:
        v=previous[path[-1]]
        assert v!=-1
        path.append(v)
    return np.divmod(path[::-1],n),effort[target]*SEPARATION


def trace(k,mode):
    half,power=TESTS[mode]
    with rasterio.Env(GDAL_CACHEMAX=4194304):
        s,line,z,xy,info=prepare(k)
        corridor=rasterize([(mapping(line.buffer(half/FT)),1)],out_shape=z.shape,transform=xy,dtype="uint8")
        wet=(z<1.5)&(corridor>0)
        del z,corridor
        penalty=stripcost(wet,s["width_m"],power)
    start,ds=endpoint(line.coords[0],xy,penalty)
    end,de=endpoint(line.coords[-1],xy,penalty)
    comp,_=label(wet)
    assert comp[start]==comp[end] and comp[start]>0
    del comp,wet
    (rows,cols),travel=solve(penalty,start,end)
    xs,ys=xy*(cols+.5,rows+.5)
    original=LineString(list(zip(xs,ys)))
    # Natural endpoints stay identical on the angle calculation.
    selected=LineString([line.coords[0],*original.coords,line.coords[-1]])
    f=OUT/f"path-{k}-{mode}.npz"
    np.savez_compressed(f,x=xs,y=ys)
    return selected,dict(hash=sha(f),at_start_m=ds,at_end_m=de,effort=travel,
                         start=list(start),end=list(end),cells=len(xs),length_m=original.length*FT)


def summarize(k,line):
    pics=photo(k)
    distances={str(n):[p.distance(line)*FT for p in points] for n,points in pics.items()}
    q=np.concatenate(list(distances.values()))
    result=dict(length_m=line.length*FT,offsets_m=distances,p50=np.median(q),p90=np.quantile(q,.9))
    w=geometry(k)
    scaled=LineString(list(zip(*TO_UTM.transform(*np.array(line.coords).T))))
    turns=[]
    for a in (0.,.25,.5,.75):
        angle=curves(scaled,0.,w,a)
        largest=np.argmax(abs(angle))
        at=(largest+a+1)*w
        rough=scaled.interpolate(at)
        mask={}
        for i,marks in pics.items():
            local=[scaled.project(Point(*TO_UTM.transform(*u.coords[0]))) for u in marks]
            lo,hi=min(local)-w,max(local)+w
            s=w*(np.arange(len(angle))+a+1)
            z=abs(angle[(s>=lo)&(s<=hi)])
            mask[i]=dict(interval_m=[lo,hi],peak=float(z.max()) if len(z) else None,
                         count_over_half=int((z>.5).sum()))
        turns.append(dict(offset=a,width_m=w,angle_max_rad=abs(angle[largest]),
                          position_m=at,utm=list(rough.coords[0]),cost=cost(angle),by_photo=mask))
    result.update(turns=turns,hydraulic_width_m=w)
    if k==476:
        marks=json.loads((HERE/"west-gauge-map.json").read_bytes())["SNC"]
        for n in ("agency","card"):
            pt=Point(*TO_XY.transform(*marks[n]["location"]))
            result[n]=dict(offset_m=pt.distance(line)*FT,projection=line.project(pt,normalized=True))
    return result


def one(k,mode):
    if mode=="original":
        from flow_truth import channels
        from western_corridor import XFORM
        r=channels()[k][1]
        line=LineString(list(zip(*XFORM.transform(*np.asarray(r.coords).T))))
        log={}
    else:line,log=trace(k,mode)
    r=summarize(k,line)
    r.update(log=log,mode=mode,k=k)
    print(k,mode,round(r["length_m"]),round(r["p50"],1),round(r["p90"],1),[round(u["angle_max_rad"],3) for u in r["turns"]],flush=True)
    save(f"marks-{k}-{mode}.json",r)


def collect():
    report={}
    for k in (476,479):
        values={m:json.loads((HERE/f"marks-{k}-{m}.json").read_bytes()) for m in ("original",*TESTS)}
        a=values["original"]
        w=json.loads((HERE/"west-transects.json").read_bytes())["stations"][str(k)]["reference_width"]
        wins=all(r["p50"]<w/2 and r["p90"]<w and r["p50"]<=a["p50"] and r["p90"]<=a["p90"]
                 for r in values.values() if r is not a)
        pts=photo(k)
        accepted=[i for i in pts if all(t["by_photo"][str(i)]["count_over_half"]>=1 for q in values.values() for t in q["turns"])]
        report[k]=dict(values=values,replacement_distances_pass=wins,all_offsets_sharp_photos=accepted)
    save("western-orientation.json",report)


if __name__=="__main__":
    if sys.argv[1]=="collect":collect()
    else:one(int(sys.argv[1]),sys.argv[2])
