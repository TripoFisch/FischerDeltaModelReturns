"""Station selection and restricted daily rain retrieval with no gap filling."""

import csv
import json
import math
import sys
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from pyproj import Geod

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_island_pump_20261230"
URL = "https://www.ncei.noaa.gov/access/services/data/v1?"
START = date(1986, 3, 11)
END = date(1986, 4, 25)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sites(inventory):
    prior = json.loads((PRIOR / "rain-sources.json").read_bytes())
    assert digest(inventory) == prior["metadata_sha256"]
    earth = Geod(ellps="WGS84")
    found = []
    with inventory.open() as stream:
        for line in stream:
            if not line.startswith("US") or " PRCP " not in line:
                continue
            code, y, x, _, start, end = line.split()
            if not int(start) <= 1986 <= int(end):
                continue
            dist = earth.inv(-121.48, 38.23, float(x), float(y))[2] / 1000
            if dist <= 45:
                found.append((dist, code, float(x), float(y)))
    return sorted(found)[:5]


def download(code, path, online, native=False):
    args = {
        "dataset": "daily-summaries",
        "stations": code,
        "startDate": str(START),
        "endDate": str(END),
        "dataTypes": "PRCP",
        "format": "csv",
        "includeAttributes": "true",
        "includeStationName": "true",
    }
    if not native:
        args["units"] = "metric"
    link = URL + urlencode(args)
    if not path.exists() and online:
        req = Request(
            link,
            headers={
                "User-Agent": "Sturgeon hydrologic research https://tripofisch.com/sturgeon/"
            },
        )
        with urlopen(req, timeout=16) as resp:
            data = resp.read(200000)
        assert len(data) < 200000 and (not data or b"STATION" in data)
        with path.open("xb") as f:
            f.write(data)
    rows = list(csv.DictReader(path.read_text().splitlines()))
    seen = set()
    values = {}
    reasons = Counter()
    flags = Counter()
    for row in rows:
        assert row["STATION"] == code
        day = date.fromisoformat(row["DATE"])
        assert day not in seen and START <= day <= END
        seen.add(day)
        tags = row["PRCP_ATTRIBUTES"].split(",")
        flags[row["PRCP_ATTRIBUTES"]] += 1
        if len(tags) < 3 or not row["PRCP"]:
            reasons["missing"] += 1
            continue
        if tags[1] or tags[0] not in ("", "T"):
            reasons["flagged"] += 1
            continue
        v = float(row["PRCP"])
        assert math.isfinite(v) and v >= 0
        if tags[0] == "T":
            assert v == 0
        values[day] = v
    missing = [
        str(t)
        for k in range((END - START).days + 1)
        if (t := START + timedelta(days=k)) not in values
    ]
    return values, {
        "source": link,
        "sha256": digest(path),
        "name": rows[0]["NAME"] if rows else None,
        "reported": len(rows),
        "usable": len(values),
        "unavailable_dates": missing,
        "excluded": reasons,
        "attributes": flags,
    }


def retrieve(inventory, folder, online=False):
    assert folder.is_dir() and not folder.resolve().is_relative_to(HERE.parents[2])
    result = {
        "inventory": json.loads((PRIOR / "rain-sources.json").read_bytes())[
            "inventory"
        ],
        "inventory_sha256": digest(inventory),
        "stations": {},
    }
    data = {}
    for km, code, x, y in sites(inventory):
        values, receipt = download(code, folder / (code + ".csv"), online)
        receipt.update(km=km, lon=x, lat=y)
        result["stations"][code] = receipt
        data[code] = values
        print(
            code,
            round(km, 1),
            receipt["name"],
            len(values),
            receipt["excluded"],
            flush=True,
        )
    checked = False
    for code, values in data.items():
        if len(values) != (END - START).days + 1:
            continue
        raw, other = download(code, folder / (code + "-native.csv"), online, True)
        assert raw.keys() == values.keys() and any(v > 0 for v in raw.values())
        assert all(abs(raw[k] - 10 * v) < 1e-8 for k, v in values.items())
        result["native_crosscheck"] = {
            "code": code,
            "receipt": other,
            "matched": len(values),
        }
        checked = True
        break
    assert checked
    return result, data


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    report, records = retrieve(
        Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] == ["fetch"]
    )
    print(report["native_crosscheck"]["code"])
