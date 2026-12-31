"""Connect BlueTopo strips at the PORTS meters, independent of current observations."""
from __future__ import annotations

from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
import rasterio
from rasterio.warp import transform
from fdmr_runner.exchange import Mesh
from profiles import SITES

MSL=0.969
DX=4.


def mesh_width(m,node):
    """Return side length of a square with the same nodal storage area."""
    tri=m.tri[(m.tri==node).any(1)]
    p=np.stack([m.x,m.y],axis=1).astype(float)[tri]
    sides=p[:,1:]-p[:,:1]
    return np.sqrt(abs(np.linalg.det(sides)).sum()/6.)


class Survey:
    def __init__(self,folder,manifest,stack):
        self.tiles={}
        for key,rec in sorted(manifest["tiles"].items()):
            p=folder/(key+".tiff")
            assert sha256(p.read_bytes()).hexdigest()==rec["sha256"]
            f=stack.enter_context(rasterio.open(p))
            assert f.res==(4.,4.) and f.descriptions==("Elevation","Uncertainty","Contributor")
            assert "NAVD88" in f.crs.to_wkt() and "UTM zone 10N" in f.crs.to_wkt()
            self.tiles[key]=f

    def sample(self,station,s):
        """Use true flood bearing and a perpendicular in the local tangent plane."""
        theta=np.deg2rad(station["deployments"]["flood_direction_degrees"])
        lat=station["lat"]+s*np.sin(theta)/111120.
        lon=station["lng"]-s*np.cos(theta)/(111120.*np.cos(np.radians(station["lat"])))
        x,y=np.array(transform("EPSG:4326","EPSG:26910",lon.tolist(),lat.tolist()))
        out=np.full((len(s),3),np.nan)
        source=np.full(len(s),"",dtype="U12")
        for key,f in self.tiles.items():
            a,b,c,d=f.bounds
            take=np.flatnonzero((x>=a)&(x<c)&(y>b)&(y<=d)&~np.isfinite(out[:,0]))
            if len(take):
                out[take]=np.array(list(f.sample(zip(x[take],y[take]))))
                source[take]=key
        return out,source


def connected(data,i):
    valid=np.isfinite(data[:,0])&(data[:,0]<MSL)
    if not valid[i]:
        return slice(i,i)
    a,b=i,i+1
    while a>0 and valid[a-1]:
        a-=1
    while b<len(data) and valid[b]:
        b+=1
    return slice(a,b)


def stats(values):
    x=values[np.isfinite(values)]
    return (dict(n=len(x),mean=float(np.mean(x)),min=float(x.min()),max=float(x.max()),
                 median=float(np.median(x))) if len(x) else dict(n=0))


def section(m,atlas,station,meta,factor):
    node=meta["mesh"]["node"]
    nominal=mesh_width(m,node)*factor
    n=int(np.floor(nominal/(2*DX)))
    dist=np.arange(-n,n+1)*DX
    side=meta["deployment"]["orientation"]=="side"
    ranges=np.array([row["distance"] for row in meta["bins"]]) if side else np.zeros(len(meta["bins"]))
    centre=ranges[int(meta["realtime"])-1]
    # The station is at the instrument. Select the longer wet run outward from the pier.
    lengths={}
    if side:
        for sign in (1,-1):
            beam,src=atlas.sample(station,sign*np.arange(n+1)*DX)
            lengths[str(sign)]=connected(beam,0).stop
        sign=max((1,-1),key=lambda s:lengths[str(s)])
    else:
        sign=1
    data,src=atlas.sample(station,sign*(centre+dist))
    at=connected(data,n)
    z=MSL-data[at,0]
    offsets=dist[at]
    point=MSL-data[n,0]
    coverage=len(z)*DX/nominal
    keep=len(z)>=5 and coverage>=.5
    report=dict(point=meta["mesh"],sensor_depth_m=meta["deployment"]["measured_depth"],
                station=[station["lng"],station["lat"]],axis_degrees=station["deployments"]["flood_direction_degrees"],
                centre_range_m=float(centre),beam_steps=lengths,sign=sign,
                nominal_width_m=nominal,sampled_strips=len(z),width_fraction=coverage,
                centre_depth_m=point if np.isfinite(point) else None,
                wet_depth_m=stats(z),uncertainty_m=stats(data[at,1]),
                contributor_count=stats(data[at,2])["n"],
                contributors=sorted({(str(tile),int(c)) for tile,c in zip(src[at],data[at,2]) if np.isfinite(c)}),
                supported=bool(keep))
    if not keep:
        return report,None
    # A matched bin cannot sample a strip beyond the contiguous surveyed section.
    r=ranges-centre
    use=abs(r[:,None]-offsets).argmin(1)
    available=abs(offsets[use]-r)<=DX/2
    report["supported_bins"]=(np.flatnonzero(available)+1).tolist()
    report["depth_checksum"]=sha256(z.astype("<f8").tobytes()).hexdigest()
    report["offset_minmax_m"]=offsets[[0,-1]].tolist()
    return report,(z,use,available)

def load(root,folder,info):
    m=Mesh(root/"bay/sf-bay-delta/published/20261230T2100Z","bay")
    meta=json.loads((folder/"atlas.json").read_bytes())
    result={"provenance":meta,"sections":{}}
    arrays={}
    with ExitStack() as stack:
        atlas=Survey(folder,meta,stack)
        for k in SITES:
            station=json.loads((folder/(k+".json")).read_bytes())["stations"][0]
            result["sections"][k]={}
            for width in (1,2):
                support,arrays[k,width]=section(m,atlas,station,info[k],width)
                result["sections"][k][str(width)]=support
    return result,arrays


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    flow=json.loads((dest.parent/"flowpack.json").read_bytes())
    report,_=load(root,root.parent/"layers219",flow)
    encoded=json.dumps(report,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
