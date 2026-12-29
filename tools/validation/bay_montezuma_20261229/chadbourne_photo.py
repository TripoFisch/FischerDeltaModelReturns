"""A wider orthophoto in projected coordinates, independently from the bed surface."""
import json
from urllib.parse import urlencode
import shapely as sh
import numpy as np
from pyproj import Transformer

from axis_profile import records,shapes,draw
from axis_orthophotos import SERVICE
from axis_dwr import ROOT
from fetch_labels import field
from marsh import HERE,sha,save

BB=[580100,4225900,581500,4226900]
SIZE=[1750,1250]
FNAME=ROOT/"chadbourne.jpg"


def picture():
    url=SERVICE+"/exportImage?"+urlencode(dict(bbox=",".join(map(str,BB)),bboxSR=26910,imageSR=26910,
                     size=",".join(map(str,SIZE)),format="jpg",f="image"),safe=",")
    data=field(FNAME,url,6_000_000)
    assert data[:2]==b"\xff\xd8"
    return dict(service=SERVICE,source="CDFW, USDA NAIP 2022",url=url,bytes=len(data),
                sha256=sha(FNAME),bbox=BB,size=SIZE,crs=26910)


def pixel(xy):
    return [(xy[0]-BB[0])/.8,(BB[3]-xy[1])/.8]


def main():
    photo=picture()
    src=shapes()
    lines,nodes=src
    extract=records()
    main=sh.LineString(lines[477].points)
    near={}
    for k,a in lines.items():
        if sh.LineString(a.points).distance(main)>=250:continue
        r,f=draw(k,extract,*src)
        assert "error" not in r and r["parts"]==1
        route=f["native"]
        near[str(k)]=dict(up=r["up"],down=r["down"],length=route.length,
             modeled_length=extract[k][0]["end_m"],offsets=[r["gap_up"],r["gap_down"]],
             xy=[pixel(p) for p in route.coords])
    gauge=json.loads((HERE/"west-gauge-map.json").read_bytes())["SNC"]
    project=Transformer.from_crs(4326,26910,always_xy=True).transform
    pos={a:pixel(project(*gauge[a]["location"])) for a in ("agency","card")}
    data=dict(photo=photo,native_axes=near,snc=pos)
    save("chadbourne-photo.json",data)
    print(pos)
    print("Source 477",np.rint(near["477"]["xy"]).astype(int).tolist())


if __name__=="__main__":main()
