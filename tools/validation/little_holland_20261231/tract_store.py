"""Assess the mapped Little Holland contribution while preserving every native account."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.ndimage import (binary_dilation,binary_erosion,generate_binary_structure,
                            label,distance_transform_edt)
import shapely as sh
import tifffile

from connections import xy,TIDE,PHOTO
from control import ARCHIVE,CASES,origin,digest
from fdmr_plugins.dsm2 import network
from gate_check import write
from locations import ARCHIVE as GRID,utm
from mapped_banks import BANK,LHT_N,LHT_S,ARM_N,ARM_S,NORTHTILE,NORTH_URL
from marsh_grid import contact,TRACE
from stair_terrain import SOURCE,TIFF,indices
from trace_spur import axes

HERE = Path(__file__).resolve().parent
LIBERTY = HERE.parent/"liberty_surface_20261231"
DEM = "3115f65fa6ec7064573f908a65596351394ee0ea7f6c3fb71cd126ad77877e54"
TRACE_HASH = "2b6e36a32fe9ec790e4d06fdea90ab4c563e517a98b60699fe4a84a2a23eb960"


def get_surface(base,layout,zone):
    with ZipFile(layout) as f:
        data = json.loads(f.read("geometry.json"))
    grid = axes(layout)
    clock = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    archive = base/ARCHIVE
    net,_ = network.read(archive,origin(archive,clock),2)
    channels = []
    strip = [[] for _ in TIDE]
    for index,axis in grid.items():
        separation = zone.distance(axis)
        if separation>2000.:
            continue
        j = net.channel_ids.index(index)
        up,down,length,n,sections = net.channels[j]
        points = [k for pair in zip(sections[:-1],net.midpoints[j],strict=True) for k in pair]+[sections[-1]]
        width = np.array([np.interp(TIDE,s[0],s[1]) for s in points])
        modeled = length*(width[:-1:2]+4*width[1::2]+width[2::2]).mean(axis=0)/6.
        for i,z in enumerate(TIDE):
            # Subtract the largest local half width all along each candidate
            # axis. The corridor intentionally errs on the side of exclusion.
            half = float(max(width[:,i])/2.)
            polygon = axis.buffer(half,cap_style="flat")
            strip[i].append(polygon)
            channels.append(dict(channel=index,up=net.node_ids[up],down=net.node_ids[down],
                                 tide_m=z,length_m=length,axis_length_m=axis.length,
                                 intrusion_m=zone.intersection(axis).length,
                                 gap_m=separation,largest_half_width_m=half,
                                 model_m2=modeled[i],overlap_m2=zone.intersection(polygon).area))
    nodes = {k["id"]:sh.Point(utm(k["lon"],k["lat"])) for k in data["nodes"]}
    pools,obstacles = [],[]
    for pool in data["pools"]:
        contacts = [i for i in pool.get("nodes",[]) if i in nodes]
        distance = min((zone.distance(nodes[i]) for i in contacts),default=None)
        locations = []
        for shell in pool.get("outline",[]):
            body = sh.make_valid(sh.Polygon(np.array(utm(*np.array(shell).T)).T))
            locations.append(body)
        overlap = 0.
        if locations:
            mask = sh.union_all(locations)
            overlap = zone.intersection(mask).area
            obstacles.append(mask)
        if "lon" in pool:
            where = sh.Point(utm(pool["lon"],pool["lat"]))
            distance = min(distance,zone.distance(where)) if distance is not None else zone.distance(where)
        pools.append((pool["id"],distance,overlap,pool["area_m2"],contacts))
    names = [dict(name=p,distance_m=d,overlap_m2=a,area_m2=area,nodes=c)
             for p,d,a,area,c in pools if ":" not in p or a>0. or (d is not None and d<1000.)]
    summary = dict(pools=len(pools),known=names,
                   flood_minimum_m=min(d for p,d,_,_,_ in pools if ":" in p and d is not None),
                   nearest_other_m=min(d for p,d,_,_,_ in pools if d is not None and p!="liberty"),
                   nearest_unlocated=[p for p,d,_,_,_ in pools if d is None],
                   other_pool_m2=sum(a for p,_,a,_,_ in pools if p!="liberty"))
    sites = []
    for name,pos in (("north",LHT_N),("south",LHT_S)):
        site = sh.Point(pos)
        for channel in sorted(grid,key=lambda k:site.distance(grid[k]))[:3]:
            sites.append(dict(site=name,channel=channel,station_to_axis_m=site.distance(grid[channel]),
                              progress=grid[channel].project(site,normalized=True),
                              inside_distance_m=site.distance(zone),distance_to_bank_m=site.distance(zone.boundary)))
    return summary,channels,sites,[sh.union_all(p+obstacles) for p in strip]


def window(terrain,temp):
    assert digest(HERE/"mapped_banks.py")==TRACE_HASH
    path = sh.Polygon(BANK)
    old = sh.Polygon(xy(TRACE))
    assert path.is_valid and path.intersection(old).area==0.
    ry,rx = indices(BANK)
    y0,x0 = int(ry.min())-100,int(rx.min())-100
    y1,x1 = int(ry.max())+101,int(rx.max())+101
    with terrain.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest()==SOURCE
    with TemporaryDirectory(dir=temp) as scratch:
        raster = Path(scratch)/"ground.tif"
        with ZipFile(terrain) as z,raster.open("xb") as dst,z.open(TIFF) as src:
            shutil.copyfileobj(src,dst)
        with tifffile.TiffFile(raster) as image:
            data = image.asarray(out="memmap")
            dem = data[y0:y1,x0:x1].astype(float)
            del data
    dem[~np.isfinite(dem)|(abs(dem)>=200.)] = np.nan
    xx = 561980.+np.arange(x0,x1)*10.
    yy = 4297610.-np.arange(y0,y1)*10.
    zone = sh.contains_xy(path,xx[None,:],yy[:,None])

    def track(points):
        axis = sh.LineString(points)
        markers = np.zeros_like(zone)
        y,x = indices(sh.get_coordinates(sh.line_interpolate_point(axis,np.arange(0.,axis.length,5.))))
        markers[y-y0,x-x0] = True
        return markers,distance_transform_edt(~markers)*10.

    return path,xx,yy,dem,zone,track(ARM_N),track(ARM_S)


def independent(alt,xx,yy,dem,zone):
    with alt.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==DEM
    with alt.open() as f:
        header = dict(f.readline().split() for _ in range(6))
        assert int(header["ncols"])==2426 and int(header["nrows"])==7948
        assert float(header["cellsize"])==1.
        raster = np.loadtxt(f,dtype=np.float32)
    assert raster.shape==(7948,2426)
    inside = raster!=float(header["NODATA_value"])
    ix = np.floor(xx-float(header["xllcorner"])).astype(int)
    iy = raster.shape[0]-1-np.floor(yy-float(header["yllcorner"])).astype(int)
    ok = (iy[:,None]>=0)&(iy[:,None]<raster.shape[0])&(ix[None,:]>=0)&(ix[None,:]<raster.shape[1])
    sampled = np.full(zone.shape,np.nan)
    i,j = np.nonzero(ok)
    sampled[i,j] = raster[iy[i],ix[j]]
    shared = zone & np.isfinite(dem) & ok & (sampled!=float(header["NODATA_value"]))
    offset = dem[shared]-sampled[shared]
    source = dict(usgs_cells=int(inside.sum()),overlap_cells=int(shared.sum()),
                  median_difference_m=float(np.median(offset)),mae_m=float(abs(offset).mean()),
                  p95_m=float(np.quantile(abs(offset),.95)))
    wet = [dict(tide_m=z,survey_m2=int((inside&(raster<z)).sum()),common_m2=int(shared.sum())*100,
                common_grid_m2=int((shared&(dem<z)).sum())*100,common_survey_m2=int((shared&(sampled<z)).sum())*100)
           for z in TIDE]
    return source,wet



def opening_sections(xx,yy,dem):
    for name,coord,cuts in (("north",LHT_N,ARM_N),("south",LHT_S,ARM_S)):
        u,v = cuts[-1]-cuts[-2]
        across = np.array([-v,u])/np.hypot(u,v)
        off = np.arange(-250.,251.,10.)
        px,py = (np.array(coord)+off[:,None]*across).T
        c = np.rint((px-xx[0])/10.).astype(int)
        r = np.rint((yy[0]-py)/10.).astype(int)
        heights = dem[r,c]
        for z in TIDE:
            groups,_ = label(heights<z)
            middle = len(groups)//2
            mask = (groups==groups[middle])&(groups>0)
            depth = z-heights[mask]
            yield dict(opening=name,tide_m=z,pixels=int(mask.sum()),width_m=float(mask.sum()*10),
                       mean_depth_m=float(depth.mean()) if mask.any() else None,
                       area_m2=float(depth.sum()*10.),cut_limit=bool(mask[0] or mask[-1]),
                       unresolved=bool(not mask.any() or mask[0] or mask[-1]))


def connected(case,order,dem,mask,top,bottom,occupied):
    structure = generate_binary_structure(2,order)
    previous = np.zeros_like(mask)
    for z,reserved in zip(TIDE,occupied,strict=True):
        wet = dem<z
        cells = wet&mask
        groups,_ = label(cells,structure=structure)
        reaches = []
        count = []
        for end in (top,bottom):
            contacts = contact(wet,mask,end,structure)
            count.append(int(contacts.sum()))
            reaches.append(np.isin(groups,np.unique(groups[contacts])))
        a,b = reaches
        selected = a|b
        assert not (previous&~selected).any()
        previous = selected
        yield dict(case=case,neighbors=order*4,tide_m=z,wet_m2=int(cells.sum())*100,
                   north_contacts=count[0],south_contacts=count[1],north_m2=int(a.sum())*100,
                   south_m2=int(b.sum())*100,common_m2=int((a&b).sum())*100,
                   connected_m2=int(selected.sum())*100,excluded_m2=int((reserved&selected).sum())*100,
                   clean_m2=int((selected&~reserved).sum())*100)


def pair(rows):
    base = json.loads((LIBERTY/"partition.json").read_bytes())
    native = np.interp(TIDE,*base["native_table"])
    with (LIBERTY/"footprints.csv").open() as f:
        old = {(r["footprint"],int(r["neighbors"]),float(r["tide_m"])):int(r["connected"])*100
               for r in csv.DictReader(f) if r["method"]=="third"}
    for case in ("central","trim","expand"):
        for neighbors in (4,8):
            group = [r for r in rows if r["case"]==case and r["neighbors"]==neighbors]
            assert [r["tide_m"] for r in group]==list(TIDE)
            original = np.array([old[case,neighbors,z] for z in TIDE])
            for name in ("wet_m2","connected_m2","clean_m2"):
                area = np.array([r[name] for r in group])
                before = native-original
                after = before-area
                def integration(x):
                    return float(np.sum(np.diff(TIDE)*(x[1:]+x[:-1])*.5))
                v0,v1 = integration(before),integration(after)
                reduced = abs(before)>abs(after)
                linked = min(group[2]["north_contacts"],group[2]["south_contacts"],group[2]["common_m2"])>0
                yield dict(case=case,neighbors=neighbors,method=name,liberty=original.tolist(),
                           native=native.tolist(),holland=area.tolist(),before_m2=before.tolist(),
                           after_m2=after.tolist(),mtl_better=bool(reduced[2]),levels_better=int(reduced.sum()),
                           old_volume_error_m3=v0,new_volume_error_m3=v1,mtl_path=linked,
                           supported=bool(reduced[2] and reduced.sum()>=3 and linked and abs(v1)<abs(v0)))


def run(base,terrain,layout,photo,archive,out):
    assert digest(layout)==GRID and digest(photo)==PHOTO and digest(archive/"north.jpg")==NORTHTILE
    path,xx,yy,dem,zone,top,bottom = window(terrain,out.parent)
    proof,channels,sites,overlap = get_surface(base,layout,path)
    reserved = [sh.contains_xy(mask,xx[None,:],yy[:,None]) for mask in overlap]
    info,other = independent(archive/"LHT15_dem.txt",xx,yy,dem,zone)
    rows = []
    for case,region in (("central",zone),("trim",binary_erosion(zone)),("expand",binary_dilation(zone))):
        for order in (1,2):
            rows.extend(connected(case,order,dem,region,top,bottom,reserved))
    pairs = list(pair(rows))
    record = dict(proof=proof,geometry=GRID,source_hash=SOURCE,photo=PHOTO,north=NORTHTILE,
                  north_url=NORTH_URL,shape=TRACE_HASH,usgs=DEM,agency=info,estimates=pairs,
                  inside_m2=int(zone.sum())*100,traced_m2=path.area,
                  nodata=int((zone&~np.isfinite(dem)).sum()))
    out.mkdir(mode=0o700)
    for title,items in (("channels",channels),("contacts",sites),("surface",other),("connected",rows),
                        ("openings",list(opening_sections(xx,yy,dem)))):
        write(out/(title+".csv"),items)
    (out/"inventory.json").write_text(json.dumps(record,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
