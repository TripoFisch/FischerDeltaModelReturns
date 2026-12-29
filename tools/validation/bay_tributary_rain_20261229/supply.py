"""Public archive chronology, sampled once before candidate registration."""

import datetime as dt
import hashlib
import json
import os
import time
from pathlib import Path
from urllib.parse import urlencode
from zipfile import ZipFile

import requests
from fdmr_adapters.gefs import apcp_range, source_url

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ["SCR"])


def fetch(url, key, limit, span=None):
    path = CACHE / key
    evidence = CACHE / (key + ".receipt")
    if evidence.is_file():
        item = json.loads(evidence.read_bytes())
        assert item["url"] == url
        if item["status"] in (200, 206):
            assert digest(path) == item["sha256"]
        return item
    time.sleep(0.8)
    h = {"User-Agent": "Sturgeon/2.1.3 public-weather research"}
    if span:
        h["Range"] = f"bytes={span[0]}-{span[1] - 1}"
    with requests.get(url, headers=h, timeout=(12, 35), stream=True) as r:
        item = {
            "url": url,
            "retrieved": int(time.time()),
            "status": r.status_code,
            "source_modified": r.headers.get("Last-Modified"),
        }
        if r.status_code in (200, 206):
            if span:
                assert r.status_code == 206 and r.headers["Content-Range"].startswith(
                    f"bytes {span[0]}-{span[1] - 1}/"
                )
            raw = r.raw.read(limit + 1, decode_content=True)
            assert 0 < len(raw) <= limit and (not span or len(raw) == span[1] - span[0])
            path.write_bytes(raw)
            item.update(sha256=digest(path), bytes=len(raw))
        elif r.status_code not in (403, 404, 410):
            r.raise_for_status()
    evidence.write_text(json.dumps(item))
    return item


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, data):
    (HERE / name).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")


def cnrfc(date, kind):
    key = f"{date}12_UpperSacramento_{kind}.zip"
    item = fetch("https://www.cnrfc.noaa.gov/csv/" + key, key, 5000000)
    if item["status"] == 200:
        with ZipFile(CACHE / key) as z:
            assert len(z.namelist()) == 1
            with z.open(z.namelist()[0]) as r:
                k = r.readline().decode().strip().split(",")
                s = r.readline().decode().strip().split(",")
                item["points"] = {
                    p: [sorted({t for t, j in zip(s, k) if j == p}), k.count(p)]
                    for p in set(k)
                }
                timestamps = [line.split(b",")[0].decode() for line in r]
                item["time"] = [timestamps[0], timestamps[-1], len(timestamps)]
    return item


def usgs(site, start, end, kind="daily"):
    params = {
        "monitoring_location_id": "USGS-" + site,
        "parameter_code": "00060",
        "datetime": start + "/" + end,
        "limit": 5000,
        "f": "json",
    }
    if kind == "daily":
        params["statistic_id"] = "00003"
    key = f"{site}-{start[:10]}-{end[:10]}-{kind}.json"
    return fetch(
        f"https://api.waterdata.usgs.gov/ogcapi/v0/collections/{kind}/items?"
        + urlencode(params),
        key,
        12000000,
    ), CACHE / key


if __name__ == "__main__":
    evidence = {}
    for day in (20241118, 20241119):
        for kind in ("csv_export", "hefs_csv_hourly"):
            item = cnrfc(day, kind)
            evidence[f"{day}-{kind}"] = item
            print(
                day,
                kind,
                item["status"],
                item.get("bytes"),
                item.get("source_modified"),
                item.get("time"),
                list(item.get("points", {})),
                flush=True,
            )
    issue = int(dt.datetime(2024, 11, 18, tzinfo=dt.UTC).timestamp())
    url = source_url(issue, "c00", 348)
    idx = fetch(url + ".idx", "pilot.idx", 256000)
    evidence["idx"] = idx
    if idx["status"] == 200:
        a, b, name = apcp_range((CACHE / "pilot.idx").read_bytes())
        msg = fetch(url, "pilot.grib", b - a, [a, b])
        msg.update(name=name, span=[a, b])
        evidence["rain"] = msg
        print("GEFS", msg, flush=True)
    item, path = usgs("11374000", "2024-11-14", "2024-12-01")
    evidence["Cow"] = item
    print("USGS", item)
    print(json.loads(path.read_bytes())["features"][0]["properties"])
    save("search.json", evidence)
