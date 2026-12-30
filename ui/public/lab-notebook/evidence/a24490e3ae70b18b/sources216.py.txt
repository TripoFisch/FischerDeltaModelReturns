"""Bounded public catalogue and time-window reads for the Woodland station."""

from pathlib import Path
import json
import hashlib
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from time import sleep

HERE = Path(__file__).resolve().parent
CACHE = Path(sys.argv[1])
assert CACHE.is_dir() and not CACHE.resolve().is_relative_to(HERE.parents[2])
YEARS = (2017, 2019, 2023)
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search?"
BOX = "-121.664,38.667,-121.625,38.688"
SITE = "USGS-11453000"


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def report(data, name):
    body = json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"
    path = HERE / (name + ".json")
    if path.exists():
        assert body == path.read_text()
    else:
        with path.open("x") as f:
            f.write(body)


def fetch(url, path, limit=4_500_000):
    if not path.exists():
        if "fetch" not in sys.argv:
            raise FileNotFoundError(path.name)
        assert url.startswith((API, STAC))
        with urlopen(
            Request(
                url, headers={"User-Agent": "Sturgeon educational hydrology study"}
            ),
            timeout=22,
        ) as stream:
            raw = stream.read(limit)
        assert len(raw) < limit and b"sig=" not in raw.lower()
        data = json.loads(raw)
        assert not data.get("error")
        with path.open("xb") as f:
            f.write(raw)
        sleep(0.55)
    return read(path)


def catalog(year):
    assert year in YEARS
    url = STAC + urlencode(
        dict(
            collections="landsat-c2-l2",
            bbox=BOX,
            datetime=f"{year}-01-01T08:00:00Z/{year}-05-31T23:59:59Z",
            limit=100,
        )
    )
    path = CACHE / f"catalog-{year}.json"
    data = fetch(url, path, 9_000_000)
    assert not any(link["rel"] == "next" for link in data["links"])
    rows = []
    for item in data["features"]:
        date = item["properties"]["datetime"]
        assert date[:7] >= f"{year}-01" and date[:7] <= f"{year}-05"
        if item["id"][:4] in ("LC08", "LC09"):
            rows.append(item)
    return sorted(rows, key=lambda v: v["id"]), dict(url=url, sha256=digest(path))


def site_urls():
    return {
        "site": API + "monitoring-locations/items/" + SITE + "?f=json",
        "metadata": API
        + "time-series-metadata/items?"
        + urlencode(dict(monitoring_location_id=SITE, limit=300, f="json")),
    }


if __name__ == "__main__":
    for key, url in site_urls().items():
        try:
            item = fetch(url, CACHE / (key + ".json"))
            if key == "site":
                print(item["properties"])
            else:
                print("series", len(item["features"]))
                for row in item["features"]:
                    p = row["properties"]
                    assert p["monitoring_location_id"] == SITE
                    if p["parameter_code"] in ("00065", "00060", "62614", "63160"):
                        print(
                            p["parameter_code"],
                            p.get("statistic_id"),
                            p.get("begin"),
                            p.get("end"),
                            p.get("unit_of_measure"),
                        )
        except (OSError, ValueError, AssertionError) as e:
            print(key, type(e).__name__, getattr(e, "code", None))
    for yr in YEARS:
        try:
            items, src = catalog(yr)
            print(
                yr,
                len(items),
                [(i["id"][10:16], i["properties"]["datetime"][:10]) for i in items[:3]],
            )
        except (OSError, ValueError, AssertionError) as e:
            print(yr, type(e).__name__, getattr(e, "code", None))
