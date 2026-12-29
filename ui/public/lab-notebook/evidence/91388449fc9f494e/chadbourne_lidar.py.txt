"""DWR one-foot land surface. The water is a flattened elevation, never bed depth."""
import json

import numpy as np
from pyproj import Transformer

from fetch_terrain import ROOT,WORK
from western_tiles import capture
from marsh import HERE,sha,save

FT=1200/3937
TRACE=HERE/"chadbourne-paths.json"
REG=HERE/"chadbourne-trace.md"
AERIAL=HERE/"chadbourne-photo.json"
FILE=HERE/"chadbourne-tiles.json"
W=Transformer.from_crs(26910,6418,always_xy=True)


def project(a):
    x,y=np.atleast_2d(a).T
    return np.asarray(W.transform(580100+.8*x,4226900-.8*y)).T


def locations():
    older=json.loads(AERIAL.read_bytes())["photo"]
    marks=json.loads(TRACE.read_bytes())
    assert older["sha256"]==marks["source_sha256"] and older["bbox"]==marks["photo_bbox"]
    assert older["size"]==[1750,1250] and older["bbox"]==[580100,4225900,581500,4226900]
    return {k:project(marks[k]) for k in ("north","south","crossing")}


def main():
    src=WORK/"zone2.json"
    m=json.loads(src.read_bytes())
    assert m["extent"]["spatialReference"]["latestWkid"]==6418
    assert "NAVD88" in m["description"] and "Survey Feet" in m["description"]
    assert m["pixelSizeX"]==m["pixelSizeY"]==1.
    ref=np.array([m["extent"][k] for k in ("xmin","ymin")])
    pix=locations()
    joined=np.vstack(list(pix.values()))
    origin=ref+np.floor(joined.min(axis=0)-ref-100/FT)
    dx,dy=np.ceil((joined.max(axis=0)-origin+100/FT)/2).astype(int)
    assert dx<=1400 and dy<=1200
    pieces={}
    for j in range(2):
        for i in range(2):
            x,y=origin+[i*dx,j*dy]
            box=[x,y,x+dx,y+dy]
            tag=f"chad-{i}-{j}"
            pieces[tag]=capture(tag,box,dx,dy)
    save(FILE.name,dict(sources=dict(trace=sha(TRACE),plan=sha(REG),aerial=sha(AERIAL),scene=sha(src)),
                 service=ROOT,units="US survey foot",resolution=1,
                 origin=origin.tolist(),dx=dx,dy=dy,tiles=pieces))


if __name__=="__main__":main()
