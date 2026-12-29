"""Download the registered NOAA CO-OPS sites one request at a time."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SCHEDULE = {
    "SFB1320":"2013-07-31", "SFB1322":"2013-07-31", "SFB1325":"2013-07-31",
    "SFB1326":"2013-07-31", "SFB1327":"2013-07-31", "SFB1330":"2013-07-31",
    "SFB1312":"2013-06-01", "SFB1315":"2013-06-01", "SFB1318":"2013-06-01",
    "NYH1905":"2019-08-16", "NYH1924":"2019-08-16", "NYH1932":"2019-06-27",
}
BASE = "https://api.tidesandcurrents.noaa.gov/"
RAW = Path("raw")
RECEIPTS = Path("receipts.json")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def receipts():
    return json.loads(RECEIPTS.read_text()) if RECEIPTS.exists() else {}


def checked(name):
    path = RAW/name
    assert receipts()[name]["sha256"]==sha(path)
    return json.loads(path.read_bytes())


def get(name,url):
    path = RAW/name
    records = receipts()
    if path.exists():
        assert records[name]["url"]==url
        return checked(name)
    for attempt in range(2):
        time.sleep(1.2 if attempt==0 else 8.)
        try:
            req = Request(url,headers={"User-Agent":"FischerDeltaNotebook/public-profile-check"})
            with urlopen(req,timeout=60) as r:
                assert r.status==200
                data = r.read(15000001)
                assert len(data)<15000001
                doc = json.loads(data)
                changed = r.headers.get("Last-Modified")
            break
        except (URLError,TimeoutError,ConnectionError) as e:
            if isinstance(e,HTTPError) and e.code==429:
                raise SystemExit("rate limited") from e
            if attempt or isinstance(e,HTTPError) and e.code<500:
                raise
    path.write_bytes(data)
    records[name] = dict(url=url,sha256=sha(path),size=len(data),
                         utc=datetime.now(timezone.utc).isoformat(),last_modified=changed)
    RECEIPTS.write_text(json.dumps(records,indent=2,sort_keys=True)+"\n")
    return doc


def inspect(site,doc):
    if "stations" not in doc or len(doc["stations"])!=1:
        return "missing metadata"
    st = doc["stations"][0]
    assert st["id"].upper()==site
    dep = st["deployments"]
    bins = st["bins"]["bins"]
    if dep.get("orientation")!="up" or dep.get("sample_interval")!=360:
        return "orientation or cadence"
    if dep.get("units")!="meters" or dep.get("flood_direction_degrees") is None:
        return "units or axis"
    if len(bins)<6:
        return "fewer than six bins"
    if any(b["qc_flag"]!=1 or b["num"]!=i+1 for i,b in enumerate(bins)):
        return "bin flag or numbering"
    if not all(a["depth"]>b["depth"] for a,b in zip(bins,bins[1:])):
        return "vertical ordering"
    return "eligible"


def main(stage):
    assert stage in ("history","targets")
    RAW.mkdir(exist_ok=True)
    if stage=="targets":
        assert Path("predictions.json").is_file()
        ready = json.loads(Path("predictions.json").read_text())
    eligible = []
    for site in SCHEDULE:
        url = BASE+"mdapi/prod/webapi/stations/"+site+".json?expand=bins,deployments"
        meta = get(site+".json",url)
        status = inspect(site,meta)
        print(site,status,flush=True)
        if status=="eligible":
            eligible.append(site)
    for site in eligible:
        begin = datetime.fromisoformat(SCHEDULE[site])
        if stage=="targets" and site not in ready:
            continue
        for week in (range(4) if stage=="history" else range(4,6)):
            first = begin+timedelta(weeks=week)
            last = first+timedelta(days=6)
            params = dict(product="currents",station=site,bin=0,time_zone="gmt",
                          units="metric",begin_date=first.strftime("%Y%m%d"),
                          end_date=last.strftime("%Y%m%d"),format="json",
                          application="FischerDeltaNotebook")
            data = get(f"{site}-{week}.json",BASE+"api/prod/datagetter?"+urlencode(params))
            print(site,week,len(data.get("data",[])),flush=True)


if __name__=="__main__":
    main(sys.argv[1])
