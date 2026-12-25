"""Archive public station series. Never update earlier snapshots."""

import json
import os
import subprocess
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from fdmr_adapters import rws

DATA = Path(os.environ["FDMR_EVIDENCE_ROOT"]) / "fourth"
BAY = {
    "flood": ("2024-01-28", "2024-02-15"),
    "autumn": ("2026-11-19", "2026-12-07"),
    "spring": ("2025-04-01", "2025-04-19"),
}
NL = {
    "oct": "2022-10-01",
    "pia": "2023-12-15",
    "autumn": "2026-11-24",
    "dry": "2022-07-24",
}
BASE = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"


def usgs(s, kind, **q):
    return (
        BASE
        + kind
        + "/items?"
        + urllib.parse.urlencode(
            dict(monitoring_location_id="USGS-" + s, f="json", limit=10000, **q)
        )
    )


def rws_query(site, parameter, a, b):
    meta = rws.QUANTITIES[parameter][0]
    return rws.BASE + "/ONLINEWAARNEMINGENSERVICES/OphalenWaarnemingen", {
        "Locatie": {"Code": site},
        "AquoPlusWaarnemingMetadata": {"AquoMetadata": dict(meta, ProcesType="meting")},
        "Periode": {"Begindatumtijd": rws.stamp(a), "Einddatumtijd": rws.stamp(b)},
    }


def jobs():
    for s in ("11455820", "11455780", "11455750", "11185185"):
        yield "meta" + s, usgs(s, "time-series-metadata", parameter_code="00095"), None
    for key, (a, b) in BAY.items():
        for s in ("11455820", "11455780", "11455750", "11185185"):
            yield (
                key + s,
                usgs(
                    s,
                    "continuous",
                    parameter_code="00095",
                    time=a + "T00:00:00Z/" + b + "T00:00:00Z",
                ),
                None,
            )
        for s in ("9415144", "9414290", "9415102"):
            for p in ("water_level", "predictions"):
                yield (
                    key + s + p,
                    URL
                    + "?"
                    + urllib.parse.urlencode(
                        {
                            "product": p,
                            "begin_date": a.replace("-", ""),
                            "end_date": b.replace("-", ""),
                            "station": s,
                            "units": "metric",
                            "time_zone": "gmt",
                            "application": "Sturgeon",
                            "datum": "NAVD",
                            "format": "json",
                        }
                    ),
                    None,
                )
    for key, a in NL.items():
        t = (
            int(datetime.fromisoformat(a).replace(tzinfo=timezone.utc).timestamp())
            - 3600
        )
        for site in (
            "spijkenisse.oudemaas",
            "spijkenisse.oudemaas.brug",
            "maassluis",
            "vlaardingen",
            "krimpenaandelek.lek",
            "rotterdam.brienenoordbrug",
            "goidschalxoord",
        ):
            if key != "dry" and site == "krimpenaandelek.lek":
                continue
            yield key + site, *rws_query(site, "water_level", t, t + 864000)
    for s in (
        "8516945",
        "8518750",
        "8531680",
        "8530973",
        "8534720",
        "8510560",
        "8517137",
        "8534720",
    ):
        for p in (
            ["water_level", "predictions"]
            if s == "8517137"
            else ["air_pressure", "wind"]
        ):
            yield (
                "sandy" + s + p,
                URL
                + "?"
                + urllib.parse.urlencode(
                    {
                        "product": p,
                        "begin_date": "20121026",
                        "end_date": "20121102",
                        "station": s,
                        "units": "metric",
                        "time_zone": "gmt",
                        "application": "Sturgeon",
                        "datum": "NAVD",
                        "format": "json",
                    }
                ),
                None,
            )


def download(job):
    k, url, post = job
    path = DATA / (k + ".json")
    if path.exists():
        return
    r = subprocess.run(
        ["curl", "-fsSL", "--retry", "1", "--max-time", "42", url]
        + (
            ["-H", "Content-Type: application/json", "--data-binary", "@-"]
            if post
            else []
        ),
        input=json.dumps(post).encode(),
        capture_output=True,
        check=False,
    )
    try:
        d = json.loads(r.stdout)
        if not any(
            d.get(k) for k in ("data", "features", "predictions", "WaarnemingenLijst")
        ):
            raise ValueError(str(d)[:60])
        if any(x["rel"] == "next" for x in d.get("links", [])):
            raise ValueError("paged")
        path.write_bytes(r.stdout)
        print(k, len(r.stdout), flush=True)
    except ValueError as e:
        print(k, "unavailable", str(e)[:80], r.stderr[:100], flush=True)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(download, jobs()))
