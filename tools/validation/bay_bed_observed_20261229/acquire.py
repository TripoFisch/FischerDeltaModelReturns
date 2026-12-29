"""Fetch only the preregistered, public observation and metadata products."""

import hashlib
import json
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ST = Path(os.environ["ST"])
RAW = ST / "raw"
assert ST.name == "bed-observed"
BASE = "https://api.tidesandcurrents.noaa.gov/"
SB = "https://www.sciencebase.gov/catalog/file/get/67883440d34e60ddd4de2c0c?name="
SITES = {
    "SFB1323": "20130801",
    "SFB1319": "20130801",
    "SFB1324": "20130801",
    "NYH1927": "20190901",
}
MD5 = "9d23b6edc398268df756988d855a6755"


def fetch(name, url, cap=10_000_000):
    path = RAW / name
    receipt = RAW / (name + ".proof")
    if path.exists():
        assert json.loads(receipt.read_text())["url"] == url
        return
    assert url.startswith((SB, BASE))
    stamp = datetime.now(UTC).isoformat()
    time.sleep(1.15)
    h = hashlib.sha256()
    legacy = hashlib.md5(usedforsecurity=False)
    size = 0
    tmp = RAW / (name + ".part")
    try:
        with (
            urlopen(
                Request(
                    url,
                    headers={"User-Agent": "FischerDeltaNotebook/field-profile-study"},
                ),
                timeout=90,
            ) as req,
            tmp.open("xb") as out,
        ):
            assert req.status == 200
            while buf := req.read(1024 * 256):
                size += len(buf)
                assert size <= cap
                h.update(buf)
                legacy.update(buf)
                out.write(buf)
            changed = req.headers.get("Last-Modified")
    except HTTPError as e:
        if e.code == 429:
            raise SystemExit("rate limited") from e
        raise
    if name == "observed.zip":
        assert legacy.hexdigest() == MD5 and size == 309993759
    if name.endswith(".json"):
        obj = json.loads(tmp.read_bytes())
        assert "error" not in obj, str(obj.get("error", ""))
    if name.endswith(".xml"):
        assert b"P14QSDXY" in tmp.read_bytes()
    receipt.write_text(
        json.dumps(
            {
                "url": url,
                "utc": stamp,
                "size": size,
                "sha256": h.hexdigest(),
                "last_modified": changed,
            },
            indent=2,
        )
    )
    tmp.rename(path)
    print(name, size, flush=True)


def agency():
    for site, date in SITES.items():
        fetch(
            site + ".json",
            BASE
            + "mdapi/prod/webapi/stations/"
            + site
            + ".json?expand=bins,deployments",
        )
        for week in range(4):
            start = datetime.strptime(date, "%Y%m%d") + timedelta(days=7 * week)
            end = start + timedelta(days=6)
            query = {
                "product": "currents",
                "station": site,
                "bin": 0,
                "time_zone": "gmt",
                "units": "metric",
                "begin_date": start.strftime("%Y%m%d"),
                "end_date": end.strftime("%Y%m%d"),
                "format": "json",
                "application": "FischerDeltaNotebook",
            }
            fetch(
                f"{site}-{week}.json", BASE + "api/prod/datagetter?" + urlencode(query)
            )
            if site == "SFB1323" and week == 0:
                query.update(units="english", end_date=date, bin=1)
                fetch("units.json", BASE + "api/prod/datagetter?" + urlencode(query))


if __name__ == "__main__":
    if sys.argv[1] == "agency":
        agency()
    elif sys.argv[1] == "archive":
        fetch(
            "metadata.xml",
            SB + "Suisun%20Bay%20ADCP%20Data%202021-2023_metadata.xml",
            100000,
        )
        fetch("observed.zip", SB + "Suisun%20Bay%20UL%20ADCP%20Data.zip", 309993759)
