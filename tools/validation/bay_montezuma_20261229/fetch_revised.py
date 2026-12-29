"""Clip public static terrain once for all registered Bradmoor meshes."""
import json
from urllib.parse import urlencode
from pyproj import Transformer
from fetch_terrain import ROOT,WORK
from fetch_labels import field
from marsh import HERE,sha


def main():
    metadata=WORK/"zone2.json"
    _info=json.loads(metadata.read_bytes())
    assert sha(metadata)==json.loads((HERE/"terrain-paths.json").read_bytes())["sources"]["service_sha256"]
    grid=json.loads((HERE/"bradmoor-grid.json").read_bytes())
    converter=Transformer.from_crs(4326,6418,always_xy=True)
    x,y=converter.transform(grid["lon0"],grid["lat0"])
    a,b=round(x/5)*5-370,round(y/5)*5-370
    box=(a,b,a+12500,b+12500)
    params=dict(bbox=",".join(map(str,box)),bboxSR=6418,imageSR=6418,size="2500,2500",format="tiff",
                pixelType="F32",interpolation="RSP_NearestNeighbor",compression="LZ77",f="image")
    url=ROOT+"/exportImage?"+urlencode(params,safe=",")
    path=WORK/"surface-full.tif"
    data=field(path,url,33000000)
    assert data[:2] in (b"II",b"MM"),str(data[:120])
    receipt=dict(source=url,bytes=len(data),sha256=sha(path),bbox=box,service_sha256=sha(metadata))
    (WORK/"surface-full.json").write_text(json.dumps(receipt,indent=1))
    print(box,len(data))


if __name__=="__main__":
    main()
