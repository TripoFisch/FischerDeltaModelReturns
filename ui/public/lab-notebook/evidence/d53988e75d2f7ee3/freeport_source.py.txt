"""Fetch public observations, unmodified, one site and parameter only."""

from urllib.request import urlopen, Request
from urllib.parse import urlencode
from pathlib import Path
import hashlib
import json


def retrieve(collection):
    suffix = "items?" + urlencode(
        {
            "monitoring_location_id": "USGS-11447650",
            "parameter_code": "00010",
            "datetime": "2026-07-13T00:00:00Z/2026-07-18T00:00:00Z",
            "limit": 5000,
            "f": "json",
        }
    )
    path = (
        "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
        + collection
        + "/"
        + suffix
    )
    req = Request(
        path,
        headers={
            "Accept": "application/geo+json, application/json",
            "User-Agent": "Sturgeon/2.1.3 historical-research",
        },
    )
    with urlopen(req, timeout=40) as data:
        raw = data.read(8000000)
    record = json.loads(raw)
    assert record["numberReturned"] == len(record["features"])
    for f in record["features"]:
        p = f["properties"]
        assert (
            p["monitoring_location_id"] == "USGS-11447650"
            and p["parameter_code"] == "00010"
        )
    store = Path("input/freeport-" + collection + ".json")
    store.write_bytes(raw)
    print(path, len(raw), hashlib.sha256(raw).hexdigest(), record["numberReturned"])
    if record["features"]:
        print(record["features"][0]["properties"])


if __name__ == "__main__":
    retrieve("continuous")
