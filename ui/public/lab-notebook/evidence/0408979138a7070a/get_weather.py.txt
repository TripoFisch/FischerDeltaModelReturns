"""Bounded public GEFSv12 reforecast retrieval. Separate from all scoring."""

import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

from fetch_gates import YEARS, lock, put, sha

ROOT = Path(os.environ["ST"])
STORE = ROOT / "weather"
CAP = 260_000_000
NAMES = ("1-10", "10-16")
DATES = [f"{y}07{d}00" for y in YEARS for d in (15, 29)]
BASE = "https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast"
assert ROOT.name == "alviso" and Path.cwd().name == "bay_alviso_20261229"


def path(date, period):
    assert date in DATES and period in NAMES
    src = f"{BASE}/{date[:4]}/{date}/c00/Days:{period}/tmp_2m_{date}_c00.grib2"
    name = STORE / (date + "_" + period + ".grib2")
    receipt = name.with_suffix(".json")
    return src, name, receipt


def fetch(date, period, spare):
    src, name, note = path(date, period)
    if note.exists():
        row = json.loads(note.read_text())
        assert row["url"] == src
        if row["complete"]:
            assert sha(name.read_bytes()) == row["sha256"]
        return row
    assert not name.exists()
    data = bytearray()
    row = {
        "url": src,
        "private": name.name,
        "utc": datetime.now(UTC).isoformat(),
        "bytes": 0,
        "complete": False,
        "identity": lock("weather.sha256"),
    }
    if spare > 0:
        try:
            with requests.get(
                src,
                headers={
                    "User-Agent": "Sturgeon/2.1.3 research reforecast",
                    "Accept-Encoding": "identity",
                },
                stream=True,
                allow_redirects=False,
                timeout=(15, 75),
            ) as r:
                row.update(
                    status=r.status_code,
                    archive_modified=r.headers.get("Last-Modified"),
                    source_date=r.headers.get("Date"),
                    length=int(r.headers.get("Content-Length", "0")),
                )
                assert r.status_code == 200 and 0 < row["length"] <= spare
                for block in r.iter_content(131072):
                    assert len(data) + len(block) <= row["length"]
                    data += block
                assert (
                    len(data) == row["length"]
                    and data[:4] == b"GRIB"
                    and data[-4:] == b"7777"
                )
                with name.open("xb") as f:
                    f.write(data)
                row.update(complete=True, sha256=sha(data))
        except (AssertionError, requests.RequestException) as exc:
            row["error"] = type(exc).__name__
    row["bytes"] = len(data)
    put(note, row)
    print(name.name, row.get("status"), row.get("length"), row["complete"], flush=True)
    return row


def run(mode):
    identity = lock("weather.sha256")
    STORE.mkdir(exist_ok=True)
    used = 0
    stored = []
    stop = False
    for date in DATES:
        for period in NAMES:
            _, _, note = path(date, period)
            if not note.exists():
                if stop:
                    continue
                if stored:
                    time.sleep(3.0)
            item = fetch(date, period, CAP - used)
            used += item["bytes"]
            assert used <= CAP and item["identity"] == identity
            stored.append(item)
            if mode == "--sample":
                return
            if (
                item.get("status") in (403, 404, 429)
                or item.get("length", 0) > CAP - used + item["bytes"]
            ):
                stop = True
    assert len(stored) <= 8
    put(
        Path("weather.json"),
        {"identity": identity, "cap": CAP, "bytes": used, "files": stored},
    )


if __name__ == "__main__":
    assert sys.argv[1:] in (["--sample"], ["--complete"])
    run(sys.argv[1])
