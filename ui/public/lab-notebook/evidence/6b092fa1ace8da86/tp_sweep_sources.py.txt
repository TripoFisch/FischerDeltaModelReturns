"""DWR full archived centerline extent, all sounding pages and native 2025 high ground."""
from datetime import datetime,timezone
import json
from urllib.parse import urlencode

import numpy as np
import shapely as sh

from fetch_labels import field
from tp_bank_sources import W,URL,DIR,save,sha,HERE
from tp_hydro_sources import SURVEY,ROOT
from axis_profile import records,draw,shapes


def main():
    _,axes=draw(185,records(),*shapes())
    coordinates=sh.get_coordinates(axes["native"])
    bounds=np.r_[coordinates.min(axis=0)-60.,coordinates.max(axis=0)+60.]
    query=dict(f="json",where="1=1",geometry=",".join("%.5f"%x for x in bounds),
             inSR=26910,geometryType="esriGeometryEnvelope",spatialRel="esriSpatialRelIntersects",
             outFields="OBJECTID,X,Y,Z",returnGeometry="true",returnZ="true",outSR=26910,
             orderByFields="OBJECTID",resultRecordCount=2000)
    pages={}
    for i in range(20):
        url=SURVEY.replace("FeatureServer","MapServer")+"/57/query?"+urlencode({**query,"resultOffset":i*2000})
        name="tp185"+("-more"+str(i) if i else "")+".json"
        data=field(ROOT/name,url,3000000)
        assert data and data.startswith(b"{"),str(data[:200])
        page=json.loads(data)
        rows=len(page["features"])
        pages[name]=dict(url=url,bytes=len(data),sha256=sha(ROOT/name),rows=rows)
        print(name,rows)
        if not page.get("exceededTransferLimit"):break
        assert rows==2000
    else:raise RuntimeError("request limit")
    site=json.loads((HERE/"tp-bank-sources.json").read_bytes())
    assert sha(DIR/"metadata.json")==site["meta"]
    info=json.loads((DIR/"metadata.json").read_bytes())
    xy=np.asarray(W.transform(*coordinates.T)).T
    ref=np.array([info["extent"][k] for k in ("xmin","ymin")])
    origin=ref+np.floor(xy.min(axis=0)-ref-230)
    width,height=(np.ceil(xy.max(axis=0)+230-origin)).astype(int)
    assert width<3800 and height<3600
    box=[*origin,*(origin+[width,height])]
    params=dict(bbox=",".join(map(str,box)),bboxSR=6420,imageSR=6420,size=f"{width},{height}",
                    format="tiff",pixelType="F32",interpolation="RSP_NearestNeighbor",
                    compression="LZ77",f="image")
    url=URL+"/exportImage?"+urlencode(params,safe=",")
    path=DIR/"full-tp185.tif"
    data=field(path,url,42000000)
    print(path.name,len(data),width,height)
    assert data[:2] in (b"II",b"MM"),str(data[:160])
    save("tp-sweep-sources.json",dict(bounds=bounds.tolist(),time=datetime.now(timezone.utc).isoformat(),
             pages=pages,terrain=dict(width=int(width),height=int(height),url=url,file=path.name,
                    bytes=len(data),sha256=sha(path),bbox=[float(a) for a in box])))


if __name__=="__main__":main()
