"""Compare planned apertures, visible river and spur with the unmodified map axes."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile

import numpy as np
from PIL import Image
import shapely as sh

from locations import ARCHIVE, utm
from fit_plates import PHOTO, PERMIT

FINE = "2b72a65d8573f808fd403dddfc63c90b654515e0d62e7455c9a7bcbf84b39fc7"
SCALE = 1.
# Pixel centres on visible blue water, tracing the lower spur from river to inlet.
SPUR = ((530,2138),(512,2076),(484,2037),(450,2006),(432,1974),(434,1949),
        (448,1926),(480,1904),(540,1864),(598,1828),(625,1800),(641,1757),
        (659,1690),(670,1655))
NORTH = (1378,569)
INTERNAL = (728,764)
MOUTH = SPUR[0]
SOUTH = SPUR[-1]
# Width transects do not assume the direction of the river model.
CUTS = ((2,4),(4,6),(7,9),(10,12),(11,13))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def coords(pixel):
    return np.array([616300.5+SCALE*pixel[0], 4235499.5-SCALE*pixel[1]])


def axes(source):
    assert sha(source)==ARCHIVE
    with zipfile.ZipFile(source) as f:
        data = json.loads(f.read("geometry.json"))
    points = {v["id"]:np.array(utm(v["lon"],v["lat"])) for v in data["nodes"]}
    lines = {}
    for row,path in zip(data["elements"],data["lines"],strict=True):
        if len(path)<2:
            continue
        start = points[row["up"]]
        xy = np.array(utm(*np.asarray(path).T)).T
        if np.linalg.norm(xy[0]-start)>np.linalg.norm(xy[-1]-start):
            xy = xy[::-1]
        lines[row["id"]] = sh.LineString(xy)
    return lines


def water_width(rgb,i,j):
    x,y = SPUR[(i+j)//2]
    u,v = np.subtract(SPUR[j],SPUR[i])
    s = np.arange(-120,121)
    m,n = np.rint(np.array([x,y])+np.outer(s,[v,-u])/np.hypot(u,v)).astype(int).T
    r,g,b = rgb[n,m].astype(float).T
    wet = (b>1.08*g) & (g>1.5*r) & (r<65) & (g>24) & ((r+g+b)<225)
    if not wet[120]:
        return dict(origin=[x,y],width_m=None)
    lo,hi = 120,120
    while lo>0 and wet[lo-1]:
        lo -= 1
    while hi<240 and wet[hi+1]:
        hi += 1
    return dict(origin=[x,y],width_m=float((hi-lo+1)*SCALE),
                endpoints=[[int(m[k]),int(n[k])] for k in (lo,hi)])


def nearest(lines,pt,width):
    site = sh.Point(pt)
    ranked = sorted((float(axis.distance(site)),c) for c,axis in lines.items())
    gap, code = ranked[0]
    length = float(lines[code].length)
    at = float(lines[code].project(site))
    uncertainty = 150. + .5*width + gap
    # If any other branch could be nearer, the classification is uncertain.
    same = ranked[1][0]-gap > 2.*uncertainty
    along = [(at+sign*uncertainty)/length for sign in (-1,1)]
    return dict(site=pt.tolist(),channel=code,length_m=length,at_m=at,fraction=at/length,
                distance_m=gap,next_channel=ranked[1][1],next_distance_m=ranked[1][0],
                radius_m=uncertainty,interval=along,unambiguous_by_distance=same)


def compute(source, folder):
    image = folder/"zoom"/"wildlife.jpg"
    assert sha(image)==FINE and sha(folder/"permit.pdf")==PERMIT and sha(folder/"wildlife.jpg")==PHOTO
    rgb = np.array(Image.open(image))
    assert rgb.shape == (2400,2000,3)
    lines = axes(source)
    measured = {s:coords(pt) for s,pt in (("north",NORTH), ("south",SOUTH),
                                          ("internal",INTERNAL), ("mouth",MOUTH))}
    earlier = json.loads((folder/"locations.json").read_bytes())["positions"]
    linked = {k:float(np.linalg.norm(np.subtract(measured[k],v))) for k,v in earlier.items()}
    paths = np.diff([coords(p) for p in SPUR],axis=0)
    size = dict(north=510*.3048, south=394*.3048, mouth=394*.3048)
    model = {k:nearest(lines,measured[k],width) for k,width in size.items()}
    planned = {k:nearest(lines,np.array(earlier[k]),size[k]) for k in ("north","south")}
    meter = nearest(lines,np.array(utm(-121.666055,38.236027)),0.)
    return dict(sources=dict(plate=PERMIT,aerial=PHOTO,zoom=FINE,geometry=ARCHIVE),
                plate_to_ortho_m=linked,observed=model,permit=planned,miner=meter,
                spur_length_m=float(np.linalg.norm(paths,axis=1).sum()),
                visible_widths=[water_width(rgb,*cut) for cut in CUTS],
                displacement_from_389_midpoint_m=float(sh.distance(
                    lines[389].interpolate(.5,normalized=True),sh.Point(measured["north"]))))


if __name__=="__main__":
    output = compute(Path(sys.argv[1]),Path(sys.argv[2]))
    with Path(sys.argv[3]).open("x") as f:
        json.dump(output,f,indent=2,allow_nan=False)
        f.write("\n")
