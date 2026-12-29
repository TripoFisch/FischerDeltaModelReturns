"""Explicit new site windows, dated exposure metadata and immutable image receipts."""

from __future__ import annotations

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import requests
from ax_sources import anchors, previous, xy
from ax_sources import read as earlier
from im_geometry import length, line
from im_sources import CACHE, CRS, IMAGE, INDEX, SOURCES, digest
from im_sources import read as imaging

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AX = HERE.parent / "bay_river_axis_20261229"
LABELS = {
    "keswick": "11370500",
    "bend": "11377100",
    "colusa": "11389500",
    "freeport": "11447650",
    "fair": "11446500",
    "ripon": "11303000",
}
YEARS = (2020, 2022)
BUDGET = 65000000


def now():
    return datetime.now(UTC).isoformat()


def save(name, data):
    (HERE / (name + ".json")).write_text(
        json.dumps(data, allow_nan=False, indent=1, default=lambda x: x.tolist()) + "\n"
    )


def read(name):
    return previous(name, HERE)


def station(name):
    site = LABELS[name]
    return next(v for v in anchors().values() if v["field"] == site)


def labels(name):
    row = station(name)
    k = row["reach"]
    anchors_m = np.array([row["registered_m"], row["closest_m"]])
    origin = max(0.0, np.floor((anchors_m.min() - 550.0) / 10.0) * 10.0)
    end = min(
        length(k), line(k).length, np.ceil((anchors_m.max() + 550.0) / 10.0) * 10.0
    )
    q = np.arange(origin, end + 1e-8, 10.0)
    return k, anchors_m, q


def envelope(name):
    k, s, q = labels(name)
    points = xy(k, q)
    low = points.min(axis=0)
    high = points.max(axis=0)
    center = np.rint(0.5 * (low + high)).astype(int)
    half = int(np.ceil((max(high - low) / 2 + 300) / 10) * 10)
    side = 2 * half
    n = 950
    assert 1 <= side / n <= 3.6
    bounds = np.r_[center - half, center + half].tolist()
    return {
        "key": LABELS[name],
        "route": k,
        "anchors": s,
        "range": [q[0], q[-1]],
        "n": len(q),
        "pixels": n,
        "width_m": side,
        "epsg": CRS,
        "bounds": bounds,
    }


def plan():
    assert earlier("ranking")["chosen"] == "center"
    previous_sites = imaging("registry")["grids"]
    assert not set(LABELS.values()) & {v["site"] for v in previous_sites.values()}
    stable = {
        anchors()[k]["field"] for k, r in earlier("projection").items() if r["stable"]
    }
    assert (stable - {"11424000"}) | {"11370500"} == set(LABELS.values())
    grids = {name: envelope(name) for name in LABELS}
    req = {}
    for year in YEARS:
        for name, x in grids.items():
            b = ",".join(map(str, x["bounds"]))
            size = str(x["pixels"])
            pix = {
                "bbox": b,
                "bboxSR": CRS,
                "size": size + "," + size,
                "imageSR": CRS,
                "format": "tiff",
                "pixelType": "U8",
                "interpolation": "RSP_NearestNeighbor",
                "bandIds": "0,1,2,3",
                "compression": "LZ77",
                "adjustAspectRatio": "false",
                "f": "image",
            }
            shape = {
                "where": "Category=1",
                "geometryType": "esriGeometryEnvelope",
                "geometry": b,
                "inSR": CRS,
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "Name",
                "returnGeometry": "false",
                "f": "json",
            }
            req[f"names-{name}-{year}"] = (
                IMAGE.format(year) + "/query?" + urlencode(shape)
            )
            if year == 2020:
                query = shape | {"where": "1=1", "outFields": "date"}
                req[f"index-{name}-{year}"] = (
                    INDEX.format(year, 15) + "/query?" + urlencode(query)
                )
            req[f"tile-{name}-{year}"] = (
                IMAGE.format(year) + "/exportImage?" + urlencode(pix)
            )
    save(
        "registry",
        {
            "sources": SOURCES,
            "credit": "USDA NAIP via California Department of Fish and Wildlife, CC BY",
            "grids": grids,
            "requests": req,
            "budget_bytes": BUDGET,
        },
    )
    print({k: v["width_m"] for k, v in grids.items()})


def retrieve(name, target):
    assert (
        datetime.now(UTC).date().isoformat() == "2026-12-29" and sys.flags.optimize == 0
    )
    assert target.startswith(
        (
            "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_20",
            "https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP2020_CONUS_AcquisitionDates/MapServer/15/query?",
        )
    )
    assert read("registry")["requests"][name] == target
    output = CACHE / ("ind-" + name + ".bin")
    receipt = output.with_suffix(".receipt")
    if receipt.exists():
        return
    cap = 5300000 if name.startswith("tile") else 60000
    assert len(list(CACHE.glob("ind-*.receipt"))) < 30
    assert sum(f.stat().st_size for f in CACHE.glob("ind-*.bin")) + cap <= BUDGET
    r = {"name": name, "url": target, "utc": now(), "status": None}
    with receipt.open("x") as f:
        json.dump(r, f)
    body = bytearray()
    try:
        session = requests.Session()
        session.trust_env = False
        with session.get(
            target,
            headers={
                "User-Agent": "Sturgeon-Research/2.1.3 Bay watershed study",
                "Accept-Encoding": "identity",
            },
            allow_redirects=False,
            stream=True,
            timeout=(12, 65),
        ) as response:
            r["status"] = response.status_code
            r["mime"] = response.headers.get("Content-Type")
            r["modified"] = response.headers.get("Last-Modified")
            for b in response.iter_content(32768):
                if len(body) + len(b) > cap:
                    r["oversize"] = True
                    break
                body.extend(b)
    except requests.RequestException as exc:
        r["error"] = type(exc).__name__
    output.write_bytes(body)
    r.update(end=now(), bytes=len(body), sha256=digest(output))
    receipt.write_text(json.dumps(r, indent=1) + "\n")
    print(name, r["status"], len(body), r.get("error"), flush=True)
    assert r["status"] != 429
    time.sleep(1.15)


def records(year):
    expected = read("registry")["requests"]
    rows = {}
    for key, url in expected.items():
        if not key.endswith(str(year)):
            continue
        p = CACHE / ("ind-" + key + ".bin")
        call = json.loads(p.with_suffix(".receipt").read_bytes())
        assert (
            call["url"] == url and call["name"] == key and digest(p) == call["sha256"]
        )
        assert p.stat().st_size == call["bytes"]
        rows[key] = (call, p)
    return rows


def imagery(year):
    return {
        q.name: digest(q)
        for _, p in records(year).values()
        for q in (p, p.with_suffix(".receipt"))
    }


def request(year):
    from gp_lock import check, selected

    assert year in YEARS
    if year == 2020:
        check()
    else:
        selected()
    for k, url in read("registry")["requests"].items():
        if k.endswith(str(year)):
            retrieve(k, url)
    print(len(records(year)))


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        plan()
    else:
        request(int(sys.argv[1]))
