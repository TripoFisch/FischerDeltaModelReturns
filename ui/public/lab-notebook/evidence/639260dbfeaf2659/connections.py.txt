"""Read static Liberty Island topology and geometry, with two published meter positions."""
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh

from control import ARCHIVE, CASES, origin, digest
from fdmr_plugins.dsm2 import network
from gate_check import write
from liberty_frame import FRAME, SIZE, link
from locations import utm
from trace_spur import axes

# CDFW 2016 orthophoto. Centreline west to east and pairs of opposite banks.
STAIR = ((243,535),(275,535),(383,532),(394,526),(394,381),(399,370),
         (543,369),(550,361),(549,229),(556,214),(570,210),(690,210))
WIDTHS = (((322,529),(322,540)), ((389,470),(400,470)),
          ((449,365),(449,377)),((542,291),(555,291)),((636,205),(636,217)))
NEW = (-121.692427777778,38.3078583333333)
PHOTO = "95d2558ba6a34616f0bd290baf13d49bb83f7f3ce5f0818fbc69e4b90cd9a862"
OLD = Path(__file__).resolve().parent.parent/"fork_downstream_20261231/receipt.json"
TIDE = np.array([2.0,2.6,4.22,5.8,6.2])*.3048


def xy(pixel):
    scale = (FRAME[2]-FRAME[0])/SIZE[0]
    assert scale==(FRAME[3]-FRAME[1])/SIZE[1]==5.
    return np.asarray([FRAME[0],FRAME[3]])+(np.asarray(pixel)+.5)*[scale,-scale]


def survey(base,archive,frames,out):
    labels = json.loads(OLD.read_bytes())["stations"]
    assert digest(frames/"liberty.jpg")==PHOTO
    tf = base/ARCHIVE
    ticks = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    net,run = network.read(tf,origin(tf,ticks),2)
    lines = axes(archive)
    local = []
    route = sh.LineString(xy(STAIR))
    gauge = {"CDEC":sh.Point(utm(*labels["SGG"]["coordinates"])),"USGS":sh.Point(utm(*NEW))}
    for key,point in [*gauge.items(),("Shag entry",sh.Point(route.coords[0])),
                      ("Cut entry",sh.Point(route.coords[-1]))]:
        i = min(lines,key=lambda j:lines[j].distance(point))
        assert i==(399 if key=="Cut entry" else 401)
        line = lines[i]
        local.append(dict(place=key,channel=i,axis_length_m=line.length,
                          cross_track_m=line.distance(point),fraction=line.project(point)/line.length))
    rows = []
    for code in range(390,406):
        j = net.channel_ids.index(code)
        u,v,length,rough,sections = net.channels[j]
        # Use the native endpoint and midpoint sections in Simpson quadrature.
        columns = [s for pair in zip(sections[:-1],net.midpoints[j],strict=True)
                   for s in pair]+[sections[-1]]
        width = np.array([np.interp(TIDE,s[0],s[1]) for s in columns])
        planar = length*(width[:-1:2]+4*width[1::2]+width[2::2]).mean(axis=0)/6.
        rows.append(dict(channel=code,up=net.node_ids[u],down=net.node_ids[v],
                         length_m=length,manning_n=rough,min_width_m=width[:,2].min(),
                         max_width_m=width[:,2].max(),mlw_km2=planar[1]/1e6,
                         mtl_km2=planar[2]/1e6,mhw_km2=planar[3]/1e6))
    pool = net.pool_names.index("liberty")
    curve,options,idx = net.pools[pool]
    assert not any(e==pool for e,_,_ in run.params)
    levels,areas = curve
    contacts = [(net.node_ids[k],a,b) for k,a,b,_,_ in options]
    path = [np.linalg.norm(xy(a)-xy(b)) for a,b in WIDTHS]
    connections = {str(i):[net.channel_ids[j] for j,c in enumerate(net.channels)
                            if net.node_ids.index(i) in c[:2]] for i in (317,318,319,321,322,323,316)}
    data = dict(archive=digest(archive),photo=PHOTO,uri=link(),frame=FRAME,scale_m=5,
                stair_length_m=route.length,visible_widths_m=path,gauge_distance_m=gauge["CDEC"].distance(gauge["USGS"]),
                liberty_slot=pool,node_coefficients=contacts,external_index=idx,tide_levels_m=TIDE.tolist(),
                liberty_km2=(np.interp(TIDE,levels,areas)/1e6).tolist(),pools=net.pool_names,
                flooded=net.flooded_names,connections=connections)
    out.mkdir(mode=0o700)
    write(out/"sites.csv",local)
    write(out/"surfaces.csv",rows)
    (out/"survey.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    print(data)


if __name__=="__main__":
    survey(*(Path(p) for p in sys.argv[1:]))
