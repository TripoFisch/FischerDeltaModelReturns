"""Inspect the two modeled Discovery Bay connectors against independent maps."""
from datetime import datetime,timezone
import json
import numpy as np
import rasterio as rio
from rasterio.windows import from_bounds
from PIL import Image

from fetch_labels import field
from tp_map_image import query
from tp_map_sources import WORK
from marsh import HERE,sha,save

AGENCY="https://www.rd800.org/files/d29943d4b/1b%2B-%2BEx%2BB%2B-%2B2213000%2BRD800%2BPreliminary%2BER%2B2025%2B0814%2BFINAL.pdf"
DISTRICT="https://www.rd800.org/water-circulation-zone-map"
CONTEXT=(620500,4194200,625500,4199200)
CHIPS={"context":(CONTEXT,(1800,1800)),
       "east":((623350,4197280,624550,4198240),(1500,1200)),
       "west":((621900,4196700,623100,4197660),(1500,1200))}


def main():
    output={}
    for key,(box,size) in CHIPS.items():
        link=query(box,size)
        p=HERE/("node-197-"+key+".png")
        data=field(p,link,8_000_000)
        if not data or data[:4]!=b"\x89PNG":print("Unable to obtain",key);continue
        output[key]=dict(file=p.name,source="USDA NAIP 2022 via CDFW",url=link,
          crs=26910,bounds=box,size=size,sha256=sha(p))
        print(key,len(data))
    # Predeclared selection from the Tom Paine audit. Reuse the same
    # dated satellite scene rather than selecting colors for this site.
    basis=json.loads((HERE/"tp-map-sentinel.json").read_bytes())
    address=basis["bands"]["visual"]["url"]
    assert address.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/")
    with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
        GDAL_HTTP_TIMEOUT=30,GDAL_CACHEMAX=32000000):
        with rio.open("/vsicurl/"+address) as d:
            assert d.crs.to_epsg()==32610 and d.res==(10.,10.)
            window=from_bounds(*CONTEXT,transform=d.transform)
            a=d.read(window=window)
            assert a.shape==(3,500,500) and a.dtype==np.uint8
    p=HERE/"node-197-sentinel.png"
    Image.fromarray(a.transpose((1,2,0))).save(p)
    output["space"]=dict(file=p.name,source=basis["scene"],date=basis["datetime"],url=address,
        crs=32610,bounds=CONTEXT,size=[500,500],sha256=sha(p))
    for k,url in (("district",AGENCY),("zone",DISTRICT)):
        p=WORK/("rd800-"+k+".bin")
        raw=field(p,url,20_000_000)
        output[k]=dict(url=url,bytes=len(raw) if raw else None,sha256=sha(p) if raw else None)
    output["when"]=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save("node-197-sources.json",output)


if __name__=="__main__":main()
