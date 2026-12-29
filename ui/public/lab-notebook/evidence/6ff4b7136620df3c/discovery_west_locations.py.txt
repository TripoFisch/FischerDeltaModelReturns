"""Independent instrument screen by name, verified table row and projected location."""
from html import unescape
import json
import re

import numpy as np
from pyproj import Transformer
from tp_map_sources import WORK
from marsh import HERE,sha,save


def extract(x):
    table=re.findall(r"<tr\b[^>]*>(.*?)</tr>",x,re.S|re.I)
    assert len(table)>4000
    for tr in table:
        fields=re.findall(r"<td\b[^>]*>(.*?)</td>",tr,re.S|re.I)
        if fields:
            yield [" ".join(unescape(re.sub("<[^>]+>"," ",a)).split()) for a in fields]


def main():
    reference=json.loads((HERE/"tp-map-sources.json").read_bytes())["stations"]
    src=WORK/"stations.bin"
    assert sha(src)==reference["sha256"]
    geometry=json.loads((HERE/"node-197-geometry.json").read_bytes())
    model=geometry["nodes"]["198"]["utm"]
    visible=geometry["traces"]["west"]["utm_m"][0]
    project=Transformer.from_crs("EPSG:4326","EPSG:26910",always_xy=True)
    count=0
    found={}
    unsupported=[]
    for row in extract(src.read_text(errors="ignore")):
        count+=1
        code,name,lat,lon,*_=row
        try:
            x,y=project.transform(float(lon),float(lat))
            if not np.isfinite([x,y]).all():raise ValueError
        except ValueError:
            unsupported.append(code)
            continue
        node=np.linalg.norm(np.array([x,y])-model)
        mouth=np.linalg.norm(np.array([x,y])-visible)
        if min(node,mouth)>6000.:continue
        found[code]=dict(name=name,lat=float(lat),lon=float(lon),first=row[5],last=row[6],
            description=row[8],model_m=node,visible_m=mouth,within500=bool(min(node,mouth)<=500.))
        print(code,name,round(node),round(mouth),row[8])
    assert {"DBIC1","DBDC1"}.issubset(found)
    save("discovery-west-locations.json",dict(receipt=reference,n=count,projection="EPSG:26910",
         model=model,visible=visible,unsupported=unsupported,nearby=found))


if __name__=="__main__":main()
