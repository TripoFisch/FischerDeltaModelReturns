"""Read only station catalog metadata and the registered aerial. No timeseries."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
import hashlib
import json
import sys

STATIONS = {"SSS":"11447850","SUT":"11447830"}
LOCATION = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-"
STATE = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="
AERIAL = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2016/ImageServer/exportImage?"
ZONE = (620000,4233500,627500,4246000)
SOURCE = AERIAL+urlencode(dict(bbox=",".join(map(str,ZONE)),bboxSR=26910,imageSR=26910,
                              size="1500,2500",format="jpg",f="image"))


def sources():
    for name,id in STATIONS.items():
        yield name+"-state.html",STATE+name
        yield name+"-federal.json",LOCATION+id+"?f=json"
    yield "stream.jpg",SOURCE


def download(folder):
    folder.mkdir(exist_ok=True)
    receipt = {}
    for filename,url in sources():
        target = folder/filename
        if not target.exists():
            with urlopen(Request(url,headers={"User-Agent":"Sturgeon physical map audit"}),timeout=55) as stream:
                data = stream.read(7000000)
            assert 0<len(data)<7000000
            if filename.endswith(".json"):
                assert json.loads(data)["id"]=="USGS-"+STATIONS[filename[:3]]
            if filename.endswith(".jpg"):
                assert data[:2]==b"\xff\xd8"
            with target.open("xb") as f:
                f.write(data)
        proof = hashlib.sha256(target.read_bytes()).hexdigest()
        receipt[filename] = dict(url=url,sha256=proof,size=target.stat().st_size)
        print(filename,receipt[filename]["size"],proof)
    path = folder/"meta.json"
    if not path.exists():
        path.write_text(json.dumps(receipt,indent=2)+"\n")
    assert receipt==json.loads(path.read_bytes())


if __name__=="__main__":
    download(Path(sys.argv[1]))
