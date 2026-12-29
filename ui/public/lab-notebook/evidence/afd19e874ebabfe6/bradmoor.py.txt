"""Exclude the modeled channel footprint before allocating restored storage at Bradmoor."""
from datetime import date
import json
import os
from pathlib import Path
from zipfile import ZipFile
import sys

import numpy as np
from marsh import HERE, MC, package, save, sha
from fdmr_plugins.flooded import KX, KY, WEST, EAST, SOUTH, NORTH, ground, Block

IN=Path(os.environ["RESEARCH"])/"input"
NAIP="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.941,38.168,-121.893,38.206&bboxSR=4326&imageSR=3857&size=895,901&format=jpg&f=image"
# Inside the river-facing levee. Open water, channels and exterior berms are excluded.
RIM=[(220,409),(224,346),(256,290),(299,269),(342,237),(382,226),(414,201),
     (430,172),(447,172),(488,229),(520,249),(511,293),(537,330),(573,344),
     (590,373),(625,410),(665,478),(669,520),(661,550),(642,567),(624,562),
     (607,506),(584,471),(546,449),(523,450),(466,534),(415,555),(400,579),
     (339,549),(301,529),(262,513),(236,485),(225,452)]
DX=60.
AREA_MAX=470*4046.8564224
EDGE=42.5
CH=(497,498,499,502,503,505,506,509,515,516)
# Bracket which nearest model nodes carry the same five breaches.
# West, southwest, south, east, north are geometric sectors, not as-built points.
PORTS={
    "rim":[(409,WEST,(295,268)),(406,WEST,(279,511)),(406,SOUTH,(397,562)),
           (410,EAST,(651,520)),(409,NORTH,(463,213))],
    "north":[(409,WEST,(307,256)),(406,SOUTH,(355,552)),(410,SOUTH,(619,536)),
             (409,EAST,(519,282)),(409,NORTH,(437,174))],
}


def load_footprint():
    from pyproj import Transformer
    import shapely as sh
    trans=Transformer.from_crs(4326,3857,always_xy=True)
    utm=Transformer.from_crs(4326,26910,always_xy=True)
    ll=Transformer.from_crs(3857,4326,always_xy=True)
    a,b=trans.transform(-121.941,38.168)
    c,d=trans.transform(-121.893,38.206)
    px=max((c-a)/895,(d-b)/901)
    def at(x,y):
        return ll.transform((a+c)/2+px*(x-447.5),(b+d)/2+px*(450.5-y))
    poly=sh.Polygon([utm.transform(*at(*p)) for p in RIM])
    assert poly.is_valid
    return poly,at,utm


def survey():
    """Preserve effective widths at the most generous tested stage."""
    import h5py
    metadata={}
    folder=package("aug19")/"run"
    with h5py.File(folder/"output/hist_fc_mss.h5","r") as h:
        names=[s.decode().strip() for s in h["hydro/geometry/reservoir_names"][:]]
        v=h["hydro/geometry/virtual_xsect"][:]
        labels=list(h["hydro/input/channel"][:]["chan_no"])
        for ch in CH:
            s=v[v["chan_no"]==labels.index(ch)+1]
            widths=[]
            for j in sorted(set(s["vsecno"])):
                rows=s[s["vsecno"]==j]
                z=rows["elevation"]*.3048
                widths.append(np.interp(1.5,z,rows["width"]*.3048))
            metadata[str(ch)]=max(widths)
        print(metadata,flush=True)
    save("bradmoor-represented.json",dict(max_width=metadata,pools=names))


