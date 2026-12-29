"""Retrieve five small native-grid windows of DWR's static terrain via ArcGIS."""
from urllib.parse import urlencode
import json
from pyproj import Transformer
from fetch_labels import field
from marsh import MC,HERE,sha

ROOT="https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone2_Hydroflattened_2025_LIDAR/ImageServer"
WORK=MC/"registration"


def main():
    m=WORK/"zone2.json"
    info=json.loads(field(m,ROOT+"?f=pjson"))
    crs=info["extent"]["spatialReference"]
    assert crs.get("latestWkid",crs["wkid"]) in (103004,6418),crs
    assert info["pixelSizeX"]==info["pixelSizeY"]==1 and info["pixelType"]=="F32"
    assert "NAVD88" in info["description"] and "Survey Feet" in info["description"]
    print(crs,info["extent"])
    xy=Transformer.from_crs(26910,6418,always_xy=True)
    source=HERE/"design-location.json"
    design=json.loads(source.read_bytes())
    outputs={}
    for name,q in design["positions"].items():
        x,y=xy.transform(*q["UTM10"])
        e=info["extent"]
        a,b=[v+round(u-v) for v,u in ((e["xmin"],x),(e["ymin"],y))]
        bbox=[a-800,b-800,a+800,b+800]
        params=dict(bbox=",".join(map(str,bbox)),bboxSR=6418,imageSR=6418,size="1600,1600",
                    format="tiff",pixelType="F32",interpolation="RSP_NearestNeighbor",
                    compression="LZ77",f="image")
        url=ROOT+"/exportImage?"+urlencode(params,safe=",")
        path=WORK/(name+"-native.tif")
        data=field(path,url,16000000)
        if data[:2] not in (b"II",b"MM"):
            print(name,str(data[:280]))
            break
        outputs[name]=dict(bbox=bbox,url=url,bytes=len(data),sha256=sha(path))
        print(name,len(data))
    log=dict(source=ROOT+"?f=pjson",service_sha256=sha(m),design_sha256=sha(source),windows=outputs)
    (WORK/"zone2-log.json").write_text(json.dumps(log,indent=1))


if __name__=="__main__":
    main()
