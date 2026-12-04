"""Freeze Stage IV area means and the existing raw USGS verification record."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_adapters import http, nws_precip
from fdmr_adapters.areas import members


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stamp(value):
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def prepare(areas_path, old_stage, new_stage, usgs_path, plan_path, output):
    if output.exists():
        raise ValueError("prepared output must be new")
    plan = json.loads(plan_path.read_bytes())
    areas = json.loads(areas_path.read_bytes())
    origin = stamp(plan["origin_utc"])
    start, end = origin - plan["spin_up_hours"] * 3600, origin + plan["hours"] * 3600
    # Every native noon-to-noon day intersecting initialization or scoring.
    first_end = ((start - 43200) // 86400 + 1) * 86400 + 43200
    last_end = ((end - 1 - 43200) // 86400 + 1) * 86400 + 43200
    new_stage.mkdir(parents=True, exist_ok=True)
    daily, sources, masks, grid_hash = [], {}, None, None
    for t in range(first_end, last_end + 1, 86400):
        date = datetime.fromtimestamp(t, timezone.utc)
        name = date.strftime("nws_precip_1day_%Y%m%d_conus.nc")
        old, fresh = old_stage / name, new_stage / name
        path = old if old.exists() else fresh
        url = nws_precip.URL.format(y=date.year, m=date.month, d=date.day)
        if not path.exists():
            headers = {}
            data = http.request(url, reply_headers=headers, timeout=60, retries=1, max_wait_s=3)
            fresh.write_bytes(data)
            (new_stage / (name + ".receipt.json")).write_text(json.dumps({
                "url": url, "sha256": sha(data), "fetched_at": datetime.now(timezone.utc).isoformat(),
                "last_modified": headers.get("last-modified")}, indent=2))
        raw = path.read_bytes()
        grid = nws_precip.read(raw)
        current_hash = sha(grid["x"].tobytes() + grid["y"].tobytes())
        if masks is None:
            xx, yy = np.meshgrid(grid["x"], grid["y"])
            lon, lat = nws_precip.lonlat(xx, yy)
            masks = {area["site"]: members(lat, lon, area) for area in areas}
            grid_hash = current_hash
        elif current_hash != grid_hash:
            raise ValueError("Stage IV grid changed during the frozen comparison")
        values = {}
        for site, mask in masks.items():
            cells = grid["observation"][mask]
            valid = np.isfinite(cells) & (cells >= 0)
            if not len(cells) or not valid.all():
                raise ValueError(f"incomplete Stage IV area support: {name} {site}")
            values[site] = {"mm": float(cells.mean()) * nws_precip.INCH_MM,
                            "selected_cells": int(len(cells)), "valid_cells": int(valid.sum())}
        sources[name] = {"path": str(path), "url": url, "sha256": sha(raw)}
        daily.append({"end": t, "areas": values})
    raw_usgs = usgs_path.read_bytes()
    expected = "5d861431c881575319690dc111ab359620eebd1c256d01855f5879feaf4c5ce7"
    if sha(raw_usgs) != expected:
        raise ValueError("USGS bytes differ from the fixed pre-existing observation archive")
    source = json.loads(raw_usgs)
    if any(link.get("rel") == "next" for link in source.get("links", [])):
        raise ValueError("USGS response is paginated/incomplete")
    gauge = []
    for feature in source["features"]:
        p = feature["properties"]
        if (p["monitoring_location_id"], p["parameter_code"], p["statistic_id"], p["unit_of_measure"]) != (
                "USGS-11329500", "00060", "00011", "ft^3/s"):
            raise ValueError("unexpected USGS gauge identity or units")
        gauge.append({"t": stamp(p["time"]), "value": p["value"], "qualifier": p.get("qualifier"),
                      "approval_status": p.get("approval_status")})
    result = {"schema": 1, "plan_sha256": sha(plan_path.read_bytes()), "areas": areas,
              "areas_sha256": sha(areas_path.read_bytes()), "stage_iv": daily, "stage_iv_sources": sources,
              "gauge_rows_cfs": gauge, "usgs_sha256": expected,
              "prepared_at": datetime.now(timezone.utc).isoformat(),
              "observations_availability": "downloaded/revised observations are verification and common initialization, not an authentic input archive held at the forecast origin"}
    output.write_text(json.dumps(result, indent=2, allow_nan=False))
    return {"output": str(output), "sha256": sha(output.read_bytes()), "stage_iv_days": len(daily), "gauge_rows": len(gauge)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("areas", "old-stage", "new-stage", "usgs", "plan", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.areas, args.old_stage, args.new_stage, args.usgs, args.plan, args.output)))
