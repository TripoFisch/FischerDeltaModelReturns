"""Estimate visible surface and local optical paths using declared masks, with negative controls."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import label
from shapely import Polygon, contains_xy

from masks import BOUNDARIES, LINKS, X,Y,S, STARTS
from read_cogs import WEST,SOUTH,EAST,NORTH, candidates, digest
from gate_check import write

GROUPS = dict(prior=STARTS[:2],october=STARTS[2:4],november=STARTS[4:])
OFFSETS = {"fixed":(0,0),"east":(1,0),"west":(-1,0),"north":(0,-1),"south":(0,1)}


def rect(x,y,corners):
    a,b,c,d = corners
    return (x>=a)&(x<c)&(y>=b)&(y<d)


def geometry(step,translation):
    dx,dy = OFFSETS[translation]
    px = np.arange(WEST+.5*step,EAST,step)-step*dx
    py = np.arange(NORTH-.5*step,SOUTH,-step)+step*dy
    # Compare UTM coordinates directly, testing whole-cell offsets for registration sensitivity.
    x,y = np.meshgrid((px-X)/S,(Y-py)/S)
    regions = {name:contains_xy(Polygon(boundary),x,y) for name,boundary in BOUNDARIES.items()}
    paths = {name:tuple(rect(x,y,code) for code in polygons) for name,polygons in LINKS.items()}
    assert all(m.any() for m in regions.values())
    assert all(m.any() and not ((a|b)&~m).any() and not (a&b).any() for m,a,b in paths.values())
    return regions,paths


def maps(geodata,receipt):
    with np.load(geodata,allow_pickle=False) as z:
        data = {k:z[k] for k in ("scl","green","nir")}
    for key,tile in data.items():
        assert digest(tile.tobytes())==receipt["assets"][key]["hash"]
    scl = data["scl"]
    ok = np.isin(scl,(4,5,6))
    wet = scl==6
    yield "scene",20,ok,wet
    layers = []
    valid = np.repeat(np.repeat(ok,2,axis=0),2,axis=1)
    for name in ("green","nir"):
        meta = receipt["assets"][name]["metadata"]
        assert meta["scale"]==.0001 and meta["offset"]==-.1 and meta["nodata"]==0
        assert valid.shape==data[name].shape
        valid &= data[name]!=meta["nodata"]
        # The equal scale cancels in the normalized difference. Work in signed counts.
        layers.append(data[name].astype(float)-1000.)
    green,nir = layers
    valid &= (green+nir)>0.
    for name,limit in (("green",0.),("strict",.5)):
        yield name,10,valid,valid&((green-nir)>limit*(green+nir))


def count(region,ok,wet,step):
    n = int(region.sum())
    count = int((ok&region).sum())
    water = int((wet&region).sum())
    assert 0<=water<=count<=n
    return dict(total=n,valid=count,water=water,covered=count>=.8*n,hectares=water*step**2/1.e4,
                fraction=water/count if count else None,low=water/n,high=(n-count+water)/n)


def path_exists(wet,a,b,diagonal):
    z,_ = label(wet,structure=np.ones((3,3)) if diagonal else None)
    return bool(np.intersect1d(z[a&wet],z[b&wet]).size)


def process(stamp,ok,wet,step,layout):
    regions,segments = layout
    rows = {k:count(region,ok,wet,step) for k,region in regions.items()}
    water = rows["river"]
    farm = rows["field"]
    controls = bool(water["covered"] and farm["covered"] and
                    water["fraction"]>=.8 and farm["fraction"]<=.2)
    seen = []
    for name,r in rows.items():
        seen.append(dict(**stamp,site=name,**r,controls=controls,use=controls and r["covered"]))
    paths = []
    for name,(area,start,end) in segments.items():
        values = count(area,ok,wet,step)
        a = int((ok&start).sum())
        b = int((ok&end).sum())
        support = bool(controls and values["covered"] and min(a,b)>0)
        four = path_exists(wet&area,start,end,False) if support else None
        eight = path_exists(wet&area,start,end,True) if support else None
        assert not four or eight
        paths.append(dict(**stamp,site=name,**values,controls=controls,a=a,b=b,use=support,
                          adjacent=four,diagonal=eight))
    return seen,paths


def aggregate(rows,keys):
    groups = defaultdict(list)
    for r in rows:
        groups[r["period"],r["method"],r["translation"],r["site"]].append(r)
    for (group,test,shift,site),values in sorted(groups.items()):
        good = [r for r in values if r["use"]]
        info = dict(period=group,method=test,translation=shift,site=site,passes=len(values),
                    usable=len(good),eligible=len(good)>=2)
        for k in keys:
            v = [row[k] for row in good]
            info[k] = float(np.median(v)) if v else None
        yield info


def run(folder,out):
    layouts = {(p,o):geometry(p,o) for p in (10,20) for o in OFFSETS}
    catalog = {}
    scenes,paths = [],[]
    for d,r,source in candidates(folder,"c1"):
        dest = folder/r["id"]
        meta = json.loads((dest/"receipt.json").read_bytes())
        assert meta["source_sha256"]==digest(source.read_bytes()) and meta["id"]==r["id"]
        catalog[r["id"]] = meta
        group, = [k for k,dates in GROUPS.items() if d in dates]
        for name,step,ok,wet in maps(dest/"window.npz",meta):
            for translation in OFFSETS:
                stamp = dict(day=d,time=meta["time"],period=group,method=name,step=step,translation=translation)
                seen,route = process(stamp,ok,wet,step,layouts[step,translation])
                scenes.extend(seen)
                paths.extend(route)
    out.mkdir(mode=0o700)
    pairs = (("areas",scenes),("paths",paths),
             ("coverage",list(aggregate(scenes,("fraction","low","high","hectares")))),
             ("continuity",list(aggregate(paths,("adjacent","diagonal")))))
    for key,records in pairs:
        write(out/(key+".csv"),records)
    (out/"receipts.json").write_text(json.dumps(catalog,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
