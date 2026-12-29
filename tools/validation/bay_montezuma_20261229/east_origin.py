"""Independent East Montezuma image coordinates and public DWR relief clip."""
from urllib.parse import urlencode
from pyproj import Transformer
import json
from fetch_labels import field
from fetch_terrain import ROOT,WORK
from marsh import HERE,sha

# Measured on both 1340-pixel views. The 2020 view shows a closed bank.
MOUTH=(352,326)
GATE=(400,596)
ORIENT=((357,300),(339,342))


def photo():
    xy=Transformer.from_crs(4326,3857,always_xy=True)
    a,b=xy.transform(-121.906,38.065)
    c,d=xy.transform(-121.841,38.116)
    step=max((c-a)/1340,(d-b)/1340)
    back=Transformer.from_crs(3857,4326,always_xy=True)
    def ll(x,y):return back.transform((a+c)/2+(x-670)*step,(b+d)/2+(670-y)*step)
    return ll


def main():
    meta=json.loads((WORK/"zone2.json").read_bytes())
    loc=photo()(*MOUTH)
    z2=Transformer.from_crs(4326,6418,always_xy=True)
    x,y=z2.transform(*loc)
    a,b=round(x),round(y)
    bbox=[a-800,b-800,a+800,b+800]
    params=dict(bbox=",".join(map(str,bbox)),bboxSR=6418,imageSR=6418,size="1600,1600",
                format="tiff",pixelType="F32",interpolation="RSP_NearestNeighbor",compression="LZ77",f="image")
    assert meta["pixelSizeX"]==meta["pixelSizeY"]==1
    url=ROOT+"/exportImage?"+urlencode(params,safe=",")
    f=WORK/"mwet-native.tif"
    data=field(f,url,16000000)
    assert data[:2] in (b"II",b"MM"),data[:180]
    row=dict(bbox=bbox,url=url,bytes=len(data),sha256=sha(f))
    (WORK/"mwet-source.json").write_text(json.dumps(row,indent=1))
    print(loc,len(data))


if __name__=="__main__":
    main()
