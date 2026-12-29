"""Fixed NOAA CO-OPS clocks and sealed archival receipts for two tidal piers."""

import hashlib
import json
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

import requests

BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
TARGET = {"9414290": (-122.46667, 37.80667), "9414750": (-122.29833, 37.77167)}
ST = Path(os.environ["ST"])
CACHE = ST / "water"
assert ST.name == "shoreheat" and Path.cwd().name == "bay_shoreheat_20261229"
LIMIT = 5_000_000


def start(year):
    return datetime(year, {2016: 11, 2017: 3}[year], 1, tzinfo=UTC)


def entries():
    for year in (2016, 2017):
        for site in TARGET:
            for days in (0, 21):
                a = start(year) + timedelta(days=days)
                b = a + timedelta(days=20)
                params = {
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
                    "url": BASE + "?" + urlencode(params),
                    "year": year,
                    "site": site,
                    "a": a.isoformat(),
                    "b": (b + timedelta(days=1)).isoformat(),
                    "file": f"{site}-{year}-{days}.json",
                }


def save(file, data):
    with Path(file).open("x") as f:
        f.write(json.dumps(data, indent=2, allow_nan=False) + "\n")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lock(name):
    path = Path(name + ".sha256")
    for line in path.read_text().splitlines():
        digest, p = line.split("  ", 1)
        assert p == Path(p).name and sha(p) == digest, p
    return sha(path)


def read(name):
    data = json.loads(Path(name + ".json").read_bytes())
    assert data["identity"] == lock(name)
    return data


def request(entry):
    file = CACHE / entry["file"]
    token = file.with_suffix(".reserve")
    assert (
        not token.exists()
        and not file.exists()
        and len(list(CACHE.glob("*.reserve"))) < 8
    )
    t = datetime.now(UTC)
    assert (
        t.strftime("%Y-%m-%d") == "2026-12-29" and t.hour == 12 and 20 <= t.minute < 45
    )
    save(token, entry)
    record = {**entry, "utc": t.isoformat(), "complete": False}
    try:
        with requests.get(
            entry["url"],
            headers={
                "Accept-Encoding": "identity",
                "User-Agent": "Sturgeon water research 2.1.3",
            },
            allow_redirects=False,
            stream=True,
            timeout=(12, 50),
        ) as r:
            record.update(
                status=r.status_code,
                modified=r.headers.get("Last-Modified"),
                date=r.headers.get("Date"),
            )
            assert (
                r.status_code == 200
                and int(r.headers.get("Content-Length", "0")) <= LIMIT
            )
            body = bytearray()
            for block in r.iter_content(32768):
                assert len(body) + len(block) <= LIMIT
                body += block
            assert (
                body and body.lstrip().startswith(b"{") and body.rstrip().endswith(b"}")
            )
            with file.open("xb") as out:
                out.write(body)
            record.update(bytes=len(body), sha256=sha(file), complete=True)
    except (AssertionError, requests.RequestException) as exc:
        record["error"] = type(exc).__name__
    save(file.with_suffix(".receipt"), record)
    return record


def raw(entry):
    p = CACHE / entry["file"]
    assert sha(p) == entry["sha256"] and p.stat().st_size <= LIMIT
    return json.loads(p.read_bytes())


def main():
    assert sys.argv[1:] in (["--registered"], ["--private-replay"])
    current = sys.argv[1] == "--registered"
    result = {"identity": lock("water"), "records": []}
    assert not Path("water.json").exists() and CACHE.is_dir()
    if current:
        assert not list(CACHE.glob("*.reserve"))
    for entry in entries():
        if current:
            if result["records"]:
                time.sleep(5)
            item = request(entry)
        else:
            item = json.loads(
                (CACHE / entry["file"]).with_suffix(".receipt").read_bytes()
            )
        assert all(item[k] == value for k, value in entry.items())
        result["records"].append(item)
        print(entry["file"], item.get("status"), item.get("bytes"), flush=True)
        if not item["complete"]:
            break
        assert sha(CACHE / item["file"]) == item["sha256"]
    save("water.json", result)


if __name__ == "__main__":
    main()
