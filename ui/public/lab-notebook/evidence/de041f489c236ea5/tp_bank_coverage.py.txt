"""Test how much submerged area could be missing where the sounding ends."""
from itertools import product
from pathlib import Path

import numpy as np
import rasterio
import shapely as sh

from axis_profile import draw,records,shapes
from tp_bank_sources import DIR,W
from tp_sounding_check import profiles,raw,source
from tp_hydro_section import geometry,sample,wetted,table,M_PER_FT
from node197_geometry import normalize
from marsh import HERE,save,sha

X=np.arange(-164,165)
T=np.array([-3.,0.,3.])


def terrain(k,r,d,ref):
    xyz=sh.get_coordinates(sh.line_interpolate_point(r,
            np.clip(d["position"]+np.array([-2.,0.,2.]),0.,r.length)))
    direction=xyz[2]-xyz[0]
    along=direction/np.linalg.norm(direction)
    normal=np.array([-along[1],along[0]])
    q=xyz[1]+M_PER_FT*(T[:,None,None]*along+X[None,:,None]*normal)
    paths=DIR/ref["file"]
    assert sha(paths)==ref["sha256"]
    with rasterio.Env(GDAL_CACHEMAX=8388608),rasterio.open(paths) as f:
        assert f.crs.to_epsg()==6420 and f.count==1 and f.shape==(512,512)
        np.testing.assert_allclose(f.bounds,ref["bbox"],rtol=0.,atol=.05)
        np.testing.assert_allclose(f.res,[1.,1.],rtol=0.,atol=.0001)
        u,v=W.transform(q[:,:,0],q[:,:,1])
        col,row=np.floor(~f.transform*(u,v)).astype(int)
        if min(row.min(),col.min())<0 or max(row.max(),col.max())>=512:return
        z=f.read(1,masked=True).filled(np.nan)[row,col].astype(float)
        if not np.all(np.isfinite(z)) or np.max(abs(z))>200.:return
        return [z[1],np.median(z,axis=0)]


def bar(y):
    return np.flatnonzero(y[:-2]&y[1:-1]&y[2:])


def shores(z,bed):
    low=bed[np.argmin(bed[:,1]),0]/M_PER_FT
    windows=np.lib.stride_tricks.sliding_window_view(z,11)
    near=(X[:-10]<=20)&(X[10:]>=-20)&(X[:-10]<=low+10)&(X[10:]>=low-10)
    selected=np.flatnonzero(near&(np.ptp(windows,axis=1)<=.01))
    if not len(selected):return {"stop":"no level plane"}
    center=selected[np.argmin(np.mean(windows[selected],axis=1))]+5
    plane=z[center]
    result={"plane_ft":plane,"mid_ft":X[center],"edges":{}}
    for sign,ix,key in ((-1,0,"lower_x"),(1,-1,"higher_x")):
        data=z[center:] if sign==1 else z[center::-1]
        yes=bar(data>=plane+.1)
        if not len(yes):return dict(result,stop="no persistent bank")
        first=yes[0]
        edge=X[center]+sign*first
        bx,bz=bed[ix]
        bx/=M_PER_FT
        if np.min(data[:first+1])<plane-.1:
            return dict(result,stop="interrupted plane")
        endpoint=np.interp(bx,X,z)
        if endpoint<bz-.5:return dict(result,stop="terrain below sounding")
        if sign*(bx-X[center])<0:return dict(result,stop="endpoints on same side")
        result["edges"][key]=dict(edge_ft=edge,x_ft=bx,z_ft=bz,ground=endpoint,
                 tops={})
        tops=result["edges"][key]["tops"]
        for h,drift in product((3.,5.),(-.3,0.,.3)):
            if plane+drift>=h:continue
            high=bar(data+drift>=h)
            if not len(high) or high[0]<first or np.min(data[:high[0]+1])<plane-.1:continue
            top=X[center]+sign*high[0]
            if abs(top)>50/M_PER_FT:continue
            tops[str((h,drift))]=top
    return result


def bound(edges,bed,h,limit):
    if "stop" in edges:return
    out=[]
    for dz in (-.1,0.,.1):
        _,known,_=wetted(bed,h-dz)
        for drift in (-.3,0.,.3):
            key=str((limit,drift))
            margin=0.
            for sign,e in zip((-1,1),edges["edges"].values()):
                if key not in e["tops"]:return
                rise=h-e["z_ft"]-dz
                distance=sign*(e["tops"][key]-e["x_ft"])
                if distance < -2./M_PER_FT and rise>0:return
                width=max(0.,distance+2./M_PER_FT)
                margin+=width*max(rise,0.)
            out.append([known,known+margin])
    return dict(minimum=np.min(out),maximum=np.max(out),at_zero=out[4])


def main():
    inputs=["tp-bathy-"+n+".json" for n in ("small","more","pages1","pages2","fields")]
    files={}
    for key in inputs:files.update(source(key))
    orig=source("tp-hydro-area.json")["profiles"]
    site=source("tp-bathy-sites.json")
    ref=source("tp-bank-sources.json")
    assert ref["sites"]==sha(HERE/"tp-bathy-sites.json")
    archive=geometry()
    maps=records()
    g=shapes()
    result={}
    for k,p in site["points"].items():
        j=p["channel"]
        width=maps[j][0]["width_m"]
        _,axes=draw(j,maps,*g)
        values=raw("point-57-"+k,files)
        if not len(values):continue
        dest=result[k]={}
        for name in ("native","reduced"):
            r=axes[name]
            splits=profiles(values,p,r,width)
            bands=[b for b in splits["bins"] if b["valid"]]
            here=dest[name]=[]
            for b,source_row in zip(bands,orig[k][name],strict=True):
                bed,d=sample(values,p,r,width,b)
                if not d["support"]:continue
                row=table(archive[j],d,bed,width)
                assert row==source_row
                date=dict(position=d)
                here.append(date)
                water=terrain(k,r,d,ref["terrain"][k])
                if water is None:
                    date.update(stop="incomplete or no terrain")
                    continue
                # Recover model fields independently of endpoint eligibility.
                neutral=dict(d,left_ft=6.,right_ft=6.)
                model=table(archive[j],neutral,bed,width)
                date.update(low_supported="2.0" in row["surfaces"])
                for axis,z in zip(("point","median"),water):
                    w=shores(z,bed)
                    summary=date[axis]={"profile":w,"stages":{}}
                    for h,limit in ((3.,3.),(3.,5.),(5.,5.)):
                        check=bound(w,bed,h,limit)
                        area=model["surfaces"][str(h)]["model"][1]
                        if not check:continue
                        check.update(archive=area,difference=1.-check["maximum"]/area)
                        summary["stages"][str((h,limit))]=check
                if j==185 and name=="native":
                    q=date["point"]
                    print(k,q["profile"].get("plane_ft"),q["profile"].get("stop"),
                        {s:round(v["difference"],3) for s,v in q["stages"].items()})
    save("tp-bank-coverage.json",normalize({"data":result,"version":sha(Path(__file__)),
         "source":sha(HERE/"tp-bank-sources.json"),"basis":sha(HERE/"tp-hydro-area.json")}))


if __name__=="__main__":main()
