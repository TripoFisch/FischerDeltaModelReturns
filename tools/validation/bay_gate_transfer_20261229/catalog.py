"""Bounded metadata audit. Save hydraulic variables only, no raw pages."""
from html import unescape
import json
import os
import re
import tomllib
from pathlib import Path

from acquire import digest
from metadata import STATIONS


def inspect(site):
    item = site + ".html"
    body = (Path("raw") / item).read_bytes()
    assert digest(body) == json.loads(Path("inventory.json").read_text())[item]["sha256"]
    rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", body.decode(), flags=re.I | re.S)
    items, traces = [], []
    for part in rows:
        row = " ".join(unescape(re.sub(r"<[^>]+>", " ", part)).split())
        datum = re.search(r"WDL code: (B\w+)", row)
        if datum and "flow and velocity" in row:
            traces.append(datum[1])
        got = re.search(r"([A-Z, ]+) , ([A-Z/]+) (\d+) \( (daily|hourly|event) \)", row)
        support = re.search(r"(\d+/\d+/\d{4}) to (present|\d+/\d+/\d{4})", row)
        if got and support and re.search(
                r"INFLOW|OUTFLOW|PUMPING|DISCHARGE|STAGE|VELOCITY|ELEVATION|GATE|FLOW AUX", got[1]):
            items.append(dict(variable=got[1], units=got[2], sensor=int(got[3]),
                              frequency=got[4], start=support[1], end=support[2]))
    return dict(series=items, water_data_library_flow=traces)


def read_config():
    path = Path(os.environ["ROOT"]) / "regions/sf-bay-delta/dsm2.toml"
    data = tomllib.loads(path.read_text())
    fixed = [q for q in data["fixed"] if "/CHWST000/" in q["path"]]
    feeds = [{k: q[k] for k in ["site", "duration", "path"]} for q in data["live"]
             if q.get("site") in ("HRO", "TRP")]
    assert len(fixed) == len(feeds) == 2
    return dict(sha256=digest(path.read_bytes()), fixed=fixed, feeds=feeds)


if __name__ == "__main__":
    obj = {k: inspect(k) for k in STATIONS}
    for k, site in obj.items():
        print(k, site["water_data_library_flow"],
              [(x["sensor"], x["frequency"]) for x in site["series"]])
    assert all(site["series"] for site in obj.values())
    obj["dsm2"] = read_config()
    Path("catalog.json").write_text(json.dumps(obj, indent=2) + "\n")
