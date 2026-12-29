"""Resolve USGS sensor labels by published time-series ID."""

import hashlib
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fetch import RAW, SITES

sensors = {}
for k, v in SITES.items():
    url = (
        "https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/items?"
        + urlencode(
            {
                "monitoring_location_id": "USGS-" + v,
                "parameter_code": "00095",
                "limit": 200,
                "f": "json",
            }
        )
    )
    p = RAW / (k + ".meta")
    if not p.exists():
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon/2.1.3 historical-research"}),
            timeout=30,
        ) as f:
            raw = f.read(1000000)
            assert len(raw) < 1000000
        p.write_bytes(raw)
        time.sleep(5)
    b = p.read_bytes()
    rows = json.loads(b)["features"]
    labels = {}
    for r in rows:
        a = r["properties"]
        assert (
            a["monitoring_location_id"] == "USGS-" + v
            and a["parameter_code"] == "00095"
        )
        labels[r["id"]] = {
            key: value
            for key, value in a.items()
            if any(
                x in key
                for x in [
                    "series",
                    "description",
                    "location",
                    "height",
                    "depth",
                    "name",
                    "identifier",
                ]
            )
        }
    print(k, labels, flush=True)
    sensors[k] = {"url": url, "sha256": hashlib.sha256(b).hexdigest(), "labels": labels}
    __import__("pathlib").Path("sensors.json").write_text(
        json.dumps(sensors, indent=2) + "\n"
    )
