"""Confirm survey support and data lineage without reading flow or forecast values."""
import hashlib
import json
from pathlib import Path
import re
import sys
import tomllib
import zipfile

from pyproj import Transformer
from shapely import LineString, Point

HERE = Path(__file__).resolve().parent
CHECK = HERE.parent / "fork_inflow_20261231" / "pages.json"
ARCHIVE = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
CONFIG = "48d13739926e92a2dd7e7bff6f35dd14ae80da25e42f25571f88f59dc43e860b"
CHANNEL_FT = (14037,18880,17341,11828,24178)
FT = .3048
MID = .5
OUTPUT = 11615 / CHANNEL_FT[-1]


def digest(file):
    with file.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()


def identity(station,config,records):
    page = json.loads(CHECK.read_text())["FPT.html"]
    assert digest(station)==page["sha256"]==records["CDEC"]["sha256"]
    assert records["CDEC"]["url"]==page["url"]
    assert records["CDEC"]["position"]==page["coordinates"][::-1]
    text = " ".join(re.sub(r"<[^>]+>"," ",station.read_text()).split())
    assert "Operator US Geological Survey" in text
    assert "20 ( event ) ( FLOW ) DATA XCHG-USGS API" in text
    assert "20 ( daily ) ( FLOW ) COMPUTED" in text
    assert digest(config)==CONFIG
    live = tomllib.loads(config.read_text())["live"]
    inputs = [f for f in live if f["path"]=="/FILL+CHAN/RSAC155/FLOW//15MIN/"]
    assert len(inputs)==1
    rule = inputs[0]
    assert rule["site"]==records["USGS"]["ident"] and rule["source"]=="usgs"
    assert rule["average_h"]==25 and rule["parameter"]=="discharge" and rule["units"]=="CFS"
    assert rule["forecast"]["point"]==records["CNRFC"]["ident"]
    assert records["CNRFC"]["usgs_link"].endswith("/"+rule["site"])
    return rule


def project(lon,lat,epsg=4326):
    return Point(Transformer.from_crs(epsg,26910,always_xy=True).transform(lon,lat))


def grid(path):
    assert digest(path)==ARCHIVE
    with zipfile.ZipFile(path) as z:
        g = json.loads(z.read("geometry.json"))
    nodes = {n["id"]:n for n in g["nodes"] if 330<=n["id"]<=335}
    xy = {k:project(v["lon"],v["lat"]) for k,v in nodes.items()}
    lines = {}
    convert = Transformer.from_crs(4326,26910,always_xy=True)
    for row,line in zip(g["elements"],g["lines"],strict=True):
        c = row["id"]
        if not 410<=c<=414:
            continue
        a,b = row["up"],row["down"]
        assert a==c-80 and b==a+1 and c not in lines
        geom = LineString([convert.transform(x,y) for x,y in line])
        if Point(geom.coords[0]).distance(xy[a])>Point(geom.coords[-1]).distance(xy[a]):
            geom = LineString(geom.coords[::-1])
        assert Point(geom.coords[-1]).distance(xy[b])<Point(geom.coords[0]).distance(xy[b])
        lines[c] = geom
    assert len(lines)==5
    return nodes,xy,lines

def measure(archive,station,config):
    source = json.loads((HERE/"catalog.json").read_text())
    rule = identity(station,config,source)
    nodes,xy,lines = grid(archive)
    agency = {}
    axis = lines[414]
    part = sum(lines[i].length for i in range(410,414))
    def hydraulic(fraction):
        return FT * (sum(CHANNEL_FT[:-1])+fraction*CHANNEL_FT[-1])

    for site in ("CDEC","USGS","CNRFC"):
        coord = source[site]["position"]
        state = 4269 if site=="USGS" else 4326
        point = project(*coord,state)
        diagnostic = project(*coord,4326 if state==4269 else 4269)
        distances = {k:x.distance(point) for k,x in lines.items()}
        nearest = min(distances,key=distances.get)
        u = axis.project(point,normalized=True)
        assert 0<=u<=1
        agency[site] = dict(frame=state,reference_shift_m=point.distance(diagnostic),
                            closest_of_five=nearest,origin_direct_m=xy[330].distance(point),
                            lateral_m=distances[414],fraction_414=u,
                            total_mapped_m=part+axis.length*u,total_model_m=hydraulic(u),
                            model_minus_midpoint_m=hydraulic(u)-hydraulic(MID),
                            model_minus_output_m=hydraulic(u)-hydraulic(OUTPUT))
    segments = {k:dict(map_m=v.length,model_m=CHANNEL_FT[k-410]*FT,
                       start_gap_m=Point(v.coords[0]).distance(xy[k-80]),
                       end_gap_m=Point(v.coords[-1]).distance(xy[k-79])) for k,v in lines.items()}
    same = project(*source["CDEC"]["position"]).distance(project(*source["USGS"]["position"],4269))
    return dict(geometry=ARCHIVE,config=CONFIG,catalog=digest(HERE/"catalog.json"),
                upstream=[nodes[330]["lon"],nodes[330]["lat"]],crosswalk=agency,
                sites_apart_m=same,segments=segments,midpoint_m=hydraulic(MID),
                output_m=hydraulic(OUTPUT),source_rule=rule)


if __name__=="__main__":
    assert len(sys.argv)==5
    result = measure(*map(Path,sys.argv[1:4]))
    text = json.dumps(result,indent=2,allow_nan=False)+"\n"
    out = Path(sys.argv[4])
    if out.exists():
        assert json.loads(out.read_text())==json.loads(text)
    else:
        with out.open("x") as f:
            f.write(text)
    print(text)
