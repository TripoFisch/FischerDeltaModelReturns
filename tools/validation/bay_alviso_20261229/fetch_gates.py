"""Bounded public station inventory and historical Alviso meter archive. No user keys."""

import hashlib
import json
import os
import sys
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

import requests

A8 = "372525121584701"
SL = "11169750"
YEARS = (2016, 2017)
ROOT = Path(os.environ["ST"])
DEPOT = ROOT / "research"
REPORT = Path("archive.json")
BASE = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items"
assert ROOT.name == "alviso" and Path.cwd().name == "bay_alviso_20261229"
assert DEPOT.is_dir()
MAX = 16_000_000
PERMIT = (
    datetime(2026, 12, 29, 10, 55, tzinfo=UTC),
    datetime(2026, 12, 29, 11, 25, tzinfo=UTC),
)
# One physical site and year at a time. A8 gate flow first, then whole-network support.
STAGE = ("00065", "62620", "63160", "62614", "00062")
WQ = ("00300", "90860", "00480", "00095", "00010", "63680")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def lock(p):
    h = Path(p).read_bytes()
    for line in h.decode().splitlines():
        key, path = line.split("  ")
        assert sha(Path(path).read_bytes()) == key, path
    return sha(h)


def put(p, data):
    with p.open("x") as f:
        f.write(json.dumps(data, indent=2, allow_nan=False) + "\n")


def address(site, year, code):
    assert year in YEARS and site in (A8, SL)
    query = {"monitoring_location_id": "USGS-" + site, "limit": 5000, "f": "json"}
    if code is None:
        left, right = "07-15T00:00:00Z", "07-15T12:00:00Z"
    else:
        assert code.isdigit() and len(code) == 5
        query["parameter_code"] = code
        left, right = "07-01T00:00:00Z", "08-12T00:00:00Z"
    query["datetime"] = f"{year}-{left}/{year}-{right}"
    return BASE + "?" + urlencode(query), f"{site}-{year}-{code or 'inventory'}.json"


def get(d, site, year, code, *, live):
    url, name = address(site, year, code)
    path = DEPOT / name
    stamp = path.with_suffix(".reserve")
    receipt = path.with_suffix(".receipt")
    if not path.exists():
        if not live:
            raise FileNotFoundError(name)
        if d["requests"]:
            time.sleep(8.2)
        now = datetime.now(UTC)
        assert PERMIT[0] <= now < PERMIT[1], "quota window closed"
        assert len(list(DEPOT.glob("*.reserve"))) < 12
        stamp.touch(exist_ok=False)
        safe = {"requestedUTC": now.isoformat(), "url": url}
        with requests.get(
            url,
            headers={
                "Accept": "application/geo+json, application/json",
                "User-Agent": "Sturgeon/2.1.3 historical-research",
            },
            timeout=(16, 58),
            stream=True,
            allow_redirects=False,
        ) as r:
            safe.update(
                status=r.status_code,
                serverUTC=r.headers.get("Date"),
                limit=r.headers.get("X-RateLimit-Limit"),
                remaining=r.headers.get("X-RateLimit-Remaining"),
                retry=r.headers.get("Retry-After"),
            )
            put(receipt, safe)
            assert r.status_code == 200, "unexpected USGS status " + str(r.status_code)
            data = bytearray()
            for block in r.iter_content(65536):
                data += block
                if len(data) > MAX:
                    raise ValueError("response too large")
            with path.open("xb") as f:
                f.write(data)
    safe = json.loads(receipt.read_text())
    assert safe["url"] == url and safe["status"] == 200
    data = path.read_bytes()
    z = json.loads(data)
    assert len(z["features"]) == z["numberReturned"] <= 5000
    assert not any(a["rel"] == "next" for a in z["links"])
    inventory = defaultdict(set)
    for obj in z["features"]:
        p = obj["properties"]
        assert p["monitoring_location_id"] == "USGS-" + site
        if code is not None:
            assert p["parameter_code"] == code
        assert str(p["time"])[:4] == str(year)
        inventory[p["parameter_code"]].add(p["unit_of_measure"])
    codes = {q: sorted(units) for q, units in inventory.items()}
    safe.update(
        file=name,
        bytes=len(data),
        sha256=sha(data),
        codes=codes,
        rows=z["numberReturned"],
        site=site,
        year=year,
        parameter=code,
    )
    d["requests"].append(safe)
    print(name, codes, len(z["features"]), "quota", safe["remaining"], flush=True)
    if live and (safe["retry"] or (safe["remaining"] and int(safe["remaining"]) < 2)):
        raise SystemExit("Quota warning. No further requests.")
    return codes


def select(inv):
    keys = {s: set.intersection(*(set(inv[s, y]) for y in YEARS)) for s in (A8, SL)}
    selected = []

    def pick(site, options):
        k = next((code for code in options if code in keys[site]), None)
        if k:
            selected.append((site, k))

    pick(A8, ("00060",))
    for site in (A8, SL):
        levels = [
            code
            for code in sorted(keys[site])
            if inv[site, 2016][code] in (["ft"], ["m"])
            and inv[site, 2017][code] == inv[site, 2016][code]
        ]
        pick(site, STAGE + tuple(levels))
    for group in (WQ[:1], WQ[1:4], WQ[4:5], WQ[5:]):
        for site in (A8, SL):
            pick(site, group)
    # The article explicitly describes A8 discharge. If inventory is incomplete, test that parameter by name.
    if (A8, "00060") not in selected:
        selected.insert(0, (A8, "00060"))
    return selected[:4]


def build(live=False):
    d = {"identity": lock("archive.sha256"), "requests": []}
    inv = {(s, y): get(d, s, y, None, live=live) for s in (A8, SL) for y in YEARS}
    selected = select(inv)
    d["selected"] = [list(z) for z in selected]
    for s, code in selected:
        for y in YEARS:
            get(d, s, y, code, live=live)
    if REPORT.exists():
        assert d == json.loads(REPORT.read_text())
    else:
        put(REPORT, d)


if __name__ == "__main__":
    assert sys.argv[1:] in ([], ["--staged-window"])
    build(sys.argv[1:] == ["--staged-window"])
