"""Inventory historic upstream sample metadata separately from measured concentrations."""

import csv
import json
import sys
import tomllib
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from grain_audit import delays, numerical, receipts, verified

REGION = Path(__file__).resolve().parents[3] / "regions/sf-bay-delta/dsm2.toml"
CODES = {
    "sac": ("usgs", "11447650", "turbidity_fnu_bgc"),
    "sjr": ("cdec", "MSD", "turbidity_ntu"),
}
FREEPORT = "USGS-11447650"
VERNALIS = "USGS-11303500"


def selection(rows):
    for row in rows:
        if (
            "2025-01-01" <= row["Activity_StartDate"] < "2026-10-01"
            and row["USGSpcode"] == "80154"
        ):
            yield row


def inventory(web):
    src = receipts()["earlier.csv"]
    if parse_qs(urlparse(src["url"]).query).get("usgsPCode") != ["80154"]:
        raise ValueError("Source parameter")
    path = verified(web / "earlier.csv", src["sha256"])
    with path.open(encoding="utf-8-sig") as f:
        return src, list(selection(csv.DictReader(f)))


def station(row):
    return (
        row["Location_Identifier"],
        row["Location_Name"],
        float(row["Location_Latitude"]),
        float(row["Location_Longitude"]),
    )


def exact(row):
    ident, name, lat, lon = station(row)
    if ident == FREEPORT:
        if name != "SACRAMENTO R A FREEPORT CA" or not (
            38.45 < lat < 38.46 and -121.51 < lon < -121.50
        ):
            raise ValueError("Conflicting source identity")
        return True
    if "MOSSDALE" in name.upper() or "FREEPORT" in name.upper():
        raise ValueError("Additional candidate requires manual reach review")
    return False


def scope(rows):
    items = [r for r in rows if exact(r)]
    meta = {
        k: Counter(r[k] for r in items)
        for k in (
            "Activity_TypeCode",
            "Activity_Media",
            "Activity_StartTimeZone",
            "SampleCollectionMethod_Name",
            "SampleCollectionMethod_EquipmentName",
            "Result_MeasureUnit",
            "Result_SampleFraction",
            "Result_MeasureStatusIdentifier",
            "ResultAnalyticalMethod_Name",
            "Activity_HydrologicCondition",
            "Activity_HydrologicEvent",
            "Activity_DepthHeightMeasureUnit",
        )
    }
    dates = sorted({r["Activity_StartDate"] for r in items})
    delay = [
        delays(r["Activity_StartDate"], r["LabInfo_AnalysisStartDate"]) for r in items
    ]
    n = [d for d in delay if d is not None]
    gauges = Counter(station(r) for r in rows)
    if len(gauges) != len({k[0] for k in gauges}):
        raise ValueError("Station metadata conflict")
    return {
        "screened": len(rows),
        "locations": len(gauges),
        "river_candidates": [
            {
                "id": key,
                "name": name,
                "latitude": lat,
                "longitude": lon,
                "records": count,
            }
            for (key, name, lat, lon), count in sorted(gauges.items())
            if "SACRAMENTO" in name or "SAN JOAQUIN" in name
        ],
        "sacramento": {
            "n": len(items),
            "locations": sorted({station(r) for r in items}),
            "days": len(dates),
            "first": dates[0] if dates else None,
            "last": dates[-1] if dates else None,
            "methods": meta,
            "analysis_delay_days": numerical(n),
            "over_90_days": sum(d > 90 for d in n),
            "analysis_date_missing": len(items) - len(n),
            "end_time_given": sum(bool(r["Activity_EndTime"]) for r in items),
        },
        "san_joaquin": {
            "mossdale": 0,
            "vernalis_excluded": sum(
                r["Location_Identifier"] == VERNALIS for r in rows
            ),
        },
    }


def audit(web):
    sediment = tomllib.loads(REGION.read_text())["sediment"]
    keys = {
        s["name"]: (s["source"], s["site"], s["parameter"])
        for s in sediment["water"]
        if s["name"] in CODES
    }
    if keys != CODES:
        raise ValueError("Source selection changed")
    src, rows = inventory(web)
    return {"source": src, "inputs": keys, **scope(rows)}


def emit(data, out):
    with out.open("x") as f:
        f.write(json.dumps(data, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    data = audit(Path(sys.argv[1]))
    emit(data, Path(sys.argv[2]))
    print(data["screened"], data["locations"], data["san_joaquin"], data["sacramento"])
