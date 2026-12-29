"""Acquire selected operational archives, private raw-file cache."""

import json
import sys
import time
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime

import requests
from fdmr_adapters.gefs import apcp_range, source_url

from supply import CACHE, cnrfc, fetch, save, usgs

STATIONS = {
    "KWK": "11370500",
    "Clear": "11372000",
    "Cow": "11374000",
    "Cottonwood": "11376000",
    "Battle": "11376550",
    "BND": "11377100",
}
IDS = {"Cow": "CWCC1", "Cottonwood": "CWAC1", "Battle": "COTC1", "BND": "BDBC1"}
DATES = {
    "dev": ["202411" + str(day) for day in (11, 14, 16, 18, 19, 20, 22, 25)],
    "check": [
        "2023" + d
        for d in ("0103", "0110", "0117", "0124", "0131", "0207", "0214", "0221")
    ],
}
DATES["extra"] = ["2024" + d[4:] for d in DATES["check"]]
WET = {"dev": [0, 3, 6], "check": [0, 1, 7], "extra": [0, 1, 7]}


def iso(day):
    return datetime.strptime(day, "%Y%m%d").replace(hour=12, tzinfo=UTC)


def published(item):
    return int(parsedate_to_datetime(item["source_modified"]).timestamp())


def rain_dates(group):
    return [DATES[group][i] for i in WET[group]]


def rain(group):
    receipts = {}
    for day in rain_dates(group):
        issue = int(iso(day).timestamp())
        hourly = {}
        for lead in range(6, 361, 6):
            prefix = f"{day}-{lead}"
            url = source_url(issue, "c00", lead)
            for n in range(3):
                try:
                    idx = fetch(url + ".idx", prefix + ".idx", 256000)
                    hourly[lead] = {"index": idx}
                    if idx["status"] != 200:
                        break
                    a, b, name = apcp_range((CACHE / (prefix + ".idx")).read_bytes())
                    assert (
                        f":d={day}12:APCP:surface:{lead - 6}-{lead} hour acc fcst:ENS=low-res ctl"
                        in name
                    )
                    rec = fetch(url, prefix + ".grib", b - a, [a, b])
                    hourly[lead].update(field=rec, span=[a, b], entry=name)
                    break
                except (requests.RequestException, OSError):
                    if n == 2:
                        raise
                    time.sleep(6)
            if hourly[lead].get("field", {}).get("status") != 206:
                print(day, lead, "no archive")
                break
        receipts[day] = hourly
        print(day, "partial days", len(hourly), flush=True)
    save("weather-" + group + ".json", receipts)


def water(group):
    receipts = {}
    for day in DATES[group]:
        for kind in ("csv_export", "hefs_csv_hourly"):
            key = day + ("-det" if kind == "csv_export" else "-hefs")
            info = cnrfc(day, kind)
            receipts[key] = info
            if info["status"] == 200 and not set(IDS.values()).issubset(info["points"]):
                info["missing_ids"] = sorted(set(IDS.values()) - info["points"].keys())
            print(
                key,
                info["status"],
                info.get("source_modified"),
                info.get("time"),
                flush=True,
            )
    save("cnrfc-" + group + ".json", receipts)


def gauges(group):
    receipts = {}
    if group == "fit":
        start, end = "2018-01-01", "2022-12-31"
    else:
        d0, d1 = iso(DATES[group][0]), iso(DATES[group][-1])
        start, end = (
            (d0 - timedelta(days=39)).date().isoformat(),
            (d1 + timedelta(days=14)).date().isoformat(),
        )
    for name, site in STATIONS.items():
        item, path = usgs(site, start, end)
        receipts[name] = item
        records = json.loads(path.read_bytes())["features"]
        assert 0 < len(records) < 5000
        for row in records:
            p = row["properties"]
            assert (
                p["monitoring_location_id"] == "USGS-" + site
                and p["parameter_code"] == "00060"
                and p["statistic_id"] == "00003"
                and p["unit_of_measure"] == "ft^3/s"
            )
        print(group, name, len(records), flush=True)
    save("observations-" + group + ".json", receipts)


def raw(group):
    receipts = {}
    for day in DATES[group]:
        date = iso(day).date().isoformat()
        for name, site in STATIONS.items():
            item, path = usgs(
                site, date + "T07:00:00Z", date + "T10:00:00Z", "continuous"
            )
            receipts[day + "-" + name] = item
            assert len(json.loads(path.read_bytes())["features"]) < 5000
        print("raw", day, flush=True)
    save("last-" + group + ".json", receipts)


if __name__ == "__main__":
    func, group = sys.argv[1:]
    assert group in DATES or func == "gauges" and group == "fit"
    {"rain": rain, "water": water, "gauges": gauges, "raw": raw}[func](group)
