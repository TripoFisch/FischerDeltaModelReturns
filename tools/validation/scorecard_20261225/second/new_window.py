"""Additional October 2026 validation window for Puget and New York."""

import json
import os
import subprocess
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(os.environ["FDMR_EVIDENCE_ROOT"]) / "second"
NOAA = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
USGS = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items"


def download(spec):
    key, url, params = spec
    out = ROOT / (key + ".json")
    if out.exists():
        return
    cmd = [
        "curl",
        "-sSfL",
        "--max-time",
        "45",
        "--retry",
        "1",
        url + "?" + urllib.parse.urlencode(params),
    ]
    p = subprocess.run(cmd, capture_output=True, check=False)
    if p.returncode:
        # Retry with the same query fields in conventional product-first order.
        first = dict(
            product=params.get("product"),
            **{k: v for k, v in params.items() if k != "product"},
        )
        if url == NOAA:
            cmd[-1] = url + "?" + urllib.parse.urlencode(first)
            p = subprocess.run(cmd, capture_output=True, check=False)
    if p.returncode:
        print(key, p.stderr.decode()[-90:], flush=True)
        return
    d = p.stdout
    raw = json.loads(d)
    if not any(raw.get(k) for k in ("data", "features", "predictions")):
        print(key, str(raw)[:115], flush=True)
        return
    out.write_bytes(d)


def jobs():
    for first, last in [
        ("20261007", "20261025"),
        ("20261121", "20261209"),
        ("20261208", "20261225"),
    ]:
        for sid in ("9444900", "9449880", "9447130", "9446484", "9445958"):
            if first == "20261007" and sid in ("9447130", "9446484", "9445958"):
                continue
            datum = "MSL" if sid in ("9445958", "9444900", "9449880") else "NAVD"
            key = sid + "_tide" + ("_" + first if first != "20261007" else "")
            yield (
                key,
                NOAA,
                {
                    "product": "predictions",
                    "begin_date": first,
                    "end_date": last,
                    "station": sid,
                    "datum": datum,
                    "units": "metric",
                    "time_zone": "gmt",
                    "format": "json",
                    "application": "Sturgeon",
                },
            )
    for product in ("water_level", "predictions"):
        yield (
            "golden_gate_" + product,
            NOAA,
            {
                "product": product,
                "begin_date": "20240128",
                "end_date": "20240215",
                "station": "9414290",
                "datum": "MSL",
                "units": "metric",
                "time_zone": "gmt",
                "format": "json",
                "application": "Sturgeon",
            },
        )
    for sid in ("8518750", "8530973", "8519483"):
        if sid != "8518750":
            yield (
                "jan_wind_" + sid,
                NOAA,
                {
                    "product": "wind",
                    "begin_date": "20240107",
                    "end_date": "20240117",
                    "station": sid,
                    "units": "metric",
                    "time_zone": "gmt",
                    "format": "json",
                    "application": "Sturgeon",
                },
            )
        yield (
            "sandy_wind_" + sid,
            NOAA,
            {
                "product": "wind",
                "begin_date": "20121026",
                "end_date": "20121102",
                "station": sid,
                "units": "metric",
                "time_zone": "gmt",
                "format": "json",
                "application": "Sturgeon",
            },
        )
    for sid in [
        "12200500",
        "12167000",
        "12150800",
        "12113000",
        "12119000",
        "12101500",
        "12089500",
        "12061500",
        "01358000",
        "01389500",
        "01391500",
        "01378500",
        "01403060",
        "01302020",
    ]:
        yield (
            sid,
            USGS,
            {
                "f": "json",
                "monitoring_location_id": "USGS-" + sid,
                "parameter_code": "00060",
                "limit": 10000,
                "time": "2026-10-07T00:00:00Z/2026-10-26T00:00:00Z",
            },
        )
    for sid in [
        "9444900",
        "9449880",
        "9447130",
        "9446484",
        "9445958",
        "9446807",
        "8531680",
        "8516945",
        "n06010",
        "n07010",
    ]:
        opts = {
            "begin_date": "20261007",
            "end_date": "20261025",
            "station": sid,
            "units": "metric",
            "time_zone": "gmt",
            "format": "json",
            "application": "Sturgeon",
        }
        if sid.startswith("n"):
            yield (
                sid,
                NOAA,
                dict(opts, product="currents", bin=4 if sid == "n06010" else 2),
            )
        else:
            opts["datum"] = (
                "MSL" if sid in ("9445958", "9444900", "9449880") else "NAVD"
            )
            yield sid, NOAA, dict(opts, product="water_level")
            if sid in ("9447130", "9446484", "9445958"):
                yield sid + "_tide", NOAA, dict(opts, product="predictions")


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(download, jobs()))
