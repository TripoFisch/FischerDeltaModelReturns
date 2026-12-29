"""Bounded USGS cross-section retrieval for the actual Bay river shape registry."""

from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import requests
from fdmr_plugins.river_routing import fields
from fdmr_runner.region import load_region

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
ROOT = HERE.parents[2]
REGION = ROOT / "regions/sf-bay-delta/region.toml"
PRIOR = VAL / "bay_compound_flume_20261229"
CACHE = Path(os.environ["SCR"])
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements/items?"
DATES = "2017-01-01T00:00:00Z/2024-12-31T23:59:59Z"
CAP = 4_000_000
LIMIT = 5000
TRIES = 42
START = "2026-12-29T06:10:00+00:00"
END = "2026-12-29T07:09:00+00:00"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(name, folder=HERE):
    return json.loads((folder / (name + ".json")).read_bytes())


def write(path, value):
    if path.exists():
        raise FileExistsError(path.name)
    path.write_text(
        json.dumps(value, allow_nan=False, indent=1, default=lambda v: v.item()) + "\n"
    )


def save(name, value):
    # Evaluation runs only in a disposable copy when a result already exists.
    path = HERE / (name + ".json")
    path.write_text(
        json.dumps(value, allow_nan=False, indent=1, default=lambda v: v.item()) + "\n"
    )


def url(site):
    assert re.fullmatch("[0-9]{8}", site)
    params = {
        "monitoring_location_id": "USGS-" + site,
        "datetime": DATES,
        "f": "json",
        "limit": LIMIT,
    }
    return API + urlencode(params)


def sites():
    region = load_region(REGION)
    chosen = {
        s["id"]: fields.channel_method(region, s["id"])
        for s in region.reaches
        if s["kind"] == "river-routing"
    }
    direct = {}
    missing = []
    for g in region.gauges:
        row = {
            "route": g.reach,
            "station": g.site,
            "place": g.name,
            "source": g.source,
            "shape": g.place_site,
        }
        if chosen[g.reach] != fields.POWER_LAW or not g.place_site:
            missing.append(row)
            continue
        direct.setdefault(g.place_site, []).append(row)
    previous = read("bay-audit", PRIOR)
    assert sorted(
        g["shape_site"]
        for g in previous["gauges"]
        if g["shape_site"] and g["method"] == fields.POWER_LAW
    ) == sorted(k for k, v in direct.items() for _ in v)
    assert len(direct) == 35 and sum(map(len, direct.values())) == 42
    return {
        "methods": chosen,
        "excluded": missing,
        "direct": direct,
        "requests": {k: url(k) for k in sorted(direct)},
    }


def available():
    return (
        datetime.fromisoformat(START) <= datetime.now(UTC) < datetime.fromisoformat(END)
    )


def fetch(session, site, attempt):
    assert site in sites()["requests"] and attempt in (1, 2)
    if not available():
        raise RuntimeError("The original quota slot is closed")
    n = len(list(CACHE.glob("*.receipt")))
    if n >= TRIES:
        raise RuntimeError("Bound reached")
    assert not any(
        json.loads(p.read_bytes()).get("status") == 429 for p in CACHE.glob("*.receipt")
    )
    name = f"public-{site}-{attempt}"
    path = CACHE / (name + ".bin")
    meta = CACHE / (name + ".receipt")
    if path.exists() or meta.exists():
        raise FileExistsError(name)
    record = {
        "site": site,
        "utc": datetime.now(UTC).isoformat(),
        "url": url(site),
        "attempt": attempt,
        "status": 0,
    }
    data = b""
    try:
        with session.get(
            url(site), timeout=(10, 45), stream=True, allow_redirects=False
        ) as r:
            record.update(status=r.status_code, modified=r.headers.get("Last-Modified"))
            raw = r.raw.read(CAP + 1, decode_content=True)
            if len(raw) > CAP:
                record["problem"] = "too large"
            else:
                data = raw
    except (OSError, requests.RequestException) as exc:
        record["problem"] = type(exc).__name__
    path.write_bytes(data)
    record.update(bytes=len(data), sha256=digest(path), body=path.name)
    write(meta, record)
    if record["status"] == 429:
        raise RuntimeError("Rate limited, stop")
    return record


def acquire():
    from sv_lock import check

    check()
    assert available()
    calls = 0
    scheduled = list(sites()["requests"])
    retry = []
    with requests.Session() as session:
        session.trust_env = False
        session.headers.update(
            {"User-Agent": "Sturgeon/2.1.3 field section comparison"}
        )
        for attempt, series in [(1, scheduled), (2, retry)]:
            for site in series:
                if calls >= TRIES or not available():
                    return
                if (CACHE / f"public-{site}-{attempt}.receipt").exists():
                    continue
                if calls:
                    time.sleep(11.0)
                result = fetch(session, site, attempt)
                calls += 1
                print(calls, site, result["status"], result["bytes"], flush=True)
                if result["status"] in (0, 500, 502, 503, 504) and attempt == 1:
                    retry.append(site)
                if result["status"] in (400, 401, 403, 404):
                    raise RuntimeError("Review request before any further collection")


def raw(site, info):
    path = CACHE / info["body"]
    assert (
        path.name == info["body"]
        and info["site"] == site
        and digest(path) == info["sha256"]
    )
    return json.loads(path.read_bytes())


def index():
    requests = sites()["requests"]
    available = {}
    ledger = []
    for p in sorted(CACHE.glob("*.receipt")):
        r = json.loads(p.read_bytes())
        k = r["site"]
        assert k in requests and r["url"] == requests[k]
        assert digest(CACHE / r["body"]) == r["sha256"]
        ledger.append(r)
        if r["status"] != 200 or "problem" in r:
            continue
        d = raw(k, r)
        if d["type"] != "FeatureCollection":
            raise ValueError("Expected observations")
        ff = d["features"]
        if (
            any(link.get("rel") == "next" for link in d.get("links", []))
            or len(ff) >= LIMIT
        ):
            continue
        if d.get("numberMatched") not in (None, "unknown", len(ff)):
            continue
        for f in ff:
            x = f["properties"]
            assert x["monitoring_location_id"] == "USGS-" + k
            t = datetime.fromisoformat(x["time"])
            assert t.tzinfo and 2017 <= t.astimezone(UTC).year <= 2024
        assert k not in available
        available[k] = {**r, "rows": len(ff)}
    assert len(ledger) <= TRIES
    result = {
        "window": DATES,
        "attempts": ledger,
        "available": available,
        "excluded": sorted(set(requests) - set(available)),
    }
    save("sources", result)
    print(len(ledger), len(available), sum(v["rows"] for v in available.values()))


if __name__ == "__main__":
    if sys.argv[1:] == ["sites"]:
        save("registry", sites())
    elif sys.argv[1:] == ["collect"]:
        acquire()
    elif sys.argv[1:] == ["index"]:
        index()
    else:
        raise ValueError("sites, collect or index")
