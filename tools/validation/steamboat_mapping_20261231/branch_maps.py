"""Static alignment and resistance checks at the Steamboat and Sutter gauges."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from pyproj import Transformer
import shapely as sh
import tifffile

from common_water import STATIONS,places
from control import ARCHIVE,CASES,origin,digest
from fdmr_plugins.dsm2 import network
from gate_check import write
from locations import ARCHIVE as GRID
from overflow import datum
from stair_terrain import SOURCE,TIFF,indices,resistance
from trace_spur import axes

LEVELS = (.5,1.,1.5,2.,2.5)
ID = {"SUT":379,"SSS":383}
OPERATORS = {"SUT":("12/19/2025",-121.579,38.32917),"SSS":("12/10/2025",-121.587,38.28472)}
IMAGE = "ee5b98d9a16e95040d10f4c825329d0e10ddbe989710e6d453ee7159e43b81be"
PIXELS = {
    "SUT":((906,580),(885,572),(872,564),(848,544),(837,531),(823,512),
           (809,499),(793,487),(775,482),(756,478),(753,477)),
    "SSS":((951,1074),(932,1080),(904,1094),(870,1113),(853,1126),(842,1139),
           (830,1163),(821,1188),(813,1205),(808,1234),(802,1256),(795,1294),
           (785,1347),(778,1384),(775,1412),(777,1443),(774,1465),(764,1480),
           (742,1500),(714,1522),(696,1545),(685,1560),(680,1578),(681,1602),
           (682,1633),(679,1650),(672,1669),(660,1689),(650,1705),(650,1720),(652,1731))
}
PROJECT = Transformer.from_crs(4326,26910,always_xy=True).transform
NAD83 = Transformer.from_crs(4269,26910,always_xy=True).transform


def catalog(code,folder):
    attrs = json.loads((folder/(code+"-federal.json")).read_bytes())
    operator,usbr_x,usbr_y = OPERATORS[code]
    loc = attrs["geometry"]["coordinates"]
    attr = attrs["properties"]
    assert attr["vertical_datum"]=="NAVD88" and attr["original_horizontal_datum"]=="NAD83"
    info = " ".join(re.sub(r"<[^>]+>"," ",(folder/(code+"-state.html")).read_text()).split())
    assert operator in info and "US Bureau of Reclamation" in info
    assert "FLOW, RIVER DISCHARGE , CFS 20" in info
    lon = float(re.search(r"Longitude ([-0-9.]+)",info)[1])
    lat = float(re.search(r"Latitude ([-0-9.]+)",info)[1])
    return ({"CDEC":(lon,lat),"USGS":loc,"USBR":(usbr_x,usbr_y)},
            dict(operator_date=operator,legacy_site=attrs["id"],vertical=attr["vertical_datum"],
                 zero_ft=attr["altitude"],legacy_accuracy=attr["horizontal_positional_accuracy"],
                 location_method=attr["horizontal_position_method_name"],
                 state_datum="NAVD88" if "10/1/2005 - present: NAVD 1988" in info else "unconfirmed"))


def locate(code,folder,line,geometry,nseg,length):
    locations,metadata = catalog(code,folder)
    image = sh.LineString(np.asarray(PIXELS[code])*[5.,-5.]+[620002.5,4245997.5])
    metadata.update(trace_m=image.length,line_m=line.length,model_m=length,segments=nseg,
                    max_line_difference_m=sh.hausdorff_distance(image,line,densify=.1))
    metadata["neighbors"] = {k:float(image.distance(v)) for k,v in geometry.items()
                             if image.distance(v)<250. and k!=ID[code]}
    matches = []
    for agency,coord in locations.items():
        station = sh.Point(PROJECT(*coord))
        f = line.project(station,normalized=True)
        k = min(int(f*nseg),nseg-1)
        other = min([v.distance(station) for key,v in geometry.items() if key!=ID[code]])
        matches.append(dict(code=code,agency=agency,lon=coord[0],lat=coord[1],
                            utm_x=station.x,utm_y=station.y,channel=ID[code],
                            nad83_shift_m=station.distance(sh.Point(NAD83(*coord))),
                            line_fraction=f,from_start_m=line.length*f,from_end_m=line.length*(1.-f),
                            midpoint_shift_m=line.length*(f-.5),numerical_shift_m=length*(f-.5),
                            segment=k,within_segment=nseg*f-k,off_axis_m=line.distance(station),
                            nearest_other_m=other,photo_fraction=image.project(station,normalized=True),
                            photo_distance_m=image.distance(station)))
    return metadata,matches,image


def terrain(path,profiles,out):
    vertices = np.vstack([sh.get_coordinates(r) for r in profiles])
    r,c = indices(vertices)
    y0,y1 = int(r.min())-65,int(r.max())+66
    x0,x1 = int(c.min())-65,int(c.max())+66
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest()==SOURCE
    with TemporaryDirectory(dir=out.parent) as tmp:
        raw = Path(tmp)/"bed.tif"
        with ZipFile(path) as archive,archive.open(TIFF) as source,raw.open("xb") as dest:
            shutil.copyfileobj(source,dest)
        with tifffile.TiffFile(raw) as tif:
            data = tif.asarray(out="memmap")
            local = data[y0:y1,x0:x1].astype(float)
            del data
    local[~np.isfinite(local)|(abs(local)>=200.)] = np.nan

    def select(points):
        row,col = indices(points)
        return local[row-y0,col-x0]
    return select


def soundings(code,folder,sample):
    meta = folder/(code+"-layer.json")
    data = [folder/(code+"-point.json"),*sorted(folder.glob(code+"-extra*.json"))]
    if not meta.exists() or not data[0].exists():
        return dict(available=False)
    definition = json.loads(meta.read_bytes())
    assert "NAVD88" in definition["description"] and "Vertical Units: Feet" in definition["description"]
    pages = [json.loads(p.read_bytes()) for p in data]
    assert all(p["spatialReference"]["wkid"]==26910 for p in pages)
    points = [r for p in pages for r in p["features"]]
    if not points:
        return dict(available=False)
    record = [p["attributes"] for p in points]
    coords = np.array([(p["geometry"]["x"],p["geometry"]["y"]) for p in points])
    nominal = np.array([(p["Easting_NAD83_m"],p["Northing_NAD83_m"]) for p in record])
    assert len(set(p["OBJECTID"] for p in record))==len(record)
    np.testing.assert_allclose(coords,nominal,atol=.01,rtol=0.)
    based = sample(coords)
    obs = np.array([p["Elevation"] for p in record],dtype=float)
    ok = np.isfinite(obs)&np.isfinite(based)
    ix = np.column_stack(indices(coords))
    keys,index = np.unique(ix[ok],axis=0,return_inverse=True)
    held = np.array([np.median(obs[ok][index==i]) for i in range(len(keys))])
    ground = np.array([based[ok][index==i][0] for i in range(len(keys))])
    return dict(available=True,title=definition["name"],rows=len(record),cells=len(keys),
                truncated=bool(pages[-1].get("exceededTransferLimit",False)),
                declared_feet_mae_m=float(abs(.3048*held-ground).mean()),
                alternative_metres_mae_m=float(abs(held-ground).mean()),
                declared_feet_nonzero=int(np.count_nonzero(held)),
                files={r.name:digest(r) for r in (meta,*data)})


def native(level,shape):
    z,w,p = map(np.asarray,shape)
    t = np.r_[z[z<level],level]
    span = np.interp(t,z,w)
    area = np.sum(np.diff(t)*(span[1:]+span[:-1])*.5)
    return np.array([span[-1],area,np.interp(level,z,p)])


def normal(line,distance,neighbors,tangent):
    step = tangent*.5
    mid = np.asarray(line.interpolate(distance).coords[0])
    first = np.asarray(line.interpolate(max(0.,distance-step)).coords[0])
    last = np.asarray(line.interpolate(min(line.length,distance+step)).coords[0])
    v = last-first
    across = np.array([-v[1],v[0]])/np.linalg.norm(v)
    half = 500.
    for sign in (1.,-1.):
        ray = sh.LineString((mid,mid+sign*half*across))
        for candidate in neighbors:
            if ray.intersects(candidate):
                gap = sh.Point(mid).distance(ray.intersection(candidate))
                half = min(half,gap)
    span = min(50,int(half/10.))
    offsets = np.arange(-span,span+1)*10.
    return mid,across,mid+offsets[:,None]*across


def cross(depth,extra,center=0):
    at = len(depth)//2+center
    if len(depth)<3 or at<0 or at>=len(depth) or not depth[at]>0:
        return dict(status="no_wet_centre")
    i = j = at
    while i>0 and depth[i-1]>0.:
        i -= 1
    while j+1<len(depth) and depth[j+1]>0.:
        j += 1
    if i==0 or j==len(depth)-1:
        return dict(status="intersects_or_unbounded")
    if not np.isfinite(depth[i-1:j+2]).all():
        return dict(status="incomplete")
    section = depth[i:j+1]
    side = 10.*float(np.nansum(np.maximum(0.,np.r_[depth[:i],depth[j+1:]])))
    if extra==-1:
        section = section[1:-1]
    if extra==1:
        section = np.pad(section,1,mode="edge")
    if not len(section):
        return dict(status="narrow")
    width = 10.*len(section)
    area = 10.*section.sum()
    perimeter = np.hypot(5.,section[0])+np.hypot(5.,section[-1])+np.hypot(10.,np.diff(section)).sum()
    return dict(status="wet",width=width,area=float(area),perimeter=float(perimeter),
                minimum=-10.*(len(depth)//2-i+extra)-5.,maximum=10.*(j-len(depth)//2+extra)+5.,
                separate_wet_area=side)


def profiles(net,code,geometry,sensor,photo,sample):
    j = net.channel_ids.index(ID[code])
    u,v,length,n,sections = net.channels[j]
    all_sections = [s for pair in zip(sections[:-1],net.midpoints[j],strict=True) for s in pair]+[sections[-1]]
    stored = {z:np.stack([native(z,p) for p in all_sections]) for z in LEVELS}
    fractions = np.linspace(0.,1.,len(all_sections))
    line = geometry[ID[code]]
    others = [p for a,p in geometry.items() if a!=ID[code] and line.distance(p)<500.]
    arrangements = (("primary",100,0,0),("short",50,0,0),("long",200,0,0),
                    ("narrow",100,-1,0),("wide",100,1,0),("left",100,0,1),
                    ("right",100,0,-1),("aerial",100,0,0))
    for name,tangent,banks,center in arrangements:
        axis = photo if name=="aerial" else line
        edges = np.r_[np.arange(0.,axis.length,100.),axis.length]
        cuts = [("transect",axis.interpolate(.5*(x+y)),y-x) for x,y in zip(edges[:-1],edges[1:],strict=True)]
        cuts += [(r["agency"],sh.Point(r["utm_x"],r["utm_y"]),0.) for r in sensor]
        cuts += [("midpoint",axis.interpolate(.5,normalized=True),0.)]
        for station,point,span in cuts:
            distance = axis.project(point)
            frac = distance/axis.length
            mid,normal_axis,coords = normal(axis,distance,others,tangent)
            offset = float(np.dot(np.asarray(point.coords[0])-mid,normal_axis))
            bed = sample(coords)
            for z in LEVELS:
                w,a,p = [np.interp(frac,fractions,values) for values in stored[z].T]
                value = cross(z-bed,banks,center)
                detail = dict(site=code,method=name,location=station,water_m=z,channel=ID[code],
                              fraction=frac,span_m=span,available_m=(len(bed)-1)*5.,
                              missing=int((~np.isfinite(bed)).sum()),lateral_m=offset,n=n,
                              model_length_m=length,plan_length_m=axis.length,
                              model_area=a,model_width=w,model_perimeter=p,model_drag=resistance(a,p,n),
                              status=value["status"],width=None,area=None,perimeter=None,minimum=None,
                              maximum=None,separate_wet_area=None,inside=None,drag=None)
                if value["status"]=="wet":
                    detail.update(value,drag=resistance(value["area"],value["perimeter"],n),
                                  inside=bool(value["minimum"]<=offset<=value["maximum"]))
                yield detail


def summarize(data):
    for code,method,stage in sorted({(r["site"],r["method"],r["water_m"]) for r in data}):
        batch = [r for r in data if (r["site"],r["method"],r["water_m"])==(code,method,stage)]
        transects = [r for r in batch if r["location"]=="transect"]
        active = [r for r in transects if r["status"]=="wet"]
        total = sum(r["span_m"] for r in transects)
        valid = sum(r["span_m"] for r in active)
        assert 0.<valid<=total
        def mean(field):
            return sum(r[field]*r["span_m"] for r in active)/valid
        ratio = batch[0]["model_length_m"]/total
        yield dict(site=code,method=method,water_m=stage,resolved=len(active),expected=len(transects),
                   valid_m=valid,support=valid/total,area_m2=mean("area"),model_area_m2=mean("model_area"),
                   width_m=mean("width"),model_width_m=mean("model_width"),
                   drag=mean("drag")*valid,model_drag=mean("model_drag")*valid*ratio,
                   ratio=mean("drag")/(mean("model_drag")*ratio),
                   shape_ratio=mean("drag")/mean("model_drag"),
                   side_sections=sum(r["separate_wet_area"]>0 for r in active),
                   missing=sum(r["missing"] for r in transects))


def run(base,terrain_zip,layout,evidence,out):
    assert digest(layout)==GRID and digest(evidence/"stream.jpg")==IMAGE
    audit = datum(base)
    assert audit["grid"]=="NAVD88"
    lines = axes(layout)
    collect = terrain(terrain_zip,[lines[k] for k in ID.values()],out)
    tf = base/ARCHIVE
    clock = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    net,_ = network.read(tf,origin(tf,clock),2)
    static = json.loads((evidence/"meta.json").read_bytes())
    assert all(digest(evidence/name)==data["sha256"] for name,data in static.items())
    info = dict(terrain=SOURCE,geometry=GRID,frame=IMAGE,inputs=static,datum=audit,catalog={})
    positions,sections = [],[]
    for code,reach in ID.items():
        assert STATIONS[code]==reach and places()[list(STATIONS).index(code)]==.5
        j = net.channel_ids.index(reach)
        u,v,length,n,forms = net.channels[j]
        meta,points,photo = locate(code,evidence,lines[reach],lines,len(forms)-1,length)
        meta.update(upstream=net.node_ids[u],downstream=net.node_ids[v],roughness=n,
                    secondary=soundings(code,evidence,collect))
        info["catalog"][code] = meta
        positions.extend(points)
        sections.extend(profiles(net,code,lines,points,photo,collect))
    out.mkdir(mode=0o700)
    write(out/"coordinates.csv",positions)
    write(out/"normal.csv",sections)
    write(out/"comparison.csv",list(summarize(sections)))
    (out/"evidence.json").write_text(json.dumps(info,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
