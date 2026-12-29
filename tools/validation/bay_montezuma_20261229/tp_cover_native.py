"""Native-SR retry at the same 0.5 m sampling, clipping to intersecting pieces."""
from datetime import datetime,timezone
from urllib.parse import urlencode
from hashlib import sha256
import json,math
from pathlib import Path

import shapely as sh
from pyproj import Transformer
from tp_cover_fetch import axes,SERVER,ROOT,DATES,PIXEL,data
from marsh import save,HERE,sha

NATIVE=Transformer.from_crs(26910,32610,always_xy=True)


def routes():
    return {k:sh.LineString(list(zip(*NATIVE.transform(*r.xy)))) for k,r in axes().items()}


def tiles(paths):
    d={}
    for j,r in paths.items():
        x,y,w,h=r.bounds
        for i in range(math.floor((x-10)/300),math.ceil((w+10)/300)):
            for m in range(math.floor((y-10)/300),math.ceil((h+10)/300)):
                cell=sh.box(i*300,m*300,(i+1)*300,(m+1)*300)
                if cell.distance(r)>10:continue
                xy=(i,m)
                d.setdefault(xy,[]).append(j)
    return d


def run():
    paths=routes()
    assert paths
    grid=tiles(paths)
    result={}
    record=json.loads((HERE/"tp-cover-fetch.json").read_bytes())
    for d in DATES:
        base=SERVER+d+"/ImageServer"
        assert sha(ROOT/(d+".bin"))==record[d]["sha256"]
        assert record[d]["extent"]["spatialReference"]["wkid"]==32610
        failures=0
        for (i,m),ids in grid.items():
            if failures>=2:break
            box=(300*i,300*m,300*(i+1),300*(m+1))
            cols=round(300/PIXEL)
            key=f"sr-{d}-{i}-{m}"
            q=dict(bbox=",".join(map(str,box)),size=f"{cols},{cols}",format="png32",
                 interpolation="RSP_BilinearInterpolation",f="image")
            b=data(key,base+"/exportImage?"+urlencode(q),result)
            valid=b.startswith(b"\x89PNG")
            result[key].update(routes=ids,box=box,size=[cols,cols],image=valid)
            print(key,len(b),valid,flush=True)
            if not valid:failures+=1
        save("tp-cover-native.json",result)


if __name__=="__main__":run()
