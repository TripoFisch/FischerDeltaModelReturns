"""Retrieve fixed, nearest-grid static terrain over the full 2022 restoration envelope."""
from datetime import datetime, timezone
import json
import math
from urllib.parse import urlencode
from pyproj import Transformer

from east_origin import photo
from inlet_marks import ENVELOPE, TESTS, ROAD
from fetch_labels import field
from fetch_terrain import ROOT,WORK
from marsh import HERE,sha


def anchors():
    ll=photo()
    dwr=Transformer.from_crs(4326,6418,always_xy=True)
    convert=lambda p:dwr.transform(*ll(*p))
    p=[convert(x) for x in ENVELOPE]
    control={k:convert(v) for k,v in TESTS.items()}
    x1,y1,x2,y2=ROAD
    cross=[convert(x) for x in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
    return p,control,cross


def main():
    info=json.loads((WORK/"zone2.json").read_bytes())
    e=info["extent"]
    crs=e["spatialReference"]
    assert crs.get("latestWkid",crs["wkid"]) in (103004,6418)
    assert info["pixelSizeX"]==info["pixelSizeY"]==1 and info["pixelType"]=="F32"
    assert "NAVD88" in info["description"] and "Survey Feet" in info["description"]
    p,control,cross=anchors()
    xy=p+list(control.values())+cross
    x,y=zip(*xy)
    # Same extent for all three rasters, padded to include the external
    # marking on the other side of the causeway and the south control.
    down=lambda p,o:o+math.floor((p-150-o)/24)*24
    up=lambda p,o:o+math.ceil((p+150-o)/24)*24
    a,b=down(min(x),e["xmin"]),down(min(y),e["ymin"])
    c,d=up(max(x),e["xmin"]),up(max(y),e["ymin"])
    bbox=[a,b,c,d]
    assert a>e["xmin"] and b>e["ymin"] and c<e["xmax"] and d<e["ymax"]
    data=dict(bbox=bbox,mask=sha(HERE/"inlet_marks.py"),axis=sha(HERE/"east_origin.py"),
              zone2=sha(WORK/"zone2.json"),envelope=p,controls=control,east=cross,
              retrieved_utc=datetime.now(timezone.utc).date().isoformat(),files={})
    for step in (6,4,8):
        mx=round((c-a)/step)
        my=round((d-b)/step)
        assert mx<=info["maxImageWidth"] and my<=info["maxImageHeight"]
        args=dict(bbox=",".join(str(x) for x in bbox),bboxSR=6418,imageSR=6418,size=f"{mx},{my}",
                 format="tiff",pixelType="F32",interpolation="RSP_NearestNeighbor",compression="LZ77",f="image")
        url=ROOT+"/exportImage?"+urlencode(args,safe=",")
        name="mw-east-"+str(step)+".tif"
        path=WORK/name
        raw=field(path,url,32_000_000)
        print(name,mx,my,len(raw),flush=True)
        assert raw[:2] in (b"II",b"MM"),raw[:180]
        data["files"][str(step)]=dict(path=name,shape=[my,mx],url=url,bytes=len(raw),sha256=sha(path))
    (WORK/"inlet-terrain.json").write_text(json.dumps(data,indent=2))


if __name__=="__main__":
    main()
