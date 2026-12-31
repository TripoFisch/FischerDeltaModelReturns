"""One local NAIP image and the survey service metadata to check physical support."""
from datetime import datetime,timezone
from hashlib import sha256
from math import radians,cos
from pathlib import Path
import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request,urlopen

from catalog import DWR,LON,LAT

IMAGE="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer"


def grab(path,url,kind):
    if not path.exists():
        time.sleep(1)
        req=Request(url,headers={"Accept-Encoding":"identity","User-Agent":"SturgeonResearch/2.1"})
        with urlopen(req,timeout=30) as r:
            data=r.read(2_000_001)
        if len(data)>2_000_000 or not data.startswith(kind):
            raise ValueError("invalid format or too long")
        with path.open("xb") as f:
            f.write(data)
    raw=path.read_bytes()
    return dict(url=url,sha256=sha256(raw).hexdigest(),bytes=len(raw),
                retrieved_utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())


def sources():
    dx=240/(111120*cos(radians(LAT)))
    dy=240/111120
    bbox=",".join(f"{s:.8f}" for s in (LON-dx,LAT-dy,LON+dx,LAT+dy))
    opts=dict(f="image",size="800,800",bbox=bbox,bboxSR=4326,imageSR=4326,
              adjustAspectRatio="false",format="jpg",bandIds="0,1,2",compressionQuality=95)
    yield "naip.jpg",IMAGE+"/exportImage?"+urlencode(opts),b"\xff\xd8"
    yield "survey.xml",DWR+"/3/metadata?format=default",b"<"
    yield "map.xml",DWR.replace("FeatureServer","MapServer")+"/3/metadata?format=default",b"<"


if __name__=="__main__":
    folder=Path(sys.argv[1])
    report={}
    for name,url,kind in sources():
        try:
            report[name]=grab(folder/name,url,kind)
            print(name,report[name]["bytes"],flush=True)
        except (ValueError,OSError) as e:
            print(name,type(e).__name__,str(e)[:110],flush=True)
    with (folder/"sensor.json").open("x") as fp:
        json.dump(report,fp,indent=2)
