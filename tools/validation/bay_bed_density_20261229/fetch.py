"""Scope and retrieve public series. Preserve all identities, including absent periods."""

import hashlib
import json
import os
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ST = Path(os.environ["ST"])
RAW = ST / "raw"
RAW.mkdir(exist_ok=True)
SITES = {"CM24": "380318121571501", "CM31": "11455508", "TOL": "11455485"}
MO = ["2022-01", "2022-08", "2021-08"]


def fetch():
    receipt = {}
    for m in MO:
        d = date.fromisoformat(m + "-01")
        for site, number in SITES.items():
            for i in [-2, 13]:
                start = d + timedelta(days=i)
                stop = start + timedelta(days=14)
                query = urlencode(
                    {
                        "monitoring_location_id": "USGS-" + number,
                        "parameter_code": "00095",
                        "datetime": str(start)
                        + "T00:00:00Z/"
                        + str(stop)
                        + "T23:59:59Z",
                        "limit": 5000,
                        "f": "json",
                    }
                )
                url = (
                    "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?"
                    + query
                )
                p = RAW / (site + "_" + str(start) + ".json")
                if not p.exists():
                    req = Request(
                        url,
                        headers={
                            "Accept": "application/geo+json, application/json",
                            "User-Agent": "Sturgeon/2.1.3 historical-research",
                        },
                    )
                    with urlopen(req, timeout=45) as f:
                        b = f.read(10000000)
                        assert len(b) < 10000000
                        print(
                            p.name, f.headers.get("X-RateLimit-Remaining"), flush=True
                        )
                    p.write_bytes(b)
                    time.sleep(4)
                b = p.read_bytes()
                q = json.loads(b)
                assert not any(link["rel"] == "next" for link in q["links"])
                assert q["numberReturned"] == len(q["features"])
                receipt[p.name] = {
                    "url": url,
                    "sha256": hashlib.sha256(b).hexdigest(),
                    "count": len(q["features"]),
                    "site": site,
                    "month": m,
                }
                Path("water.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    fetch()
