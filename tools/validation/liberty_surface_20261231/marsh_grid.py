"""Partition a preserved area curve using independent static terrain and wet travel paths."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.ndimage import binary_dilation,binary_erosion,generate_binary_structure,label,distance_transform_edt
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
import shapely as sh
import tifffile

from connections import STAIR,xy,TIDE,PHOTO
from control import ARCHIVE,CASES,origin,digest
from fdmr_plugins.dsm2 import network
from gate_check import write
from locations import ARCHIVE as GRID,utm
from native_replay import volume
from stair_terrain import SOURCE,TIFF,indices
from trace_spur import axes

# Inside edges in the historic, unaltered CDFW frame. Keep the neighboring
# channels and restored sites out of the polygon.
TRACE = ((266,546),(395,546),(403,381),(558,380),(559,222),(681,222),
         (685,544),(693,850),(690,1125),(698,1190),(702,1264),(722,1336),
         (737,1403),(736,1460),(724,1556),(706,1593),(681,1666),(651,1743),
         (638,1806),(636,1991),(608,2093),(597,2150),(564,2200),(518,2247),
         (441,2302),(387,2258),(392,2159),(385,2050),(363,1985),(309,1932),
         (312,1856),(292,1764),(288,1707),(274,1642),(246,1540),(250,1476),
         (274,1390),(277,1260),(270,940),(266,887))
OPTIONS = ("third","depth","distance")
G = 9.81


def extract(terrain,layout,photo,temp):
    assert digest(photo)==PHOTO and digest(layout)==GRID
    path = sh.Polygon(xy(TRACE))
    assert path.is_valid
    with ZipFile(layout) as f:
        data = json.loads(f.read("geometry.json"))
    original, = [p for p in data["pools"] if p["id"]=="liberty"]
    water = sh.Polygon(np.array(utm(*np.array(original["outline"][0]).T)).T)
    line = axes(layout)
    boundaries = (sh.LineString(xy(STAIR)),[line[k] for k in (399,400,404)])
    summit = path.bounds[3]-(path.bounds[3]-path.bounds[1])/3.
    ry,rx = indices(xy(TRACE))
    y0,x0 = int(ry.min())-40,int(rx.min())-40
    y1,x1 = int(ry.max())+41,int(rx.max())+41
    with terrain.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==SOURCE
    with TemporaryDirectory(dir=temp) as scratch:
        archive = Path(scratch)/"ground.tif"
        with ZipFile(terrain) as z,archive.open("xb") as dst,z.open(TIFF) as src:
            shutil.copyfileobj(src,dst)
        with tifffile.TiffFile(archive) as image:
            data = image.asarray(out="memmap")
            dem = data[y0:y1,x0:x1].astype(float)
            del data
    invalid = ~np.isfinite(dem) | (abs(dem)>=200.)
    dem[invalid] = np.nan
    xx = 561980.+np.arange(x0,x1)*10.
    yy = 4297610.-np.arange(y0,y1)*10.
    zone = sh.contains_xy(path,xx[None,:],yy[:,None])
    north = np.broadcast_to(yy[:,None]>summit,zone.shape)

    def track(lines):
        points = np.zeros(zone.shape,dtype=bool)
        for axis in lines:
            cuts = sh.get_coordinates(sh.line_interpolate_point(axis,np.arange(0.,axis.length,5.)))
            y,x = indices(cuts)
            ok = (x>=x0)&(x<x1)&(y>=y0)&(y<y1)
            points[y[ok]-y0,x[ok]-x0] = True
        return points,distance_transform_edt(~points)*10.

    top = track([boundaries[0]])
    bottom = track(boundaries[1])
    proof = dict(geometry=GRID,terrain=SOURCE,frame=PHOTO,outline_km2=water.area/1.e6,
                 nominal_km2=original["area_m2"]/1.e6,interior_km2=path.area/1.e6,
                 center_km2=zone.sum()/1.e4,invalid_inside=int(np.count_nonzero(invalid&zone)),
                 missing_ratio=float(np.count_nonzero(invalid&zone)/zone.sum()),third_utm=float(summit))
    return proof,dem,zone,north,top,bottom


def contact(water,mask,source,steps):
    # Reach interior water by contiguous exterior wet cells beginning on
    # the mapped channel, within 60 m of the visible interior edge.
    track,dist = source
    outside = water & ~mask
    area = outside & (dist<=240.)
    groups,_ = label(area,structure=steps)
    active = np.unique(groups[track & area])
    reached = area & np.isin(groups,active)
    near = distance_transform_edt(~mask)*10.<=60.
    return mask & water & binary_dilation(reached & near,structure=steps)


def travel(wet,depth,order,starts):
    """Undirected graph. One edge each way, no wrap or dry shortcuts."""
    index = np.full(wet.shape,-1,dtype=np.int32)
    count = int(wet.sum())
    index[wet] = np.arange(count,dtype=np.int32)
    r,c = np.nonzero(wet)
    left,right,span = [],[],[]
    shifts = [(0,1),(1,0)]+([(1,1),(1,-1)] if order==2 else [])
    for dr,dc in shifts:
        i,j = index[r,c],index[r+dr,c+dc]
        ok = j>=0
        left.append(i[ok])
        right.append(j[ok])
        span.append(np.full(ok.sum(),10.*np.hypot(dr,dc)))
    i,j = np.concatenate(left),np.concatenate(right)
    d = np.concatenate(span)
    slow = 1./np.sqrt(G*depth[wet])
    result = {}
    for name,time in (("distance",d),("depth",d*(slow[i]+slow[j])*.5)):
        graph = csr_matrix((time,(i,j)),shape=(count,count))
        delay = []
        for seed in starts:
            if seed.any():
                cost = dijkstra(graph,directed=False,indices=index[seed],min_only=True)
            else:
                cost = np.full(count,np.inf)
            delay.append(cost)
        a,b = delay
        claim = np.full(wet.shape,np.nan)
        claim[wet] = np.where(~np.isfinite(np.minimum(a,b)),np.nan,np.where(a==b,.5,(a<b).astype(float)))
        result[name] = claim
    return result


def screen(name,dem,zone,north,top,bottom,order):
    steps = generate_binary_structure(2,order)
    occupied = np.zeros_like(zone)
    fractions = {}
    for level in TIDE:
        water = dem<level
        wet = zone&water
        addresses = [contact(water,zone,p,steps) for p in (top,bottom)]
        parts = travel(wet,level-dem,order,addresses)
        connected = np.isfinite(parts["depth"])
        assert np.array_equal(connected,np.isfinite(parts["distance"]))
        assert not (occupied & ~connected).any()
        parts["third"] = np.where(connected,north.astype(float),np.nan)
        new = connected & ~occupied
        for method,values in parts.items():
            portion = float(values[connected].mean()) if connected.any() else None
            if new.any():
                fractions[method] = float(values[new].mean())
            yield dict(footprint=name,neighbors=4*order,tide_m=level,method=method,
                       cells=int(wet.sum()),isolated=int((wet&~connected).sum()),connected=int(connected.sum()),
                       newly_wet=int(new.sum()),north_contacts=int(addresses[0].sum()),
                       lower_contacts=int(addresses[1].sum()),fraction=portion,increment=fractions.get(method))
        occupied = connected


def partition(table,rows):
    z = np.union1d(table[0],TIDE)
    areas = np.interp(z,*table)
    curves = {}
    for method in OPTIONS:
        values = [r for r in rows if r["method"]==method]
        assert len(values)==5
        available = all(v["increment"] is not None for v in values)
        if not available:
            continue
        ratio = np.array([r["increment"] for r in values])
        indices = np.clip(np.searchsorted(TIDE,z),0,len(TIDE)-1)
        north = np.cumsum(np.diff(np.r_[0.,areas])*ratio[indices])
        south = areas-north
        first,second = (z.tolist(),north.tolist()),(z.tolist(),south.tolist())
        assert np.allclose(north+south,areas,rtol=1.e-13)
        probe = np.union1d(z,(z[1:]+z[:-1])*.5)
        np.testing.assert_allclose(volume(first,probe)+volume(second,probe),volume(table,probe),
                                   rtol=1.e-12,atol=1.e-8)
        accepted = bool(min(min(north),min(south))>0. and min(np.diff(north))>=-1.e-7
                        and min(np.diff(south))>=-1.e-7 and values[2]["north_contacts"]>0
                        and values[2]["lower_contacts"]>0)
        curves[method] = dict(north=first,south=second,accepted=accepted,
                              original_area_m2=np.interp(TIDE,z,areas).tolist(),
                              north_area_m2=np.interp(TIDE,z,north).tolist())
    return curves


def run(base,terrain,layout,photo,out):
    proof,dem,zone,north,top,bottom = extract(terrain,layout,photo,out.parent)
    tf = base/ARCHIVE
    clock = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    net,run = network.read(tf,origin(tf,clock),2)
    table = net.pools[net.pool_names.index("liberty")][0]
    data = []
    for name,mask in (("central",zone),("trim",binary_erosion(zone)),("expand",binary_dilation(zone))):
        for order in (1,2):
            data.extend(screen(name,dem,mask,north,top,bottom,order))
    selected = [r for r in data if r["footprint"]=="central" and r["neighbors"]==4]
    proof["curves"] = partition(table,selected)
    proof["native_table"] = table
    proof["adequate"] = bool(proof["missing_ratio"]<.01)
    out.mkdir(mode=0o700)
    write(out/"footprints.csv",data)
    (out/"partition.json").write_text(json.dumps(proof,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
