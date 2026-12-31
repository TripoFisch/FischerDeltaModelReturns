"""Only station metadata, no measured time series or other dates."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import Request,urlopen

URI = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-11455385?f=json"


def fetch(folder):
    folder.mkdir(mode=0o700,exist_ok=True)
    f = folder/"site.json"
    if not f.exists():
        req = Request(URI,headers={"User-Agent":"Sturgeon watershed research"})
        with urlopen(req,timeout=25) as stream:
            body = stream.read(90000)
        r = json.loads(body)
        assert r["type"]=="Feature" and r["id"]=="USGS-11455385"
        with f.open("xb") as stream:
            stream.write(body)
    data = json.loads(f.read_bytes())
    print(data["id"],hashlib.sha256(f.read_bytes()).hexdigest())
    return data


if __name__=="__main__":
    print(fetch(Path(sys.argv[1]))["properties"])
