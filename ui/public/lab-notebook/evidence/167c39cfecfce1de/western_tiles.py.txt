"""Nearest-neighbor DWR static elevation clips, independent of channel station histories."""
from urllib.parse import urlencode
import json

from fetch_labels import field
from marsh import MC,HERE,sha
from fetch_terrain import ROOT,WORK

# A fixed 3 US survey foot analysis spacing samples the 1 US survey foot source.
BASE=(6528100,1816650)
NX=1150
NY=1800
RES=3
NAIP="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer"


def tile(i,j):
    a,b=BASE
    x=a+i*NX*RES
    y=b+j*NY*RES
    return [x,y,x+NX*RES,y+NY*RES]


def capture(name,bbox,width,height,photo=False):
    ext="jpg" if photo else "tif"
    f=WORK/(name+"."+ext)
    params=dict(bbox=",".join(map(str,bbox)),bboxSR=6418,imageSR=6418,
                size=f"{width},{height}",format="jpg" if photo else "tiff",f="image")
    if not photo:params.update(pixelType="F32",interpolation="RSP_NearestNeighbor",compression="LZ77")
    url=(NAIP if photo else ROOT)+"/exportImage?"+urlencode(params,safe=",")
    data=field(f,url,11000000)
    assert data[:2] in ((b"\xff\xd8",) if photo else (b"II",b"MM")),str(data[:120])
    print(f.name,len(data),flush=True)
    return dict(file=f.name,url=url,bbox=bbox,width=width,height=height,sha256=sha(f),bytes=len(data))


def main():
    meta=WORK/"zone2.json"
    info=json.loads(meta.read_bytes())
    assert "NAVD88" in info["description"] and "Survey Feet" in info["description"]
    assert info["pixelSizeX"]==info["pixelSizeY"]==1.
    assert info["extent"]["spatialReference"]["latestWkid"]==6418
    tiles={}
    for j in range(3):
        for i in range(3):
            k=f"west-{i}-{j}"
            tiles[k]=capture(k,tile(i,j),NX,NY)
    # The two junctions are the independent fixed aerial checks.
    pics={}
    for code,x,y in (("391",6531780,1823282),("382",6532504,1819470)):
        pics[code]=capture("fork"+code,[x-1100,y-1100,x+1100,y+1100],960,960,True)
    (WORK/"west-clips.json").write_text(json.dumps(dict(metadata_digest=sha(meta),metadata=ROOT+"?f=pjson",
                tiles=tiles,forks=pics),indent=1))


if __name__=="__main__":
    main()
