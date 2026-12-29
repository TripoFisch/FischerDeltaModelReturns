"""Archived USGS streamflow. Collect once for the post-test diagnosis only."""

import hashlib
import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from collect_source import CACHE, HERE, save

STATIONS = {
    "KWK": "11370500",
    "Clear": "11372000",
    "Cow": "11374000",
    "Cottonwood": "11376000",
    "Battle": "11376550",
    "BND": "11377100",
}
PACK = HERE / "usgs-november.zip"


def request(site):
    suffix = urlencode(
        {
            "monitoring_location_id": "USGS-" + site,
            "parameter_code": "00060",
            "datetime": "2024-11-14T00:00:00Z/2024-12-01T00:00:00Z",
            "limit": 5000,
            "f": "json",
        }
    )
    return (
        "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?"
        + suffix
    )


def collect():
    results = {}
    for name, site in STATIONS.items():
        path = CACHE / (name + ".json")
        url = request(site)
        if not path.exists():
            time.sleep(2)
            req = Request(
                url,
                headers={
                    "Accept": "application/geo+json, application/json",
                    "User-Agent": "Sturgeon/2.1.3 historical-research",
                },
            )
            with urlopen(req, timeout=55) as response:
                raw = response.read(12000000)
            q = json.loads(raw)
            assert q["numberReturned"] == len(q["features"]) < 5000
            for f in q["features"]:
                p = f["properties"]
                assert (
                    p["monitoring_location_id"] == "USGS-" + site
                    and p["parameter_code"] == "00060"
                )
            path.write_bytes(raw)
        raw = path.read_bytes()
        rows = json.loads(raw)["features"]
        results[name] = {
            "station": site,
            "url": url,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "rows": len(rows),
        }
        print(name, len(rows), flush=True)
        if name == "KWK" and rows:
            print(rows[0]["properties"])
    with ZipFile(PACK, "w") as z:
        for k in STATIONS:
            z.writestr(
                ZipInfo(k + ".json"),
                (CACHE / (k + ".json")).read_bytes(),
                compress_type=ZIP_DEFLATED,
            )
    save("usgs-sources.json", results)


if __name__ == "__main__" and sys.argv[1:] == ["collect"]:
    collect()
