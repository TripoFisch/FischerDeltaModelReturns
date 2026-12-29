"""Bounded public requests. Keep the two independent observation windows sealed."""

import hashlib
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from extract import SITES, stamp
from fdmr_adapters import rws

LAB = Path(os.environ["ST"]) / "lab"
WINDOWS = {
    "winter": ("2022-02-01", "2022-02-17"),
    "summer": ("2021-09-01", "2021-09-17"),
}
BASE = "https://opendap.deltares.nl/thredds/"
GRID_INDEXES = {
    "new": BASE + "catalog/opendap/rijkswaterstaat/vaklodingen_new/catalog.xml",
    "prior": BASE + "catalog/opendap/rijkswaterstaat/vaklodingen/catalog.xml",
}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def read_one(url, filename, body=None, limit=5_000_000):
    assert url.startswith("https://")
    assert not filename.exists()
    headers = {"User-Agent": "Sturgeon research on tidal storage"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body, separators=(",", ":")).encode("utf-8")
    ticket = {
        "url": url,
        "name": filename.name,
        "utc": datetime.now(UTC).isoformat(),
        "limit": limit,
    }
    if body:
        ticket["body"] = body
    try:
        with urlopen(Request(url, headers=headers, data=data), timeout=65) as r:
            ticket.update(
                status=r.status,
                content_type=r.headers.get("Content-Type"),
                landed=r.url,
                modified=r.headers.get("Last-Modified"),
            )
            if not r.url.startswith("https://"):
                raise ValueError("non-secure redirect")
            if int(r.headers.get("Content-Length") or 0) > limit:
                raise ValueError("response over limit")
            raw = r.read(limit + 1)
            if len(raw) > limit:
                raise ValueError("response over limit")
            if r.status != 200 or not raw:
                raise ValueError("empty response or non-200")
            ticket.update(sha256=sha(raw), bytes=len(raw))
            filename.write_bytes(raw)
    except (OSError, ValueError) as err:
        ticket.update(failure=str(err))
        if isinstance(err, HTTPError):
            ticket.update(status=err.code)
    print(
        filename.name,
        ticket.get("status"),
        ticket.get("bytes"),
        ticket.get("failure"),
        flush=True,
    )
    return ticket


def save(records, name):
    Path(name + ".json").write_text(
        json.dumps(records, allow_nan=False, indent=2, sort_keys=True) + "\n"
    )


def stages():
    directory = LAB / "reserved"
    directory.mkdir(exist_ok=False)
    assert not Path("reserved.json").exists()
    url = rws.BASE + "/ONLINEWAARNEMINGENSERVICES/OphalenWaarnemingen"
    meta = rws.QUANTITIES["water_level"][0]
    requests = {}
    # Do not parse contents before the later freeze.
    for season, (begin, end) in WINDOWS.items():
        for site in SITES:
            filename = directory / f"{season}-{site}.json"
            body = {
                "Locatie": {"Code": site},
                "AquoPlusWaarnemingMetadata": {
                    "AquoMetadata": {**meta, "ProcesType": "meting"}
                },
                "Periode": {
                    "Begindatumtijd": rws.stamp(stamp(begin)),
                    "Einddatumtijd": rws.stamp(stamp(end)),
                },
            }
            item = read_one(url, filename, body)
            requests[filename.name] = item
            save(requests, "reserved")
            if item.get("status") in (401, 403, 429) or "CERTIFICATE" in item.get(
                "failure", ""
            ):
                return
            time.sleep(3)


def grids():
    directory = LAB / "grid"
    directory.mkdir(exist_ok=False)
    assert not Path("grid-index.json").exists()
    records = {}
    for name, url in GRID_INDEXES.items():
        item = read_one(url, directory / (name + ".xml"))
        records[name] = item
        save(records, "grid-index")
        if item.get("status") in (401, 403, 429) or "CERTIFICATE" in item.get(
            "failure", ""
        ):
            return
        time.sleep(3)


if __name__ == "__main__":
    {"stages": stages, "grids": grids}[sys.argv[1]]()