def shape():
    import shapely as sh
    import rasterio
    from rasterio.windows import from_bounds
    from scipy.ndimage import label
    poly,at,utm=load_footprint()
    widths=json.loads((HERE/"bradmoor-represented.json").read_bytes())
    west,south=-121.9325-8*DX/KX,38.179-8*DX/KY
    nx,ny=60,60
    x,y=np.meshgrid(np.arange(nx),np.arange(ny))
    mid_lon=west+(x+.5)*DX/KX
    mid_lat=south+(y+.5)*DX/KY
    mx,my=utm.transform(mid_lon,mid_lat)
    points=sh.points(mx,my)
    valid=sh.contains(poly.buffer(-EDGE),points)
    before=int(valid.sum())
    # No additional storage where a ground grid or water sample already exists.
    blocks={}
    for c in ("aug19","nov19"):
        names={}
        for n,b in ground.load(package(c)/"region",on=date(2026,8 if c=="aug19" else 11,1)):
            names[n]=[b.lon0,b.lat0,b.lon0+b.nx*b.dx/KX,b.lat0+b.ny*b.dx/KY]
            assert names[n][0]>mid_lon.max() or names[n][2]<mid_lon.min() or names[n][1]>mid_lat.max() or names[n][3]<mid_lat.min()
        blocks[c]=names
    pools=json.loads((IN/"pool_water.json").read_bytes())["pools"]
    for n,b in pools.items():
        a=np.array(b["points"])
        if len(a):
            assert not sh.contains(poly,sh.points(*utm.transform(*a.T))).any()
    assert sha(IN/"extract.zip")=="f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
    with ZipFile(IN/"extract.zip") as z:
        data=json.loads(z.read("geometry.json"))
    node={s["id"]:np.array(utm.transform(s["lon"],s["lat"])) for s in data["nodes"]}
    edges={}
    for s,line in zip(data["elements"],data["lines"],strict=True):
        if s["id"] not in CH:
            continue
        ch=s["id"]
        axis=sh.LineString(list(zip(*utm.transform(*np.array(line).T))))
        guard=widths["max_width"][str(ch)]/2+10+EDGE
        dist=sh.distance(points,axis)
        valid &= dist>guard
        edges[ch]=dist
    assert len(edges)==len(CH)
    kept=int(valid.sum())
    dem=IN/"dem.zip"
    assert sha(dem)=="6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
    with rasterio.open("zip://"+str(dem)+"!dem_delta_10m_20250312.tif") as grid:
        assert grid.crs.to_epsg()==26910
        b=from_bounds(mx.min()-100,my.min()-100,mx.max()+100,my.max()+100,grid.transform).round_offsets().round_lengths()
        z=grid.read(1,window=b,masked=True).astype(float).filled(np.nan)
        z[np.abs(z)>=200]=np.nan
        inv=~grid.window_transform(b)
        stages=[]
        for i in range(-25,30,10):
            for j in range(-25,30,10):
                cols,rows=np.floor(inv*(mx+i,my+j)).astype(int)
                stages.append(z[rows,cols])
        bed=np.mean(stages,axis=0)
    valid &= np.isfinite(bed) & (bed<=2.5)
    while valid.sum()*DX**2>AREA_MAX:
        valid &= bed<bed[valid].max()
    # No path across disconnected pieces. Keep the largest contiguous block.
    conn,_=label(valid)
    valid=conn==(np.bincount(conn.ravel())[1:].argmax()+1)
    assert not any(valid[0]) and not any(valid[-1]) and not any(valid[:,0]) and not any(valid[:,-1])
    out=dict(aerial=NAIP,source_pool_sha=sha(IN/"pool_water.json"),existing=blocks,edges_m={k:float(t[valid].min()) for k,t in edges.items()},
             represented_names=sorted(pools),polygon_m2=poly.area,interior=before,separate=kept,eligible=int(valid.sum()),
             nx=nx,ny=ny,dx=DX,lon0=west,lat0=south,bed=[float(f) if ok else None for ok,f in zip(valid.flat,bed.flat,strict=True)],
             spots={},surface={})
    for lev in (.5,1.,1.5):
        out["surface"][str(lev)]=dict(area_m2=(bed[valid]<lev).sum()*DX**2,
                                      volume_m3=np.maximum(lev-bed[valid],0).sum()*DX**2)
    out["prism_m3"]=out["surface"]["1.5"]["volume_m3"]-out["surface"]["0.5"]["volume_m3"]
    out["sinusoidal_flow_m3s"]=np.pi*out["prism_m3"]/(3600*12.4206012)
    for variant,ports in PORTS.items():
        used=[]
        for nd,side,pixel in ports:
            target=utm.transform(*at(*pixel))
            bank=valid.copy()
            if side==WEST:bank[:,1:] &= ~valid[:,:-1]
            elif side==EAST:bank[:,:-1] &= ~valid[:,1:]
            elif side==NORTH:bank[:-1] &= ~valid[1:]
            else:bank[1:] &= ~valid[:-1]
            d=np.hypot(mx-target[0],my-target[1])
            choices=bank & (bed<=1.5)
            choices.flat[[p["cell"] for p in used]]=False
            idx=np.where(choices,d,np.inf).argmin()
            assert choices.flat[idx]
            dn=np.hypot(mx.flat[idx]-node[nd][0],my.flat[idx]-node[nd][1])
            used.append(dict(node=nd,side=side,cell=int(idx),pixel=pixel,lon=mid_lon.flat[idx],
                             lat=mid_lat.flat[idx],error_m=d.flat[idx],modeled_offset_m=dn,bed_m=bed.flat[idx]))
        out["spots"][variant]=used
    print(out["interior"],out["separate"],out["eligible"],out["surface"],out["sinusoidal_flow_m3s"])
    print({n:[(p["node"],round(p["error_m"]),round(p["modeled_offset_m"]),round(p["bed_m"],2)) for p in ps] for n,ps in out["spots"].items()})
    save("bradmoor-grid.json",out)


if __name__=="__main__":
    {"survey":survey,"shape":shape}[sys.argv[1]]()
