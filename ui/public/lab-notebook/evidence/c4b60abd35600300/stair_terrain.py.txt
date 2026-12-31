"""Check tidal connectivity and resistance at the upper end of Shag Slough."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.ndimage import distance_transform_edt,label,generate_binary_structure
import shapely as sh
import tifffile

from connections import STAIR,xy,TIDE
from control import ARCHIVE,origin,CASES
from fdmr_plugins.dsm2 import network
from gate_check import write
from island_mesh import MTL

SOURCE = "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
TIFF = "dem_delta_10m_20250312.tif"
ROUTE = sh.LineString(xy(STAIR))
TURNS = np.array([ROUTE.project(sh.Point(xy(STAIR[i]))) for i in (3,5,7,10)])
DWR = "https://publish.data.ca.gov/dataset/san-francisco-bay-and-sacramento-san-joaquin-delta-dem-for-modeling-version-4-3"
USGS = "https://cmgds.marine.usgs.gov/catalog/pcmsc/DataReleases/ScienceBase/DR_P9AQSRVH/DEM_CacheSloughComplex_2020_NAVD88_u83_meters_metadata.faq.html"


def indices(xy):
    point = np.asarray(xy)
    return (np.rint((4297610.-point[...,1])/10.).astype(int),
            np.rint((point[...,0]-561980.)/10.).astype(int))


def window(source,temp):
    with source.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==SOURCE
    delta = np.arange(0.,ROUTE.length,5.)
    cuts = sh.get_coordinates(sh.line_interpolate_point(ROUTE,delta))
    y,x = indices(cuts)
    y0,x0 = int(y.min())-30,int(x.min())-30
    y1,x1 = int(y.max())+31,int(x.max())+31
    with TemporaryDirectory(dir=temp) as scratch:
        path = Path(scratch)/"elevation.tif"
        with ZipFile(source) as record:
            transform = np.fromstring(record.read(TIFF[:-3]+"tfw").decode(),sep=" ")
            np.testing.assert_allclose(transform,[10.,0.,0.,-10.,561980.,4297610.],rtol=0.,atol=1.e-6)
            with path.open("xb") as dst,record.open(TIFF) as src:
                shutil.copyfileobj(src,dst)
        with tifffile.TiffFile(path) as dataset:
            layer = dataset.pages[0]
            assert layer.dtype==np.float32
            data = dataset.asarray(out="memmap")
            ground = data[y0:y1,x0:x1].astype(float)
            del data
    invalid = ~np.isfinite(ground) | (abs(ground)>=200.)
    ground[invalid] = np.nan
    trace = np.zeros_like(ground,dtype=bool)
    trace[y-y0,x-x0] = True
    path = distance_transform_edt(~trace)<10.01
    print('No-data cells',invalid.sum(),'corridor',np.sum(invalid&path),'min',np.nanmin(ground),'max',np.nanmax(ground),flush=True)
    return ground,path,y0,x0


def connection(ground,corridor,y0,x0):
    row,col = indices(ROUTE.coords)
    row -= y0
    col -= x0
    for h in TIDE:
        wet = corridor & (ground<h)
        for order in (1,2):
            zones,count = label(wet,structure=generate_binary_structure(2,order))
            ends = zones[row,col]
            link = bool(ends[0]>0 and ends[0]==ends[-1])
            yield dict(tide_m=h,neighbors=4*order,connected=link,
                       wet_start=bool(ends[0]),wet_end=bool(ends[-1]),components=count,
                       area_m2=int(wet.sum()*100),wet_vertices=int((ends>0).sum()))


def transects(ground,y0,x0):
    for s in np.arange(25.,ROUTE.length,50.):
        v = np.array(ROUTE.interpolate(s+1.).coords[0])-np.array(ROUTE.interpolate(s-1.).coords[0])
        normal = np.array([-v[1],v[0]])/np.linalg.norm(v)
        center = np.asarray(ROUTE.interpolate(s).coords[0])
        row,col = indices(center+np.arange(-200.,201.,10.)[:,None]*normal)
        valid = min(s,ROUTE.length-s,min(abs(TURNS-s)))>=60.
        profile = ground[row-y0,col-x0]
        yield s,valid,profile


def sample(h,profile,move=0,bank=0):
    depth = h-profile
    near = 20+move
    center = next((k for k in (near,near-1,near+1) if depth[k]>0),None)
    if center is None:
        return "unresolved",{}
    left = right = center
    while left>0 and depth[left-1]>0.:
        left -= 1
    while right<len(depth)-1 and depth[right+1]>0.:
        right += 1
    if not np.isfinite(depth[max(left-1,0):right+2]).all():
        return "unresolved",{}
    if left==0 or right==len(depth)-1:
        return "beyond",{}
    resolved = depth[left:right+1]
    if bank<0:
        resolved = resolved[1:-1]
    elif bank>0:
        resolved = np.pad(resolved,1,mode="edge")
    if not resolved.size:
        return "unresolved",{}
    width = len(resolved)*10.
    area = resolved.sum()*10.
    # Treat each DEM cell as a water column with midpoint depth and
    # connect the bed centres by straight lines for wetted perimeter.
    wetted = np.hypot(5.,resolved[0])+np.hypot(5.,resolved[-1])+np.sum(np.hypot(10.,np.diff(resolved)))
    return "resolved",dict(width=width,area=area,mean_depth=area/width,
                            max_depth=resolved.max(),perimeter=wetted)


def resistance(area,perimeter,n):
    return n**2/(area**2*(area/perimeter)**(4./3.))


def profile(base):
    tf = base/ARCHIVE
    ticks = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    net,run = network.read(tf,origin(tf,ticks),2)
    node,_,_,rough,sections = net.channels[net.channel_ids.index(399)]
    assert net.node_ids[node]==317 and rough==.0242
    z,w,p = map(np.asarray,sections[0])
    scale = 60./np.interp(MTL,z,w)
    ds = np.diff(p)
    horizontal = np.minimum(abs(ds),abs(np.diff(w)))
    inc = np.sqrt(ds**2+(scale**2-1.)*horizontal**2)
    return z,w*scale,np.r_[0.,np.cumsum(inc)]+p[0]*scale,rough


def compare(ground,y0,x0,donor):
    cuts = list(transects(ground,y0,x0))
    z,w,p,n = donor
    for h in TIDE:
        levels = np.r_[z[z<h],h]
        widths = np.interp(levels,z,w)
        area = np.sum(np.diff(levels)*(widths[1:]+widths[:-1])*.5)
        perimeter = np.interp(h,z,p)
        expected = resistance(area,perimeter,n)
        for name,x,bank in (("primary",0,0),("left",-1,0),("right",1,0),
                            ("trim",0,-1),("extend",0,1)):
            cases = [sample(h,value,x,bank) for _,ok,value in cuts if ok]
            usable = [v for state,v in cases if state=="resolved"]
            if not usable:
                raise ValueError("No usable transects at this reference tide")
            drag = [resistance(v["area"],v["perimeter"],n) for v in usable]
            result = dict(tide_m=h,case=name,eligible=len(cases),resolved=len(usable),
                          beyond=sum(k=="beyond" for k,_ in cases),
                          unresolved=sum(k=="unresolved" for k,_ in cases),
                          roughness=n,med_width=np.median([v["width"] for v in usable]),
                          med_depth=np.median([v["mean_depth"] for v in usable]),
                          med_max_depth=np.median([v["max_depth"] for v in usable]),
                          donor_width=widths[-1],donor_mean_depth=area/widths[-1],
                          donor_area=area,mean_area=np.mean([v["area"] for v in usable]),
                          donor_m3=area*ROUTE.length,donor_resistance=expected*ROUTE.length,
                          mean_resistance=np.mean(drag)*ROUTE.length,drag_ratio=np.mean(drag)/expected)
            result.update(representative_m3=result["mean_area"]*ROUTE.length)
            yield result


def main(base,source,out):
    ground,mask,y0,x0 = window(source,out.parent)
    links = list(connection(ground,mask,y0,x0))
    measures = list(compare(ground,y0,x0,profile(base)))
    steps = []
    for s,ok,values in transects(ground,y0,x0):
        status,data = sample(MTL,values)
        steps.append(dict(m=s,usable=bool(ok),status=status,
                          **{k:data.get(k) for k in ("width","area","mean_depth","max_depth","perimeter")}))
    info = dict(source=DWR,authority=USGS,sha256=SOURCE,frame=[y0,x0,*ground.shape],
                nodata=int(np.isnan(ground).sum()),corridor_nodata=int((np.isnan(ground)&mask).sum()),datum="NAVD88",units="m",raster=TIFF,width_m=10.,cuts=len(steps),length_m=ROUTE.length)
    out.mkdir(mode=0o700)
    (out/"source.json").write_text(json.dumps(info,indent=2)+"\n")
    write(out/"connections.csv",links)
    write(out/"summary.csv",measures)
    write(out/"transects.csv",steps)


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
