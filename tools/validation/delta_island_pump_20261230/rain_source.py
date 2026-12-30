"""Fetch only station metadata and the study's historic precipitation dates."""

import csv
import math
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from inventory import HERE, digest, keep

CATALOG = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-inventory.txt"
DAILY = "https://www.ncei.noaa.gov/access/services/data/v1?"


def retrieve(file, url, bound, online):
    if not file.exists() and online:
        req = Request(
            url,
            headers={
                "User-Agent": "Sturgeon hydrologic research https://tripofisch.com/sturgeon/"
            },
        )
        with urlopen(req, timeout=28) as f:
            raw = f.read(bound)
        assert 0 < len(raw) < bound
        with file.open("xb") as out:
            out.write(raw)
    return digest(file)


def km(y, x):
    a, b = 38 + 5 / 60 + 48 / 3600, -(121 + 39 / 60 + 5 / 3600)
    d = (
        math.sin(math.radians(y - a) / 2) ** 2
        + math.cos(math.radians(a))
        * math.cos(math.radians(y))
        * math.sin(math.radians(x - b) / 2) ** 2
    )
    return 2 * 6371 * math.asin(math.sqrt(d))


def nearest(inventory):
    result = []
    with inventory.open() as src:
        for line in src:
            if not line.startswith("US") or " PRCP " not in line:
                continue
            code, y, x, _p, start, end = line.split()
            if int(start) > 1994 or int(end) < 1995:
                continue
            distance = km(float(y), float(x))
            if distance <= 40:
                result.append((distance, code))
    return sorted(result)[:3]


def fetch(folder, online=False):
    assert folder.is_dir() and not folder.resolve().is_relative_to(HERE.parents[2])
    path = folder / "inventory.txt"
    source = retrieve(path, CATALOG, 50000000, online)
    sites = {}
    for distance, code in nearest(path):
        url = DAILY + urlencode(
            {
                "dataset": "daily-summaries",
                "stations": code,
                "startDate": "1994-08-08",
                "endDate": "1995-12-19",
                "dataTypes": "PRCP",
                "format": "csv",
                "includeAttributes": "true",
                "includeStationName": "true",
                "units": "metric",
            }
        )
        dst = folder / (code + ".csv")
        h = retrieve(dst, url, 450000, online)
        data = list(csv.DictReader(dst.read_text().splitlines()))
        assert all(row["STATION"] == code for row in data)
        status = Counter(r["PRCP_ATTRIBUTES"][:3] for r in data)
        sites[code] = {
            "km": distance,
            "source": url,
            "sha256": h,
            "count": len(data),
            "status": status,
            "name": data[0]["NAME"] if data else None,
        }
    out = {"inventory": CATALOG, "metadata_sha256": source, "stations": sites}
    keep("rain-sources.json", out)
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(fetch(Path(sys.argv[1]), sys.argv[2:] == ["fetch"]))
