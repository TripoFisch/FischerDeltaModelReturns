"""Immutable public NOAA requests. No connection to a forecast runner or Delta data."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import time
from calendar import monthrange
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

RAW = Path(os.environ["ST"]) / "raw"
META = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/"
GET = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
AWS = "https://noaa-nos-ofs-pds.s3.amazonaws.com/"
LEVELS = ("9415020", "9414290", "9414750", "9414863", "9414523", "9415102", "9415144")
METERS = ("s06010", "s08010", "s09010", "s10010")
CAL = {
    "fit": ("20220101", "20221228"),
    "develop": ("20230201", "20231031"),
    "transfer": ("20240101", "20241231"),
}
CATALOG = {
    "water": META + "stations.json?type=waterlevels",
    "curr": META + "stations.json?type=currents",
    "currpred": META + "stations.json?type=currentpredictions",
    "stations": META + "portsstation.json?ports=sf",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def get(name, url, provider="NOAA", limit=7_000_000):
    """Keep every accepted response. Save retrieval failures separately."""
    path = RAW / name
    rec = RAW / (name + ".stamp")
    if path.exists() and rec.exists():
        stamp = json.loads(rec.read_bytes())
        assert stamp["url"] == url and stamp["sha256"] == sha(path.read_bytes())
        return path.read_bytes()
    desc = {"name": name, "url": url, "provider": provider}
    if path.exists() and name in CATALOG:
        data = path.read_bytes()
        desc["retrieved"] = "2026-12-29 preliminary catalog request"
    else:
        assert not path.exists()
        for attempt in range(3):
            try:
                time.sleep(0.45 + attempt * 1.5)
                with urlopen(
                    Request(url, headers={"User-Agent": "Sturgeon 2.1.3 research"}),
                    timeout=34,
                ) as r:
                    data = r.read(limit + 1)
                    assert 0 < len(data) <= limit
                    desc.update(
                        retrieved=dt.datetime.now(dt.UTC).isoformat(),
                        modified=r.headers.get("Last-Modified"),
                    )
                if not name.endswith(".nc"):
                    json.loads(data)
                break
            except (OSError, HTTPError, URLError, ValueError) as exc:
                if getattr(exc, "code", None) == 404 or attempt == 2:
                    print("unavailable", name, str(exc), flush=True)
                    desc.update(failure=str(exc))
                    (RAW / (name + ".unavailable")).write_text(json.dumps(desc))
                    return None
        path.write_bytes(data)
    desc.update(bytes=len(data), sha256=sha(data))
    rec.write_text(json.dumps(desc))
    if not name.endswith(".nc") and "error" in json.loads(data):
        print(name, json.loads(data)["error"], flush=True)
    return data


def safe(a, b):
    assert a <= b and any(x <= a[:8] and b[:8] <= y for x, y in CAL.values())


def coops(station, product, a, b, **args):
    safe(a, b)
    return GET + urlencode(
        dict(
            application="Sturgeon_research",
            station=station,
            product=product,
            begin_date=a,
            end_date=b,
            format="json",
            time_zone="gmt",
            units="metric",
            **args,
        )
    )


def catalog():
    for name, url in CATALOG.items():
        get(name, url)
    for s in METERS:
        for key in ["bins", "deployments"]:
            get(f"{s}-{key}", f"{META}stations/{s}/{key}.json?units=metric")
    for s in LEVELS:
        get(f"{s}-datum", f"{META}stations/{s}/datums.json?units=metric")


def water(sample):
    a, b = CAL[sample]
    for s in LEVELS:
        for p, kwargs in [("hourly_height", {}), ("predictions", {"interval": "h"})]:
            blocks = (
                [(a, b, "")]
                if sample != "transfer"
                else [(a, "20240630", "-1"), ("20240701", b, "-2")]
            )
            for start, end, suffix in blocks:
                get(
                    f"{s}-{sample}-{p}{suffix}",
                    coops(s, p, start, end, datum="MLLW", **kwargs),
                )


def currents(sample, bin_no=4):
    # Cover one deployment per meter. No reference currents indexed by location alone.
    if sample == "fit":
        return
    for m in range(8, 11) if sample == "develop" else range(4, 13):
        yr = 2023 if sample == "develop" else 2024
        ym = f"{yr}{m:02}"
        a, b = ym + "01", ym + str(monthrange(yr, m)[1])
        for s in METERS:
            if s == "s06010" and bin_no != 4:
                continue
            key = s + "-" + ym + ("" if bin_no == 4 else "-b2")
            options = {} if s == "s06010" else {"bin": bin_no}
            data = get(key, coops(s, "currents", a, b, **options))
            if data is None:
                continue
            rows = json.loads(data).get("data", [])
            if not rows:
                continue
            # Query the native offset using the first instrument stamp. The server
            # fixes the prediction minute from begin_date, so no time shift or
            # interpolation is needed. Preserve other minutes as unsupported.
            minute = f"{int(rows[0]['t'][-2:]) % 6:02d}"
            get(
                key + "-pred-" + minute,
                coops(
                    s,
                    "currents_predictions",
                    a + " 00:" + minute,
                    b + " 23:59",
                    interval=60,
                    vel_type="speed_dir",
                    bin=16 if s == "s06010" else bin_no,
                ),
            )


def forecast(ymd):
    safe(ymd, ymd)
    day = dt.datetime.strptime(ymd, "%Y%m%d")
    assert day.year == 2024
    url = AWS + f"sfbofs/netcdf/{day:%Y/%m/%d}/sfbofs.t09z.{ymd}.stations.forecast.nc"
    return get("forecast-" + ymd + ".nc", url, "NOAA SFBOFS AWS", limit=150_000_000)


def overview():
    import xml.etree.ElementTree as et

    forecast("20241001")
    for k, prefix in enumerate(["sfbofs/netcdf/2024/10/", "sfbofs/netcdf/202410/"]):
        url = AWS + "?list-type=2&prefix=" + prefix
        content = urlopen(url, timeout=12).read(1000000)
        keys = [t.text for t in et.fromstring(content).findall(".//{*}Key")]
        assert not keys
        (RAW / f"october-files-{k}.json").write_text(
            json.dumps({"url": url, "response_sha256": sha(content), "keys": keys})
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sample", choices=("baseline", "transfer", "overview"))
    args = parser.parse_args()
    if args.sample == "baseline":
        catalog()
        for phase in ("fit", "develop"):
            water(phase)
            currents(phase)
            currents(phase, 2)
    elif args.sample == "transfer":
        water("transfer")
        currents("transfer")
        currents("transfer", 2)
    else:
        overview()
