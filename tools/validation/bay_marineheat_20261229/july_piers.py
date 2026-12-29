"""Independent July NOAA windows. Fail closed for rate limits and unknown clocks."""

import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

import requests

from moorings import COORDS, PIERS, ST, digest, lock, pier_sources, read, save, stations

LIMIT = 5000000
ROOT = ST / "water"


def begin(year):
    return datetime(year, 7, 1, tzinfo=UTC)


def entries():
    for year in (2016, 2017):
        for site in PIERS:
            for days in (0, 21):
                a = begin(year) + timedelta(days=days)
                b = a + timedelta(days=20)
                query = {
                    "product": "water_temperature",
                    "application": "Sturgeon_2.1.3_research",
                    "begin_date": a.strftime("%Y%m%d"),
                    "end_date": b.strftime("%Y%m%d"),
                    "station": site,
                    "time_zone": "gmt",
                    "units": "metric",
                    "format": "json",
                }
                yield {
                    "url": "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
                    + urlencode(query),
                    "site": site,
                    "year": year,
                    "a": a.isoformat(),
                    "b": (b + timedelta(days=1)).isoformat(),
                    "file": f"{site}-July-{year}-{days}.json",
                }


def fetch(q):
    t = datetime.now(UTC)
    assert t.strftime("%Y-%m-%d") == "2026-12-29" and (12, 50) <= (t.hour, t.minute) < (
        13,
        5,
    )
    assert len(list(ROOT.glob("*.reserve"))) < 8
    name = ROOT / q["file"]
    marker = name.with_suffix(".reserve")
    note = name.with_suffix(".receipt")
    assert not marker.exists() and not name.exists() and not note.exists()
    marker.write_text(t.isoformat())
    r = {**q, "requested": t.isoformat(), "complete": False}
    try:
        with requests.get(
            q["url"],
            timeout=(12, 45),
            stream=True,
            allow_redirects=False,
            headers={
                "Accept-Encoding": "identity",
                "User-Agent": "Sturgeon thermal research 2.1.3",
            },
        ) as response:
            r.update(
                status=response.status_code,
                date=response.headers.get("Date"),
                revision=response.headers.get("Last-Modified"),
            )
            assert (
                r["status"] == 200
                and int(response.headers.get("Content-Length", "0")) <= LIMIT
            )
            data = bytearray()
            for v in response.iter_content(32768):
                assert len(data) + len(v) <= LIMIT
                data += v
            assert data.lstrip().startswith(b"{") and data.rstrip().endswith(b"}")
            with name.open("xb") as f:
                f.write(data)
            r.update(bytes=len(data), sha256=digest(name), complete=True)
    except (AssertionError, requests.RequestException) as exc:
        r["error"] = type(exc).__name__
    with note.open("x") as f:
        f.write(json.dumps(r, indent=2) + "\n")
    return r


def archive(live):
    assert not Path("july.json").exists()
    if live:
        assert not list(ROOT.glob("*.reserve"))
    result = {"identity": lock("july"), "records": []}
    for q in entries():
        if live:
            if result["records"]:
                time.sleep(5)
            r = fetch(q)
        else:
            r = json.loads((ROOT / q["file"]).with_suffix(".receipt").read_bytes())
        assert all(r[k] == v for k, v in q.items())
        result["records"].append(r)
        print(q["file"], r.get("status"), r.get("bytes"), flush=True)
        if not r["complete"]:
            break
        assert digest(ROOT / r["file"]) == r["sha256"]
    save("july", result)


def frame(year, reveal=False):
    records = read("july")["records"]
    if reveal:
        read("baseline")
        read("warm")
    assert len(records) == 8
    with (
        patch.object(pier_sources, "CACHE", ROOT),
        patch.object(stations, "start", begin),
    ):
        coords, meta = stations.inventory(records)
        assert coords == {s: COORDS[s] for s in PIERS}
        assert (
            meta["9414290"]["name"] == "San Francisco"
            and meta["9414750"]["name"] == "Alameda"
        )
        fields, notes = {}, {}
        for s in PIERS:
            fields[s], notes[s] = stations.timed(records, s, year, reveal)
    if reveal:
        assert notes == read("inventory")["series"][str(year)]
    return fields, notes


def metadata():
    record = {"identity": lock("inventory"), "series": {}}
    for year in (2016, 2017):
        _, details = frame(year)
        record["series"][year] = details
        print(year, [(s, v["valid"], v["blanks"]) for s, v in details.items()])
    save("inventory", record)


if __name__ == "__main__":
    if sys.argv[1:] == ["--inventory"]:
        metadata()
    else:
        assert sys.argv[1:] in (["--approved-july"], ["--replay"])
        archive(sys.argv[1] == "--approved-july")
