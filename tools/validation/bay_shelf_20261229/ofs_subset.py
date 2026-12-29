"""Budget-limited NOAA operational forecast catalog discovery. Read no nowcast."""

from __future__ import annotations

import datetime as dt
import json
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from archive_shelf import DAYS, ST, sha

HOME = ST / "ofs"
CAT = "https://www.ncei.noaa.gov/thredds/catalog/model-sfbofs-files/2021/"
AWS = "https://noaa-nos-ofs-pds.s3.amazonaws.com/"
DAP = "https://www.ncei.noaa.gov/thredds/dodsC/model-sfbofs-files/2021/"
LIMIT = 20_000_000


def request(name, url, max_bytes=350_000):
    assert url.startswith((CAT, AWS, DAP))
    assert name.replace("-", "").isalnum() and 0 < max_bytes <= 1_250_000
    HOME.mkdir(exist_ok=True)
    file = HOME / name
    metadata = HOME / (name + ".json")
    if metadata.exists():
        status = json.loads(metadata.read_bytes())
        assert status["url"] == url
        if "failure" in status:
            return None
        data = file.read_bytes()
        assert status["sha256"] == sha(data)
        return data
    if "fetch" not in sys.argv:
        raise FileNotFoundError(name)
    # Include unsuccessful and partial bodies in the transfer allowance.
    used = sum(json.loads(f.read_bytes())["bytes"] for f in HOME.glob("*.json"))
    if used + max_bytes + 1 > LIMIT:
        raise RuntimeError("SFBOFS subset limit reached")
    state = {
        "url": url,
        "name": name,
        "timestamp": dt.datetime.now(dt.UTC).isoformat(),
        "bytes": max_bytes + 1,
    }
    time.sleep(1)
    try:
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon research"}),
            timeout=60 if ".dods?" in url else 20,
        ) as r:
            state["status"] = r.status
            state["modified"] = r.headers.get("Last-Modified")
            data = r.read(max_bytes + 1)
            state["bytes"] = len(data)
            if len(data) > max_bytes or not data or r.status != 200:
                raise ValueError("missing or oversized")
            state["sha256"] = sha(data)
            file.write_bytes(data)
            metadata.write_text(json.dumps(state))
            return data
    except (OSError, ValueError) as exc:
        if isinstance(exc, HTTPError) and exc.code == 429:
            raise RuntimeError("Source rate limited") from exc
        state["failure"] = str(exc)
        metadata.write_text(json.dumps(state))
        return None


def inventory():
    return {f.stem: json.loads(f.read_bytes()) for f in sorted(HOME.glob("*.json"))}


def layers(blob):
    if blob is None:
        return [], []
    root = ET.fromstring(blob)
    files = [
        i.attrib["urlPath"]
        for i in root.findall(".//{*}dataset")
        if "urlPath" in i.attrib
    ]
    folders = [
        i.attrib.get("{http://www.w3.org/1999/xlink}href")
        for i in root.findall(".//{*}catalogRef")
    ]
    return folders, files


def listing(month, day=None):
    assert month in {d[4:6] for d in DAYS}
    if day is not None:
        assert day in DAYS and day[4:6] == month
    name = f"tds-{month}" if day is None else "tds-" + day
    path = month + "/" if day is None else month + "/" + day[-2:] + "/"
    blob = request(
        name, CAT + path + "catalog.xml", 950_000 if day is None else 100_000
    )
    return layers(blob)


def aws(day):
    assert day in DAYS
    prefix = f"sfbofs/netcdf/2021/{day[4:6]}/{day[-2:]}/sfbofs.t09z.{day}.stations.forecast.nc"
    doc = request("aws-" + day, AWS + "?list-type=2&prefix=" + prefix, 20_000)
    if doc is None:
        return None
    keys = [x.text for x in ET.fromstring(doc).findall(".//{*}Key")]
    return {"prefix": prefix, "found": prefix in keys}


def first():
    folders, files = listing("01")
    print("month", len(files), folders[:2], [f for f in files if "station" in f][:2])
    if not files:
        folders, files = listing("01", DAYS[0])
        print("day", len(files), folders[:2], [f for f in files if "station" in f][:2])
    print("AWS", aws(DAYS[0]))
    print(inventory())


if __name__ == "__main__":
    first()
