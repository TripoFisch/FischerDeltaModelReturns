"""Three bounded public 2022 NAIP image and source-flight queries, with receipts."""

import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import sleep
from urllib.parse import urlencode

import requests

from history import WORK, digest, frozen, grids, read, save

BASE = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer"
CATALOG = "https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed"
CREDIT = "USDA National Agriculture Imagery Program 2022, distributed by the California Department of Fish and Wildlife. CC BY."
DATA = WORK / "lab"
GRID = 32610
PANELS = {
    "south": ("outside_main", 0),
    "north": ("outside_main", 1),
    "extra": ("main_dry", 0),
}
BOUNDS = {"tile": 8_000_000, "index": 256_000}


def plan():
    assert not Path("tiles.json").exists()
    ranked = read("channels.json")
    assert ranked["identity"] == frozen("channels")
    cases = ranked["cases"]["full"]["parts"]
    details = {}
    for key, (field, no) in PANELS.items():
        center = cases[field]["largest"][no]
        x, y = map(round, grids.PROJ.transform(*center["inside_lonlat"]))
        limits = [x - 1800, y - 1800, x + 1800, y + 1800]
        box = ",".join(map(str, limits))
        params = {
            "bbox": box,
            "bboxSR": GRID,
            "imageSR": GRID,
            "size": "1200,1200",
            "format": "tiff",
            "pixelType": "U8",
            "interpolation": "RSP_NearestNeighbor",
            "bandIds": "0,1,2,3",
            "compression": "LZ77",
            "adjustAspectRatio": "false",
            "f": "image",
        }
        match = {
            "where": "Category=1",
            "geometryType": "esriGeometryEnvelope",
            "geometry": box,
            "inSR": GRID,
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "Name",
            "returnGeometry": "false",
            "f": "json",
        }
        details[key] = {
            "kind": field,
            "source": center,
            "bounds": limits,
            "index": BASE + "/query?" + urlencode(match),
            "tile": BASE + "/exportImage?" + urlencode(params),
        }
    save(
        "tiles",
        {
            "lock": frozen("air"),
            "service": BASE,
            "catalogue": CATALOG,
            "credit": CREDIT,
            "epsg": GRID,
            "spacing_m": 3,
            "views": details,
            "maximum_bytes": BOUNDS,
        },
    )


def request(name, kind, url):
    target = DATA / ("air-" + name + "-" + kind + ".bin")
    note = target.with_suffix(".receipt")
    assert kind in BOUNDS and name in PANELS and url.startswith(BASE + "/")
    assert not note.exists() and not target.exists()
    utc = datetime.now(UTC).isoformat()
    row = {"name": target.name, "url": url, "utc": utc, "status": None, "usable": False}
    with note.open("x") as f:
        json.dump(row, f)
    try:
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon-Research/2.1.3 Bay geometry"},
            allow_redirects=False,
            timeout=(12, 60),
            stream=True,
        ) as r:
            row["status"] = r.status_code
            row["type"] = r.headers.get("Content-Type")
            row["date"] = r.headers.get("Date")
            assert r.status_code == 200
            raw = bytearray()
            for chunk in r.iter_content(32768):
                assert len(raw) + len(chunk) <= BOUNDS[kind]
                raw.extend(chunk)
            target.write_bytes(raw)
            row.update(bytes=len(raw), sha256=digest(target))
            if kind == "tile":
                assert raw[:4] in (b"II*\x00", b"MM\x00*")
                row["usable"] = True
            else:
                source = json.loads(raw)
                assert not source.get("exceededTransferLimit", False)
                names = [x["attributes"]["Name"] for x in source["features"]]
                dates = sorted(
                    {d for key in names for d in re.findall(r"2022[01]\d[0-3]\d", key)}
                )
                row["sources"] = names
                row["dates"] = [
                    datetime.strptime(d, "%Y%m%d").date().isoformat() for d in dates
                ]
                row["usable"] = bool(names) and all(
                    any(d in s for d in dates) for s in names
                )
    except (
        AssertionError,
        requests.RequestException,
        KeyError,
        ValueError,
        TypeError,
    ) as e:
        row["error"] = type(e).__name__
    note.write_text(json.dumps(row, sort_keys=True, indent=2) + "\n")
    print(
        name,
        kind,
        row["status"],
        row["usable"],
        row.get("bytes"),
        row.get("dates"),
        flush=True,
    )
    return row


def fetch():
    assert not Path("flights.json").exists()
    control = read("tiles.json")
    assert control["lock"] == frozen("air") and control["maximum_bytes"] == BOUNDS
    assert sorted(control["views"]) == sorted(PANELS)
    manifest = {"lock": frozen("request"), "files": {}}
    for name in PANELS:
        info = control["views"][name]
        for kind in ("index", "tile"):
            row = request(name, kind, info[kind])
            manifest["files"][name + "_" + kind] = row
            sleep(1.6)
    save("flights", manifest)


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in ("plan", "fetch")
    (fetch if sys.argv[1] == "fetch" else plan)()
