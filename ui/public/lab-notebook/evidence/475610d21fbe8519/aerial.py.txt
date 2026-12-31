"""Retrieve one bounded georeferenced aerial frame for the control point check."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SERVICES = {
    "wildlife": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2016/ImageServer",
    "ca": "https://map.dfg.ca.gov/arcgis/rest/services/Base_Remote_Sensing/NAIP_2016/ImageServer",
    "us": "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer",
}
FRAME = (614500,4231800,620500,4239800)
SIZE = (1200,1600)


def grab(folder, region):
    service = SERVICES[region]
    query = urlencode(dict(bbox=",".join(map(str,FRAME)),bboxSR=26910,imageSR=26910,
                           size=",".join(map(str,SIZE)),format="jpg",f="image"))
    src = service+"/exportImage?"+query
    req = Request(src, headers={"User-Agent":"Sturgeon watershed research"})
    with urlopen(req,timeout=50) as f:
        data = f.read(8000000)
    if not data.startswith(b"\xff\xd8") or len(data)==8000000:
        raise ValueError("No bounded JPEG in the imagery response")
    with (folder/(region+".jpg")).open("xb") as f:
        f.write(data)
    print(json.dumps(dict(url=src,size=len(data),sha256=hashlib.sha256(data).hexdigest())))


if __name__ == "__main__":
    grab(Path(sys.argv[1]),sys.argv[2])
