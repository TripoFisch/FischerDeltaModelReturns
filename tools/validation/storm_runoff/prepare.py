"""Prepare immutable compact inputs from the existing archived rain ablations.

No provider requests or database changes. Stage IV grids are decoded again;
MRMS means are retained from the prior decoder with their native bytes checked.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
import tomllib

import numpy as np

from fdmr_adapters import nws_precip
from fdmr_adapters.areas import members

HOUR = 3600
DAY = 24 * HOUR


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp(value):
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def prepare(region, archives, usgs, nwm, plan_path, output):
    if output.exists():
        raise ValueError("output must be new")
    plan = tomllib.loads(plan_path.read_text())
    built_path = region / "catchments.json"
    c = json.loads(built_path.read_text())["catchments"][plan["catchment"]]
    assert (c["area_km2"], c["cn"]["average"], c["lag_h"]) == (
        plan["area_km2"], plan["curve_number"], plan["lag_hours"])
    raw = json.loads(usgs.read_text())
    if any(link.get("rel") == "next" for link in raw.get("links", [])):
        raise ValueError("USGS response is not complete")
    records = []
    for f in raw["features"]:
        p = f["properties"]
        if (p["monitoring_location_id"], p["parameter_code"], p["statistic_id"], p["unit_of_measure"]) != (
                "USGS-" + plan["usgs_site"], "00060", "00011", "ft^3/s"):
            raise ValueError("unexpected gauge identity, statistic or units")
        records.append({"t": stamp(p["time"]), "value": p["value"],
                        "qualifier": p.get("qualifier"), "approval_status": p.get("approval_status")})
    nwm_data = json.loads(nwm.read_text())
    nwm_rows = []
    for series in nwm_data["series"]:
        if (series["source"], series["site"], series["parameter"]) == (
                "nwm", str(c["outlet_comid"]), "discharge"):
            if series["unit"] != "m3/s":
                raise ValueError("unexpected NWM units")
            nwm_rows.extend(series["rows"])
    sources = {str(p): sha(p) for p in (built_path, usgs, nwm, plan_path)}
    area = {"points": c["points"], "radius_m": 1500.0, "nearest": True}
    mask = None
    windows = []
    for spec in plan["windows"]:
        original_path = archives / spec["source_report"]
        report = json.loads(original_path.read_text())
        sources[str(original_path)] = sha(original_path)
        if report["usgs_archive_sha256"] != sha(usgs):
            raise ValueError("gauge archive differs from original rain experiment")
        start, end = stamp(spec["start"]), stamp(spec["end"])
        assert (report["start"], report["end"]) == (start, end)
        spin_start = start - plan["spinup_days"] * DAY
        daily = []
        for t in range(spin_start + DAY, end + 1, DAY):
            name = datetime.fromtimestamp(t, timezone.utc).strftime("nws_precip_1day_%Y%m%d_conus.nc")
            path = archives / "stage-iv" / name
            digest = sha(path)
            assert report["stage_iv"][name]["sha256"] == digest
            sources[str(path)] = digest
            grid = nws_precip.read(path.read_bytes())
            if mask is None:
                xx, yy = np.meshgrid(grid["x"], grid["y"])
                lon, lat = nws_precip.lonlat(xx, yy)
                mask = members(lat, lon, area)
            values = grid["observation"][mask]
            finite = values[np.isfinite(values)]
            if not values.size or finite.size / values.size < plan["minimum_rain_cell_coverage"]:
                raise ValueError("insufficient Stage IV area coverage")
            daily.append({"end": t, "mm": float(finite.mean()) * nws_precip.INCH_MM,
                          "valid_cells": int(finite.size), "selected_cells": int(values.size)})
        mrms = []
        for item in report["mrms"]:
            path = archives / "mrms" / (item["sha256"] + ".grib2.gz")
            if sha(path) != item["sha256"]:
                raise ValueError("changed MRMS native bytes")
            if item["valid_cells"] / item["selected_cells"] < plan["minimum_rain_cell_coverage"]:
                raise ValueError("insufficient MRMS area coverage")
            if not math.isfinite(item["millimetres"]) or item["millimetres"] < 0:
                raise ValueError("missing MRMS amount")
            sources[str(path)] = item["sha256"]
            mrms.append(item)
        if [r["valid_end"] for r in mrms] != list(range(start + HOUR, end + 1, HOUR)):
            raise ValueError("MRMS does not cover exact native hours")
        windows.append({"name": spec["name"], "start": start, "end": end,
                        "spin_start": spin_start, "stage_iv": daily, "mrms": mrms})
    result = {"schema": 1, "plan_sha256": sha(plan_path), "catchment": c,
              "usgs_site": plan["usgs_site"], "gauge_rows_cfs": records,
              "nwm_rows_m3s": nwm_rows, "nwm_source_vintage": nwm_data["source_vintage"],
              "nwm_parent_sha256": nwm_data.get("parent_sha256"),
              "windows": windows, "source_sha256": sources,
              "precipitation_decoder_sha256": sha(nws_precip.__file__),
              "preparation_limitations": [
                  "MRMS areal means are the archived decoder results; native GRIB hashes were verified.",
                  "Latest-revision provisional observations and NWM analysis, not issued forecast inputs.",
                  "Raw USGS estimated qualifiers are retained for strict masking during scoring."]}
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "archives", "usgs", "nwm", "plan", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    value = prepare(args.region, args.archives, args.usgs, args.nwm, args.plan, args.output)
    print(json.dumps({"output": str(args.output), "sha256": sha(args.output),
                      "gauge_rows": len(value["gauge_rows_cfs"]), "nwm_rows": len(value["nwm_rows_m3s"])}))
