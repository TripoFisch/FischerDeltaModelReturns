"""Bounded year-specific public NAIP requests and exact archive receipts."""

from __future__ import annotations

import json
import sys
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

from id_sources import CACHE, ROOT, archive, digest, inputs, previous
from id_sources import read as earlier
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
ID = VAL / "bay_survey_identity_20261229"
SV = VAL / "bay_channel_surveys_20261229"
REGION = ROOT / "regions" / "sf-bay-delta"
YEARS = (2020, 2022)
CRS = 32610
MAP = Transformer.from_crs(4326, CRS, always_xy=True)
SITE = {
    "newman": ("11274000", 2880, 1200),
    "wheatland": ("11424000", 2048, 1024),
    "stanislaus": ("11302000", 1600, 1000),
    "yolo": ("11453000", 3600, 1200),
    "tuolumne": ("11290000", 3600, 1200),
    "yuba": ("11421000", 1600, 1000),
    "clear": ("11372000", 960, 960),
    "cottonwood": ("11376000", 1600, 1000),
}
IMAGE = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_{}_4Band/ImageServer"
INDEX = "https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP{}_CONUS_AcquisitionDates/MapServer/{}"
SOURCES = {
    2020: "https://catalog.data.gov/dataset/naip-2020-4-band-60cm-california",
    2022: "https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed",
}


def save(name, data):
    (HERE / (name + ".json")).write_text(
        json.dumps(data, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def read(name):
    return previous(name, HERE)


def stable(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


def now():
    return datetime.now(UTC).isoformat()


def point(key):
    records = archive()[key]
    pts = {r.point for r in records}
    assert len(pts) == 1
    return next(iter(pts))


def grid(site):
    key, side, n = SITE[site]
    pt = point(key)
    u, v = map(round, MAP.transform(*pt))
    ext = [u - side // 2, v - side // 2, u + side // 2, v + side // 2]
    assert 0 < n <= 1200 and 1 <= side / n <= 3
    assert -123.0 < pt[0] < -120.0 and 37.0 < pt[1] < 41.0
    return {
        "site": key,
        "marker": pt,
        "width_m": side,
        "pixels": n,
        "bounds": ext,
        "epsg": CRS,
    }


def plan():
    assert inputs() == earlier("sources")["archived_inputs"]
    seen = {s for s, r in earlier("identity")["sites"].items() if r["key"]["multiple"]}
    assert seen | {"11424000", "11302000"} == {q[0] for q in SITE.values()}
    grids = {s: grid(s) for s in SITE}
    req = {}
    for y in YEARS:
        image = IMAGE.format(y)
        index = INDEX.format(y, {2020: 15, 2022: 0}[y])
        req[f"index-{y}"] = index + "?f=json"
        req[f"image-{y}"] = image + "?f=json"
        for name, r in grids.items():
            coord = ",".join(map(str, r["bounds"]))
            size = str(r["pixels"])
            fields = {
                "bbox": coord,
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
            req[f"tile-{name}-{y}"] = image + "/exportImage?" + urlencode(fields)
            prop = {
                "where": "1=1",
                "geometry": coord,
                "geometryType": "esriGeometryEnvelope",
                "inSR": CRS,
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "*",
                "returnGeometry": "false",
                "f": "json",
            }
            req[f"dates-{name}-{y}"] = index + "/query?" + urlencode(prop)
    save(
        "registry",
        {
            "archive": digest(ID / "sources.json"),
            "credits": "USDA NAIP via California Department of Fish and Wildlife, CC BY. USDA acquisition index.",
            "licenses": SOURCES,
            "grids": grids,
            "requests": req,
        },
    )
    print(len(req), "planned requests")


def retrieve(name):
    import requests

    assert sys.flags.optimize == 0
    spec = read("registry")
    target = spec["requests"][name]
    assert target.startswith(
        (
            "https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP20",
            "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_20",
        )
    )
    assert datetime.now(UTC).date().isoformat() == "2026-12-29"
    assert (HERE / "pre.json").exists()
    for k, h in read("pre")["files"].items():
        assert digest(HERE / k) == h
    assert len(list(CACHE.glob("naip-*.receipt"))) < 48
    if list(CACHE.glob("naip-" + name + "-*.receipt")):
        return
    path = CACHE / ("naip-" + name + "-1")
    call = path.with_suffix(".receipt")
    out = path.with_suffix(".bin")
    limit = 8000000 if name.startswith("tile-") else 500000
    record = {"name": name, "utc": now(), "url": target, "status": None}
    with call.open("x") as r:
        json.dump(record, r)
    content = bytearray()
    try:
        session = requests.Session()
        session.trust_env = False
        with session.get(
            target,
            headers={
                "User-Agent": "Sturgeon-Research/2.1.3 public Bay-Delta geography study",
                "Accept-Encoding": "identity",
            },
            allow_redirects=False,
            stream=True,
            timeout=(12, 65),
        ) as reply:
            record["status"] = reply.status_code
            record["mime"] = reply.headers.get("Content-Type")
            record["length"] = reply.headers.get("Content-Length")
            record["modified"] = reply.headers.get("Last-Modified")
            for block in reply.iter_content(32768):
                if len(content) + len(block) > limit:
                    record["over_limit"] = True
                    break
                content.extend(block)
    except requests.RequestException as exc:
        record["error"] = type(exc).__name__
    out.write_bytes(content)
    record.update(end=now(), sha256=sha256(content).hexdigest(), bytes=len(content))
    call.write_text(json.dumps(record, indent=1) + "\n")
    print(
        name,
        record["status"],
        record.get("mime"),
        len(content),
        record.get("error"),
        flush=True,
    )
    assert record["status"] != 429
    time.sleep(1.1)
    return record["status"]


def receipts():
    reg = read("registry")["requests"]
    index = {}
    for call in sorted(CACHE.glob("naip-*.receipt")):
        d = json.loads(call.read_bytes())
        key = d["name"]
        content = call.with_suffix(".bin")
        assert d["url"] == reg[key] and digest(content) == d["sha256"]
        assert d["bytes"] == content.stat().st_size
        assert key not in index and call.name == "naip-" + key + "-1.receipt"
        index[key] = (d, content)
    return index


def fetch(kind):
    assert kind in ("metadata", "pilot", "tiles", "dates")
    keys = read("registry")["requests"]
    for key in keys:
        if kind == "metadata" and key.startswith(("index-", "image-")):
            retrieve(key)
        if kind == "pilot" and key.startswith(("tile-newman-", "dates-newman-")):
            retrieve(key)
        if kind == "tiles" and key.startswith("tile-"):
            retrieve(key)
        if kind == "dates" and key.startswith("dates-"):
            retrieve(key)


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        plan()
    else:
        fetch(sys.argv[1])
