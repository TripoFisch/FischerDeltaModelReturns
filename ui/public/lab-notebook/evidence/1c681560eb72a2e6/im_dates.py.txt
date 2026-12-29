"""Narrow date provenance fallback when a year-specific calendar is empty."""

from __future__ import annotations

import json
import sys
import time
from datetime import UTC, datetime
from urllib.parse import urlencode

import requests

from im_lock import hashes, started
from im_sources import CACHE, HERE, IMAGE, INDEX, digest, now, read, receipts, save


def plan():
    started()
    tiles = read("registry")["grids"]
    d = receipts()
    assert len(d) == 36
    assert not any(
        json.loads(p.read_bytes())["features"]
        for k, (r, p) in d.items()
        if k.startswith("dates-") and k.endswith("2022")
    )
    pts = [b["marker"] for b in tiles.values()]
    mp = {"points": pts, "spatialReference": {"wkid": 4326}}
    req = {
        "stations": INDEX.format(2022, 0)
        + "/query?"
        + urlencode(
            {
                "where": "1=1",
                "inSR": 4326,
                "geometryType": "esriGeometryMultipoint",
                "geometry": json.dumps(mp, separators=(",", ":")),
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "date",
                "returnGeometry": "false",
                "f": "json",
            }
        )
    }
    for k, v in tiles.items():
        bounds = ",".join(map(str, v["bounds"]))
        fields = {
            "where": "Category=1",
            "geometryType": "esriGeometryEnvelope",
            "geometry": bounds,
            "inSR": v["epsg"],
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "Name",
            "returnGeometry": "false",
            "f": "json",
        }
        req[k] = IMAGE.format(2022) + "/query?" + urlencode(fields)
    assert not (HERE / "flight-plan.json").exists()
    save(
        "flight-plan",
        {
            "utc": now(),
            "files": hashes(["pre.json", "im_dates.py", "recheck-plan.md"]),
            "requests": req,
            "initial": {r[1].name: digest(r[1]) for r in d.values()},
        },
    )


def retrieve(key):
    p = read("flight-plan")
    assert (
        sys.flags.optimize == 0 and datetime.now(UTC).date().isoformat() == "2026-12-29"
    )
    assert hashes(p["files"]) == p["files"]
    url = p["requests"][key]
    assert url.startswith(
        (INDEX.format(2022, 0) + "/query?", IMAGE.format(2022) + "/query?")
    )
    call = CACHE / ("flight-" + key + ".receipt")
    if call.exists():
        return
    assert (
        len(list(CACHE.glob("flight-*.receipt")))
        + len(list(CACHE.glob("naip-*.receipt")))
        < 48
    )
    r = {"utc": now(), "url": url, "name": key, "status": None}
    with call.open("x") as file:
        json.dump(r, file)
    b = bytearray()
    try:
        session = requests.Session()
        session.trust_env = False
        with session.get(
            url,
            headers={
                "User-Agent": "Sturgeon-Research/2.1.3 public Bay-Delta geography study"
            },
            allow_redirects=False,
            stream=True,
            timeout=(10, 30),
        ) as reply:
            r.update(status=reply.status_code, mime=reply.headers.get("Content-Type"))
            for block in reply.iter_content(16384):
                if len(b) + len(block) > 100000:
                    r["oversize"] = True
                    break
                b.extend(block)
    except requests.RequestException as exc:
        r["error"] = type(exc).__name__
    out = call.with_suffix(".bin")
    out.write_bytes(b)
    r.update(end=now(), bytes=len(b), sha256=digest(out))
    call.write_text(json.dumps(r, indent=1) + "\n")
    print(key, r["status"], len(b), flush=True)
    assert r["status"] != 429
    time.sleep(1.2)


def files():
    req = read("flight-plan")["requests"]
    result = {}
    for fn in sorted(CACHE.glob("flight-*.receipt")):
        p = fn.with_suffix(".bin")
        r = json.loads(fn.read_bytes())
        key = r["name"]
        assert (
            r["url"] == req[key]
            and p.stat().st_size == r["bytes"]
            and digest(p) == r["sha256"]
        )
        assert key not in result and fn.name == "flight-" + key + ".receipt"
        result[key] = (r, p)
    return result


def flight_hashes():
    return {
        z.name: digest(z)
        for r, p in files().values()
        for z in (p, p.with_suffix(".receipt"))
    }


def summarize():
    records = {}
    for k, (r, p) in files().items():
        d = json.loads(p.read_bytes())
        v = [a["attributes"] for a in d.get("features", [])]
        records[k] = {
            "status": r["status"],
            "count": len(v),
            "error": d.get("error", {}).get("code"),
            "dates": sorted({a["date"] for a in v if a.get("date")}),
            "names": sorted({a["Name"] for a in v if a.get("Name")}),
        }
    save("flight", {"files": flight_hashes(), "records": records})
    print({k: v["count"] for k, v in records.items()})


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        plan()
    elif cmd == "pilot":
        retrieve("stations")
        retrieve("newman")
    elif cmd == "all":
        for k in read("flight-plan")["requests"]:
            retrieve(k)
    elif cmd == "summary":
        summarize()
    else:
        raise ValueError(cmd)
