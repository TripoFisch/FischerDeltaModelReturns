"""Resolve the archived SFBOFS cycle and station layout before seeing any targets."""

import datetime as dt
import json
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

import h5py

from collect_strait import AWS, RAW, forecast, sha


def identify():
    day = dt.date(2024, 11, 1)
    found = []
    out = []
    while day <= dt.date(2024, 12, 15):
        prefix = f"sfbofs/netcdf/{day:%Y/%m/%d}/sfbofs.t09z.{day:%Y%m%d}.stations.forecast.nc"
        url = AWS + "?list-type=2&prefix=" + prefix
        b = urlopen(url, timeout=16).read(100000)
        a = ElementTree.fromstring(b)
        keys = [x.text for x in a.findall(".//{*}Key")]
        eligible = prefix in keys
        ymd = f"{day:%Y%m%d}"
        item = {"url": url, "sha256": sha(b), "eligible": eligible, "day": ymd}
        if eligible:
            found.append(ymd)
            item["last_modified"] = a.find(".//{*}LastModified").text
        out.append(item)
        day += dt.timedelta(days=1)
    Path("cycles.json").write_text(json.dumps(out, indent=2) + "\n")
    print(len(out), len(found), found[:2])
    if found:
        forecast(found[0])
        with h5py.File(RAW / f"forecast-{found[0]}.nc") as f:
            print(
                {
                    n: x.shape
                    for n, x in f.items()
                    if n
                    in (
                        "time",
                        "zeta",
                        "u",
                        "v",
                        "name_station",
                        "lat",
                        "lon",
                        "siglay",
                    )
                }
            )
            print(f["time"].attrs.get("units"))
            print([x.tobytes().strip()[:20] for x in f["name_station"][:]][:70])


if __name__ == "__main__":
    identify()
