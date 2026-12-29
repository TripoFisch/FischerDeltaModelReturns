"""Map disjoint display geometry to independent station and approach coordinates."""
import json
import os
from pathlib import Path

import numpy as np
import shapely as sh
from pyproj import Transformer

from discovery_lagoon_sources import OSM,ROOT
from marsh import HERE,sha,save

POINTS=Path(os.environ["RESEARCH"])/"input/pool_water.json"
EXPECTED="e8bfd0cf42b193a1f410a5d8e17aa2651b46753b30a0e53e0435da86ac384f6e"
MAP=Transformer.from_crs(4326,26910,always_xy=True)
ATTRIBUTION="© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright"


def read(file):return json.loads((HERE/file).read_bytes())


def parse(key,source):
    kind,code=key.split("/")
    path=ROOT/(key.replace("/","-")+".bin")
    assert sha(path)==source["digest"]
    elements=json.loads(path.read_bytes())["elements"]
    obj=next(q for q in elements if q["type"]==kind and q["id"]==int(code))
    assert source["version"]==obj["version"] and source["timestamp"]==obj["timestamp"]
    points={q["id"]:MAP.transform(q["lon"],q["lat"]) for q in elements if q["type"]=="node"}
    lines={q["id"]:sh.LineString([points[i] for i in q["nodes"]]) for q in elements if q["type"]=="way"}
    if kind=="way":
        shape=sh.Polygon(lines[obj["id"]])
    else:
        assert {r["role"] for r in obj["members"]}<={"outer","inner"}
        shell=sh.line_merge(sh.MultiLineString([lines[r["ref"]] for r in obj["members"] if r["role"]=="outer"]))
        holes=[lines[r["ref"]] for r in obj["members"] if r["role"]=="inner"]
        assert sh.is_ring(shell) and all(sh.is_ring(g) for g in holes)
        shape=sh.Polygon(shell,holes)
    assert sh.is_valid(shape) and shape.area>0.
    return shape


def read_inputs():
    a=read("node-197-geometry.json")
    b=read("discovery-gauge-support.json")
    receipt=read("discovery-lagoon-sources.json")
    assert sha(POINTS)==EXPECTED
    p=json.loads(POINTS.read_bytes())
    src=p["pools"]["discovery_bay"]
    assert all(key in src["source"] for key in OSM)
    shapes={k:parse(k,receipt[k]) for k in OSM}
    sites={n:v["utm"] for n,v in b["sites"].items() if n in ("DBI","DBD")}
    for name,record in a["traces"].items():
        for suffix,i in (("_mouth",0),("_inside",-1)):
            sites[name+suffix]=record["utm_m"][i]
    sites.update({n:a["nodes"][n]["utm"] for n in ("197","198")})
    return p["built"],src,shapes,sites


def main():
    date,src,shapes,sites=read_inputs()
    x,y=MAP.transform(*np.asarray(src["points"]).T)
    table=sh.points(x,y)
    covered=np.zeros(len(table),int)
    report={}
    matches={s:min(shapes,key=lambda k:shapes[k].distance(sh.Point(q))) for s,q in sites.items()}
    print(matches)
    for k,p in shapes.items():
        ids=sh.contains(p,table)
        covered+=ids
        names={name:float(p.distance(sh.Point(z))) for name,z in sites.items()}
        d={j:float(p.distance(g)) for j,g in shapes.items() if j!=k}
        report[k]=dict(bounds=p.bounds,area_m2=p.area,grid_count=int(ids.sum()),grid_fraction=ids.mean(),
                      mapped_nodes=names,gap_m=d)
        print(k,round(p.area),ids.sum(),[(s,round(v)) for s,v in names.items() if matches[s]==k])
        print({s:round(a) for s,a in d.items()})
    total=sum(p.area for p in shapes.values())
    west=matches["west_inside"]
    east=matches["east_inside"]
    connected=west==matches["DBD"] and east!=west
    print("west",west,"east",east,"DBD consistent",connected)
    result=dict(credit=ATTRIBUTION,sha=sha(POINTS),built=date,projection="EPSG:26910",pool_area_m2=src["area_m2"],
            sum_geometry_m2=total,n_grid=len(table),unmatched=int((covered==0).sum()),
            multiple=int((covered>1).sum()),entries=report,nearest=matches,locations=sites,
            western_fraction_pair=shapes[west].area/(shapes[west].area+shapes[east].area),
            western_fraction_all=shapes[west].area/total,connected=bool(connected))
    save("discovery-lagoon-basins.json",result)
    print("areas",result["western_fraction_pair"],result["western_fraction_all"],"unassigned",result["unmatched"])


if __name__=="__main__":main()
