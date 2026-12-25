"""Archive independent NOAA and USGS inputs without changing earlier snapshots."""

import json
import os
import subprocess
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATA = Path(os.environ["FDMR_EVIDENCE_ROOT"]) / "third"
NOAA = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
USGS = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
DATES = ("20240106", "20250405", "20250705", "20250905")
SITES = ("9444900", "9447130", "9446484", "9445958")
RIVERS = ("01358000", "01389500", "01391500", "01378500", "01403060", "01302020")
STORMS = {
    "sandy": ("20121026", "20121102"),
    "jan": ("20240107", "20240117"),
    "dec": ("20221219", "20221227"),
}


def download(job):
    key, base, query = job
    file = DATA / (key + ".json")
    if file.exists():
        return
    url = base + "?" + urllib.parse.urlencode(query)
    p = subprocess.run(
        ["curl", "-sSfL", "--retry", "1", "--max-time", "42", url],
        capture_output=True,
        check=False,
    )
    if p.returncode:
        print(key, p.stderr.decode()[-110:], flush=True)
        return
    d = json.loads(p.stdout)
    if not any(d.get(k) for k in ("data", "features", "predictions", "datums")):
        print(key, str(d)[:110], flush=True)
        return
    if any(x["rel"] == "next" for x in d.get("links", [])):
        raise ValueError(key + " paginated")
    file.write_bytes(p.stdout)


def noaa(s, a, b, product, datum):
    return NOAA, dict(
        product=product,
        station=s,
        begin_date=a,
        end_date=b,
        time_zone="gmt",
        units="metric",
        application="Sturgeon",
        format="json",
        **({"datum": datum} if datum else {}),
    )


def usgs(s, group="continuous", **params):
    return USGS + group + "/items", dict(
        monitoring_location_id="USGS-" + s, f="json", limit=10000, **params
    )


def iso(d):
    return d[:4] + "-" + d[4:6] + "-" + d[6:]


def jobs():
    for s in ("07381590", "07381600"):
        yield "gauge" + s, *usgs(s, "field-measurements")
    for s in ("07374000", "07374525", "07381490", "07381590", "07381600"):
        yield (
            "early" + s,
            *usgs(
                s,
                time="2026-11-23T00:00:00Z/2026-12-11T00:00:00Z",
                parameter_code="00060",
            ),
        )
    for s in ("8760922", "8761724", "8761927", "8764227", "8761305"):
        yield "msl" + s, *noaa(s, "20261123", "20261211", "water_level", "MSL")
    for s in ("01407600", "01407770"):
        yield "sandy" + s, *usgs(s, time="2012-10-26T00:00:00Z/2012-11-02T00:00:00Z")
    for s in ("9414290", "9415144", "9444900", "9445958", "8531680"):
        yield (
            s + "_datums",
            f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{s}/datums.json",
            {"units": "metric"},
        )
    for s in ("01406710", "01407081"):
        for group in ("time-series-metadata", "peaks"):
            yield group + s, *usgs(s, group)
    for name, (a, b) in STORMS.items():
        for s in ("01406710", "01407081", *RIVERS):
            yield (
                name + s,
                *usgs(
                    s,
                    time=iso(a) + "T00:00:00Z/" + iso(b) + "T00:00:00Z",
                    **({"parameter_code": "00060"} if s in RIVERS else {}),
                ),
            )
        for s in ("8531680", "8516945", "8530973"):
            wind = s == "8530973"
            yield (
                name + s,
                *noaa(
                    s, a, b, "wind" if wind else "water_level", None if wind else "NAVD"
                ),
            )
    for a in DATES:
        for s in SITES:
            for p in ("water_level", "predictions"):
                yield (
                    a + s + p,
                    *noaa(
                        s,
                        a,
                        str(int(a) + 15),
                        p,
                        "MSL" if s in ("9444900", "9445958") else "NAVD",
                    ),
                )


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(download, jobs()))
