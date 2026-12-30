"""Identity screen. Use location and date headers, never water observations."""

import csv
import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

import numpy as np
import profiles
import terrain

HERE = Path(__file__).resolve().parent
RRI = "375747121215401"


def dwr_record(text):
    plain = " ".join(re.sub("<[^>]*>", " ", text).split())
    # The following are manual review flags for this exact archived page.
    expected = [
        "Station ID TRN",
        "Operator USBR/DWR",
        "DATA XCHG-FLOWWEST 02/15/2006 to present",
        "DATA XCHG-DWR NCRO 12/02/2009 to present",
        "25 ( event ) ( TEMP W ) DATA XCHG-DWR NCRO 02/15/2006 to present",
        "221 ( event ) ( TURB WF ) DATA XCHG-DWR NCRO 12/02/2009 to present",
        "for flow transitioned to USBR on 12/09/2025",
        "WDL code: B9561600",
        "Data is telemetered via USGS equipment.",
    ]
    if any(x not in plain for x in expected):
        raise ValueError("Instrument history differs")
    return {
        "station": "TRN",
        "operator": "USBR/DWR",
        "water_quality_code": "B9561600",
        "turbidity": {
            "sensor": 221,
            "unit": "FNU",
            "listed_from": "2009-12-02",
            "provider": "DWR NCRO",
        },
        "temperature": {
            "sensor": 25,
            "unit": "degF",
            "listed_from": "2006-02-15",
            "provider": "DWR NCRO",
        },
        "discharge": {
            "sensor": 20,
            "unit": "CFS",
            "listed_from": "2006-02-15",
            "provider": "FLOWWEST",
            "USBR_transition": "2025-12-09",
        },
        "USGS_equipment_mentioned": True,
        "links_site_number": profiles.IDS["TRN"] in plain,
    }


def dist(a, b):
    return np.linalg.norm(np.array(terrain.UTM(*a)) - np.array(terrain.UTM(*b)))


def run(archive, turner):
    coords, receipts, _ = terrain.metadata(turner)
    previous = json.loads(
        (profiles.section.BASE / "delta_turner_maps_20261230/map.json").read_bytes()
    )
    for source in receipts.values():
        if source["sha256"] not in json.dumps(previous):
            raise ValueError("Not the earlier location receipt")
    web = turner / "web"
    cdec = dwr_record((web / "trn.htm").read_text())
    sites = json.loads((web / "sites.json").read_bytes())["features"]
    marks = {
        s["id"]: s
        for s in tomllib.loads((terrain.REGION / "overlays.toml").read_text())[
            "landmarks"
        ]
    }
    rri = marks["stockton"]
    meta = profiles.locations(archive)
    meta["RRI"] = {"site_id": "USGS-" + RRI, "overlay": [rri["lon"], rri["lat"]]}
    bank = json.loads((HERE / "results.json").read_bytes())["stations"]
    out = {}
    for s, info in meta.items():
        (site,) = [x for x in sites if x["properties"]["id"] == info["site_id"]]
        p = site["properties"]
        xy = site["geometry"]["coordinates"][:2]
        row = out[s] = {
            "listing": {
                k: p[k]
                for k in (
                    "id",
                    "monitoring_location_name",
                    "horizontal_positional_accuracy",
                    "original_horizontal_datum",
                    "construction_date",
                    "time_zone_abbreviation",
                    "revision_created",
                    "vertical_datum",
                )
            },
            "agency": xy,
            "overlay": info["overlay"],
            "overlay_separation_m": dist(xy, info["overlay"]),
            "installation_linked": False,
            "move_supported": False,
        }
        if s == "RRI":
            row["role"] = "Stockton landmark only"
            continue
        row["original_mask"] = bank[s]["overlay"]["mapped"]
        row["USGS_csv_separation_m"] = dist(xy, info["sample"])
        with (archive / (profiles.IDS[s] + ".csv")).open() as f:
            timestamps = Counter(x["Activity_StartDate"][:4] for x in csv.DictReader(f))
        row["sampling_metadata_counts_by_year"] = dict(sorted(timestamps.items()))
        if s == "TRN":
            row["CDEC_position"] = coords["CDEC"]
            row["CDEC_overlay_m"] = dist(info["overlay"], coords["CDEC"])
            row["history"] = cdec
            assert not cdec["links_site_number"]
        else:
            row["history"] = None
    return {"receipts": receipts, "sites": out}


if __name__ == "__main__":
    report = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for s, v in report["sites"].items():
        print(
            s,
            v["overlay_separation_m"],
            v.get("USGS_csv_separation_m"),
            v.get("sampling_metadata_counts_by_year"),
        )
