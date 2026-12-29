"""DWR Tom Paine RGB metadata and fixed survey-axis rectangles. Never publish image responses."""
from datetime import datetime,timezone
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import sys
from urllib.parse import urlencode

from fetch_labels import field
from axis_profile import records,shapes,draw
from marsh import HERE,MC,save

DATES=("20211122","20231109")
ROOT=MC/"tpcover"
SERVER="https://gis.water.ca.gov/arcgisimg/rest/services/Aerial_Photography/TomPaineSlough_"
SUPPORT=range(185,195)
PIXEL=.5


def axes():
    data=records()
    a=shapes()
    lines={}
    for j in SUPPORT:
        r,u=draw(j,data,*a)
        if r.get("reproduced"):lines[j]=u["native"]
        else:print("unavailable",j,r,flush=True)
    return lines


def footprints(lines):
    for j,r in lines.items():
        x,y,w,h=r.bounds
        left,top=math.floor(x)-20,math.ceil(h)+20
        right,bottom=math.ceil(w)+20,math.floor(y)-20
        nx=math.ceil((right-left)/1000)
        ny=math.ceil((top-bottom)/1000)
        for k in range(nx):
            for m in range(ny):
                a=left+k*1000
                b=bottom+m*1000
                c=min(a+1000,right)
                d=min(b+1000,top)
                yield j,k,m,[a,b,c,d],[int((c-a)/PIXEL),int((d-b)/PIXEL)]


def data(tag,url,table):
    path=ROOT/(tag+".bin")
    y=field(path,url,24_000_000)
    table[tag]=dict(url=url,bytes=len(y),sha256=sha256(y).hexdigest() if y else None,
                     received=datetime.now(timezone.utc).isoformat())
    return y


def fetch():
    ROOT.mkdir(exist_ok=True)
    paths=axes()
    record={}
    for d in DATES:
        base=SERVER+d+"/ImageServer"
        raw=data(d,base+"?f=json",record)
        if not raw:continue
        try:meta=json.loads(raw)
        except ValueError:continue
        print(d,meta.get("name"),meta.get("copyrightText"),flush=True)
        if "error" in meta or meta.get("bandCount")!=3:continue
        record[d].update({k:meta.get(k) for k in ("name","copyrightText",
                       "extent","pixelSizeX","pixelSizeY","bandCount")})
        failures=0
        for j,k,m,box,size in footprints(paths):
            if failures>=3:break
            key=f"{d}-{j}-{k}-{m}"
            q=dict(bbox=",".join(map(str,box)),bboxSR=26910,imageSR=26910,
                 size=",".join(map(str,size)),format="png32",pixelType="U8",
                 interpolation="RSP_BilinearInterpolation",adjustAspectRatio="false",f="image")
            b=data(key,base+"/exportImage?"+urlencode(q),record)
            valid=b.startswith(b"\x89PNG")
            record[key].update(axis=j,box=box,size=size,image=valid)
            print(key,len(b),valid,flush=True)
            if not valid:failures+=1
        save("tp-cover-fetch.json",record)
    save("tp-cover-fetch.json",record)


if __name__=="__main__":fetch()
