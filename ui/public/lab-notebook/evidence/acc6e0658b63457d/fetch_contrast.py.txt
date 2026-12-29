"""Collect only the four registered historical windows and fixed sensor pair."""

from pathlib import Path
from datetime import date, timedelta
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError
import hashlib
import json
import time

SERVICE = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet"
STARTS = ("2013-08", "2021-08", "2022-01", "2022-08")


def fetch():
    data = Path("cdec")
    data.mkdir(exist_ok=True)
    records = {}
    for month in STARTS:
        d = date.fromisoformat(month+"-01")
        for site, kind in (("MRZ", "H"), ("MAL", "E")):
            key = month+"-"+site
            url = SERVICE+"?"+urlencode(dict(Stations=site, SensorNums=100, dur_code=kind,
                Start=str(d-timedelta(days=2)), End=str(d+timedelta(days=28))))
            path = data/(key+".json")
            record = {"url": url}
            for attempt in range(2):
                try:
                    if not path.exists():
                        req = Request(url, headers={"User-Agent": "Sturgeon historical tidal profile comparison"})
                        with urlopen(req, timeout=50) as fp:
                            raw = fp.read(4_000_001)
                        assert len(raw) <= 4_000_000
                        parsed = json.loads(raw)
                        assert isinstance(parsed, list)
                        path.write_bytes(raw)
                        time.sleep(1)
                    raw = path.read_bytes()
                    parsed = json.loads(raw)
                    record.update(rows=len(parsed), sha256=hashlib.sha256(raw).hexdigest())
                    print(key, len(parsed), parsed[0] if parsed else None, flush=True)
                    break
                except (URLError, TimeoutError, ValueError) as err:
                    if attempt:
                        record.update(error=type(err).__name__)
                    time.sleep(4)
            records[key] = record
            Path("conductance-receipts.json").write_text(json.dumps(records, indent=2)+"\n")


if __name__ == "__main__":
    fetch()
