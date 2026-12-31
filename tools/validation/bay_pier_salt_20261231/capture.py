"""Bounded public pressure request for the December 1–8 instrument check only."""
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SOURCE = "https://erddap.cencoos.org/erddap/tabledap/exploratorium-seabird.csv"
METRICS = ("sea_water_pressure", "sea_water_practical_salinity", "sea_water_temperature")
COLUMNS = ["time"] + [k for metric in METRICS for k in (metric, metric+"_qc_agg")]
URL = SOURCE+"?"+",".join(COLUMNS)+"&time%3E=2026-12-01T00:00:00Z&time%3C2026-12-09T00:00:00Z"
LIMIT = 2_000_000


def download(dest):
    out, status = dest/"sensor.csv", dest/"request.json"
    if out.exists() or status.exists():
        raise FileExistsError("Use a new directory for a new request")
    # Do not retrieve sensor outcomes before the separate station trial is sealed.
    if not (dest/"issued.json").is_file():
        raise RuntimeError("Seal the short-term trials first")
    info = dict(url=URL, utc=int(time.time()))
    try:
        request = Request(URL, headers={"User-Agent":"Sturgeon/2.1 research (tripofisch.com)"})
        with urlopen(request, timeout=35) as reply:
            if reply.geturl() != URL:
                raise ValueError("Unexpected redirect")
            data = reply.read(LIMIT+1)
            if len(data) > LIMIT or not data.startswith(b"time,"):
                raise ValueError("Unexpected response")
            info.update(http=reply.status, size=len(data), sha256=hashlib.sha256(data).hexdigest())
            with out.open("xb") as f:
                f.write(data)
    except HTTPError as e:
        info.update(http=e.code)
    except (URLError, TimeoutError) as e:
        info.update(failure=type(e).__name__)
    with status.open("x") as f:
        json.dump(info, f, indent=2)
        f.write("\n")
    print(info)


if __name__ == "__main__":
    download(Path(sys.argv[1]))
