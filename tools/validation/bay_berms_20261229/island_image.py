"""Bounded USDA / CDFW 2022 image of the disputed passage, private archive."""

import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from time import sleep
from urllib.parse import urlencode

import requests

from read_gate_plot import lock, write
from read_gate_plot import sha as digest

BASE = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer"
CATALOG = "https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed"
CREDIT = "USDA National Agriculture Imagery Program 2022, distributed by the California Department of Fish and Wildlife. CC BY."

DATA = Path(os.environ["ST"]) / "lab"
GRID = 32610
PANELS = {"island"}
BOUNDS = {"tile": 16000000, "index": 256000}
NAME = "island"
assert DATA.parent.name == "berms" and Path.cwd().name == "bay_berms_20261229"


def view():
    limits = [596300 - 2400, 4213300 - 2400, 596300 + 2400, 4213300 + 2400]
    box = ",".join(map(str, limits))
    params = {
        "bbox": box,
        "bboxSR": GRID,
        "imageSR": GRID,
        "size": "1600,1600",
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

    return {
        "bounds": limits,
        "index": BASE + "/query?" + urlencode(match),
        "tile": BASE + "/exportImage?" + urlencode(params),
    }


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


def main():
    assert not Path("flight.json").exists()
    spec = view()
    identity = lock("flight")
    record = {
        "identity": identity,
        "catalogue": CATALOG,
        "credit": CREDIT,
        "epsg": GRID,
        "sampling_m": 3,
        "bounds": spec["bounds"],
        "files": {},
    }
    for key in ("index", "tile"):
        if record["files"]:
            sleep(4)
        row = request(NAME, key, spec[key])
        record["files"][key] = row
        if not row["usable"]:
            break
    write("flight", record)


if __name__ == "__main__":
    main()
