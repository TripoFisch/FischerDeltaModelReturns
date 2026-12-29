"""Read one dated Sentinel-2 chip and matching USDA color photography."""
from urllib.parse import urlencode
from datetime import datetime,timezone
import json

from tp_map_sources import WORK,collect
from axis_orthophotos import SERVICE
from marsh import HERE,sha,save

BOX=(644200,4181000,645800,4182000)
SITE=(645110,4181140,645410,4181380)
SENSORS=("visual","green","nir")


def query(bb,size):
    return SERVICE+"/exportImage?"+urlencode(dict(bbox=",".join(map(str,bb)),bboxSR=26910,
         imageSR=26910,size=",".join(map(str,size)),format="png",f="image"),safe=",")


def collect_photos():
    from fetch_labels import field
    output={}
    for k,bb,size in (("tp-map-bend",BOX,(2000,1250)),("tp-map-head",SITE,(1200,960))):
        p=HERE/(k+".png")
        url=query(bb,size)
        data=field(p,url,9_000_000)
        assert data[:4]==b"\x89PNG"
        output[k]=dict(url=url,source="USDA NAIP 2022 via CDFW",crs="EPSG:26910",bounds=bb,
            size=size,sha256=sha(p),retrieved=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
        print(k,len(data))
    save("tp-map-photos.json",output)


def chip():
    import rasterio as rio
    from rasterio.windows import from_bounds
    import numpy as np
    from PIL import Image
    scenes=json.loads((WORK/"catalog.bin").read_bytes())["features"]
    chosen=min(scenes,key=lambda x:x["properties"]["eo:cloud_cover"])
    assert chosen["id"]=="S2A_10SFG_20240722_0_L2A"
    receipt=dict(catalog=sha(WORK/"catalog.bin"),selection="minimum scene cloud cover among returned scenes",
              returned=len(scenes),scene=chosen["id"],datetime=chosen["properties"]["datetime"],
              cloud_percent=chosen["properties"]["eo:cloud_cover"],bands={})
    for k in SENSORS:
        a=chosen["assets"][k]
        link=a["href"]
        assert link.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/FG/2024/7/")
        with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                GDAL_HTTP_TIMEOUT=30,GDAL_CACHEMAX=32000000):
            with rio.open("/vsicurl/"+link) as d:
                assert d.crs.to_epsg()==32610 and d.res==(10.,10.)
                window=from_bounds(*BOX,transform=d.transform)
                z=d.read(window=window)
                assert z.shape[-2:]==(100,160)
                band={"url":link,"shape":list(z.shape),"crs":"EPSG:32610","bounds":BOX,
                     "transform":list(d.window_transform(window)),"offset":d.offsets,"scale":d.scales}
                band["description"]=a.get("raster:bands")
        file=WORK/(k+".npy")
        np.save(file,z)
        band.update(sha256=sha(file))
        if k=="visual":
            assert z.shape[0]==3 and z.dtype==np.uint8
            p=HERE/"tp-map-sentinel.png"
            Image.fromarray(z.transpose((1,2,0))).save(p)
            band.update(png=sha(p))
        receipt["bands"][k]=band
        print(k,z.shape,z.dtype,np.min(z),np.max(z))
    save("tp-map-sentinel.json",receipt)


if __name__=="__main__":
    collect_photos()
    chip()
