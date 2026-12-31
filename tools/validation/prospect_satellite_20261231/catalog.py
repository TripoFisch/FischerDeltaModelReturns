"""Find daytime Sentinel passes in approved six intervals only. Keep metadata private."""
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from masks import STARTS, interval

HOSTS = {
    "earth":("https://earth-search.aws.element84.com/v1/search","sentinel-2-l2a"),
    "c1":("https://earth-search.aws.element84.com/v1/search","sentinel-2-c1-l2a"),
    "earth2":("https://earth-search.aws.element84.com/v2/search","sentinel-2-l2a"),
    "planet":("https://planetarycomputer.microsoft.com/api/stac/v1/search","sentinel-2-l2a"),
}
POINT = (-121.66,38.255)


def url(host,d):
    search,collection = HOSTS[host]
    a,b = interval(d)
    window = "/".join(t.strftime("%Y-%m-%dT%H:%M:%SZ")
                      for t in (a+timedelta(seconds=1),b-timedelta(seconds=1)))
    p = ",".join(str(v+i) for i in (-.0001,.0001) for v in POINT)
    return search+"?"+urlencode(dict(datetime=window,bbox=p,limit=100,collections=collection))


def items(meta,host,d):
    a,b = interval(d)
    records = json.loads(meta.read_bytes())["features"]
    assert len(records)<100
    for r in records:
        t = datetime.fromisoformat(r["properties"]["datetime"])
        assert a<t<b and r["collection"]==HOSTS[host][1]
        lon,lat,east,north = r["bbox"]
        assert lon<=POINT[0]<=east and lat<=POINT[1]<=north
    return records


def collect(folder,host):
    folder.mkdir(exist_ok=True,mode=0o700)
    for d in STARTS:
        dest = folder/(host+"-"+d+".json")
        if not dest.exists():
            req = Request(url(host,d), headers={"User-Agent":"Sturgeon watershed research"})
            with urlopen(req,timeout=20) as stream:
                body = stream.read(4_000_000)
            assert len(body)<4_000_000 and "features" in json.loads(body)
            with dest.open("xb") as f:
                f.write(body)
            time.sleep(1.)
        records = items(dest,host,d)
        print(d,len(records),[r["id"] for r in records],hashlib.sha256(dest.read_bytes()).hexdigest()[:10],flush=True)


if __name__=="__main__":
    collect(Path(sys.argv[1]),sys.argv[2])
