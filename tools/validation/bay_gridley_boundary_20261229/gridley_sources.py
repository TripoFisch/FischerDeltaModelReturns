"""Bounded NOAA product and CDEC source retrieval with independent clock evidence."""

import csv
import hashlib
import io
import json
import os
import re
import sys
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode
from zipfile import ZipFile

import requests

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
ROOT = HERE.parents[2]
THERMAL = VAL / "bay_thermal_source_20261229"
CACHE = Path(os.environ["SCR"])
PREVIOUS = Path(os.environ["RAWST"])
CDEC = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
NOAA = "https://www.cnrfc.noaa.gov/csv/"
SUMMER = ("0526", "0609", "0701", "0803")
YEARS = (2021, 2022, 2023, 2024, 2026)
WINTER = ("0201", "0215", "0301", "0315")
DATES = {str(y): tuple(str(y) + d for d in SUMMER) for y in YEARS[2:]}
DATES["winter"] = tuple("2026" + d for d in WINTER)
OPEN = ("2023", "2024", "2026")
GATES = ("GRIC1", "ORDC1")
H = 3600
DAY = H * 24
CFS = 0.028316846592


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(name, root=HERE):
    return json.loads((root / (name + ".json")).read_bytes())


def save(name, v):
    (HERE / (name + ".json")).write_text(
        json.dumps(v, allow_nan=False, indent=1, default=lambda x: x.item()) + "\n"
    )


def time0(start):
    assert start in sum(DATES.values(), ())
    return int(
        datetime.strptime(start, "%Y%m%d").replace(hour=8, tzinfo=UTC).timestamp()
    )


def fetch(name, url):
    assert url.startswith((CDEC, NOAA)) and "2025-" not in url
    assert re.fullmatch(r"[a-zA-Z0-9_-]+", name)
    path = CACHE / (name + ".bin")
    weather = url.startswith(NOAA)
    limit = 6000000 if weather else 3500000
    headers = {"User-Agent": "Sturgeon/2.1.3 archived Gridley comparison"}
    if not path.exists():
        if weather:
            used = sum(p.stat().st_size for p in CACHE.glob("*-cnrfc-*.bin"))
            limit = min(limit, 80000000 - used)
            if limit < 50000:
                raise RuntimeError("Stop at bound")
        error = ""
        for wait in (2, 8, 24):
            time.sleep(wait)
            try:
                with requests.get(
                    url, headers=headers, stream=True, timeout=(12, 40)
                ) as r:
                    if r.status_code == 429:
                        raise RuntimeError("pause archive retrievals")
                    if r.status_code not in (403, 404, 410):
                        r.raise_for_status()
                    assert r.url.startswith((CDEC, NOAA))
                    data = r.raw.read(limit + 1, decode_content=True)
                    assert len(data) <= limit
                    if r.status_code == 200 and not weather:
                        assert isinstance(json.loads(data), list)
                    m = r.headers.get("Last-Modified")
                    path.write_bytes(data)
                    q = {
                        "url": url,
                        "retrieved": time.time(),
                        "status": r.status_code,
                        "bytes": len(data),
                        "modified": int(parsedate_to_datetime(m).timestamp())
                        if m
                        else None,
                        "sha256": digest(path),
                        "path": path.name,
                    }
                    path.with_suffix(".receipt").write_text(
                        json.dumps(q, indent=1) + "\n"
                    )
                    break
            except (requests.RequestException, OSError, ValueError) as e:
                error = str(e)
        if not path.exists():
            raise RuntimeError(error)
    q = json.loads(path.with_suffix(".receipt").read_bytes())
    assert q["url"] == url and digest(path) == q["sha256"]
    return path, q


def issue(start):
    t = time0(start) - 20 * H
    return datetime.fromtimestamp(t, UTC).strftime("%Y%m%d%H")


def archive(group, start, kind):
    key = issue(start)
    assert start in DATES[group] and kind in ("det", "ensemble")
    suffix = "csv_export" if kind == "det" else "hefs_csv_hourly"
    url = NOAA + key + "_FeatherYuba_" + suffix + ".zip"
    return fetch(group + "-cnrfc-" + key + "-" + kind, url)


def probe():
    start = DATES["2023"][0]
    for k in ("det", "ensemble"):
        path, q = archive("2023", start, k)
        print(k, q)
        if q["status"] != 200:
            continue
        with ZipFile(path) as z:
            [key] = z.namelist()
            with io.TextIOWrapper(z.open(key), encoding="utf-8-sig") as f:
                labels, types = next(csv.reader(f)), next(csv.reader(f))
                print(
                    key, len(labels), sorted(set(zip(labels, types, strict=True)))[:75]
                )
                rows = [row for row in csv.reader(f)]
                print(len(rows), rows[0][0], rows[-1][0])


def water(group):
    # Existing archived hourly and event data supply the rest of summer.
    winter = group == "winter"
    year = "2026" if winter else group
    windows = (
        (("01-21", "02-25"), ("02-25", "03-31"))
        if winter
        else (("05-18", "06-25"), ("06-25", "07-30"), ("07-30", "08-20"))
    )
    requests = [("GRL", 1, "E"), ("FSB", 20, "E")]
    if winter:
        requests.extend([("GRL", 20, "E"), ("THA", 85, "H"), ("ORO", 15, "H")])
    out = {}
    for j, (a, b) in enumerate(windows):
        for site, sensor, duration in requests:
            key = f"{group}-{site}{sensor}-{j}"
            # Start one day before a boundary so daylight query behavior cannot hide a sample.
            url = CDEC + urlencode(
                {
                    "Stations": site,
                    "SensorNums": sensor,
                    "dur_code": duration,
                    "Start": f"{year}-{a}",
                    "End": f"{year}-{b}",
                }
            )
            p, q = fetch(key, url)
            rows = json.loads(p.read_bytes()) if q["status"] == 200 else []
            assert all(
                v["stationId"] == site
                and int(v["SENSOR_NUM"]) == sensor
                and v["durCode"] == duration
                for v in rows
            )
            out[key] = {**q, "n": len(rows)}
            print(key, q["bytes"], len(rows), flush=True)
    save("water-" + group, out)


def run(group):
    assert group in DATES
    if group == "winter":
        from seal_gridley import check

        check()
    records = {}
    for start in DATES[group]:
        for kind in ("det", "ensemble"):
            _p, q = archive(group, start, kind)
            records[start + "-" + kind] = q
            print(start, kind, q["status"], q["bytes"], flush=True)
    save("issued-" + group, records)
    water(group)


if __name__ == "__main__":
    if sys.argv[1:] == ["probe"]:
        probe()
    else:
        for group in sys.argv[1:]:
            run(group)
