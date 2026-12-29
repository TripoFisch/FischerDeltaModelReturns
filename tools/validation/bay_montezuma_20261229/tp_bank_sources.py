"""Retrieve native DWR static Zone 3 terrain. No station histories."""
from datetime import datetime,timezone
import json
from urllib.parse import urlencode

from pyproj import Transformer
from fetch_labels import field
from marsh import HERE,MC,sha,save

URL="https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone3_Hydroflattened_2025_LIDAR/ImageServer"
DIR=MC/"tom-paine-bank"
W=Transformer.from_crs(26910,6420,always_xy=True)


def main():
    DIR.mkdir(exist_ok=True)
    info=DIR/"metadata.json"
    header=json.loads(field(info,URL+"?f=pjson"))
    assert header["pixelSizeX"]==header["pixelSizeY"]==1 and header["pixelType"]=="F32"
    assert header["extent"]["spatialReference"]["latestWkid"]==6420
    assert all(t in header["description"] for t in ("Survey Feet","NAVD88"))
    site=HERE/"tp-bathy-sites.json"
    result={"sites":sha(site),"source":URL,"meta":sha(info),"terrain":{},
            "saved":datetime.now(timezone.utc).isoformat()}
    for k,p in json.loads(site.read_bytes())["points"].items():
        x,y=W.transform(*p["center_m"])
        x,y=(a+round(b-a) for a,b in ((header["extent"]["xmin"],x),(header["extent"]["ymin"],y)))
        box=[x-256,y-256,x+256,y+256]
        params=dict(bbox=",".join(map(str,box)),bboxSR=6420,imageSR=6420,size="512,512",
                    format="tiff",pixelType="F32",interpolation="RSP_NearestNeighbor",
                    compression="LZ77",f="image")
        url=URL+"/exportImage?"+urlencode(params,safe=",")
        f=DIR/(k+".tif")
        data=field(f,url,3000000)
        assert data[:2] in (b"II",b"MM"),str(data[:150])
        result["terrain"][k]=dict(file=f.name,bbox=box,url=url,bytes=len(data),sha256=sha(f))
        print(k,len(data))
    save("tp-bank-sources.json",result)


if __name__=="__main__":main()
