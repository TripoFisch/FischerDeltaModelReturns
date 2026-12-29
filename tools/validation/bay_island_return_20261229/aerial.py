"""Public aerial evidence. Keep photos in private, temporary research scratch."""
from pathlib import Path
from pyproj import Transformer
from hashlib import sha256
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import struct
import json



SERVICE="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage"


def save():
    project=Transformer.from_crs(4326,26910,always_xy=True)
    sites=json.loads(Path("pumps.json").read_bytes())["pump"]
    answer={}
    for x in sites.values():
        lon,lat=x["point"]
        tx,ty=map(round,project.transform(lon,lat))
        bounds=[tx-360,ty-360,tx+360,ty+360]
        url=SERVICE+"?"+urlencode(dict(bbox=",".join(map(str,bounds)),bboxSR=26910,imageSR=26910,
                               size="760,760",format="jpg",f="image"),safe=",")
        key=x["name"]
        record=answer[key]=dict(url=url,bounds=bounds,source="USDA NAIP 2022 via CDFW",epsg=26910,
                     acquired=datetime.now(timezone.utc).isoformat())
        try:
            with urlopen(Request(url,headers={"User-Agent":"Sturgeon/2.1.3 research (tripofisch.com)"}),timeout=15) as response:
                content=response.read(2500000)
            print(key,len(content),content[:36] if len(content)>256 else content[:155])
            assert content[:2]==b"\xff\xd8"
            offset=2
            size=None
            while offset+9<len(content):
                marker=content[offset:offset+2]
                if marker in (b"\xff\xc0",b"\xff\xc1",b"\xff\xc2"):
                    h,w=struct.unpack_from(">HH",content,offset+5)
                    size=[w,h]
                    break
                offset+=2+struct.unpack_from(">H",content,offset+2)[0]
            assert size
            record.update(sha256=sha256(content).hexdigest(),size=size,bytes=len(content))
            Path(key+".jpg").write_bytes(content)
        except Exception as e:
            record["unavailable"]=type(e).__name__
        print(key,record.get("bytes"),record.get("unavailable"))
    Path("aerial.json").write_text(json.dumps(answer,indent=2)+"\n")


if __name__=="__main__":save()
