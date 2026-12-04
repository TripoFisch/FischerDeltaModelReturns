"""Freeze profile parameters and catchment forcing without computing scores."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.io import netcdf_file

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from fdmr_adapters.areas import members  # noqa: E402


def stamp(text):
    return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp())


def table(path):
    rows = json.loads(Path(path).read_bytes())["Table"]
    return [dict(zip(rows[0], row, strict=True)) for row in rows[1:]]


def profiles(directory):
    summary = json.loads((directory / "summary.json").read_bytes())
    mapping = summary["point_map_rows"]
    if Counter(int(r["point_id"]) for r in mapping) != Counter(range(summary["point_count"])):
        raise ValueError("each actual catchment point needs exactly one soil mapunit")
    counts = Counter(r["mukey"] for r in mapping)
    horizon = defaultdict(list)
    for row in table(directory / "horizons.json"):
        horizon[row["cokey"]].append(row)
    restrict = defaultdict(list)
    for row in table(directory / "restrictions.json"):
        if row["reskind"] in ("Lithic bedrock", "Paralithic bedrock", "Densic bedrock") and row["resdept_r"] not in (None, ""):
            restrict[row["cokey"]].append(float(row["resdept_r"]))
    components = table(directory / "components.json")
    sums = Counter()
    for row in components:
        sums[row["mukey"]] += float(row["comppct_r"] or 0)
    if any(abs(sums[key] - 100) > 1e-6 for key in counts):
        raise ValueError("mapunit component proportions are incomplete")
    supported, unknown = [], []
    for component in components:
        weight = counts[component["mukey"]] / summary["point_count"] * float(component["comppct_r"] or 0) / 100
        if weight <= 0:
            continue
        limit = min([100.0, *restrict[component["cokey"]]])
        pieces = []
        bottom = 0.0
        for row in sorted(horizon[component["cokey"]], key=lambda r: float(r["hzdept_r"] or 0)):
            keys = ["hzdept_r", "hzdepb_r", "ksat_l", "ksat_r", "ksat_h", "wthirdbar_r", "wfifteenbar_r", "wsatiated_r"]
            if any(row[k] in (None, "") for k in keys):
                break
            top, end = float(row["hzdept_r"]), min(limit, float(row["hzdepb_r"]))
            if top >= limit:
                break
            if abs(top - bottom) > 1e-6 or end <= top:
                break
            wp, fc, sat = (float(row[k]) / 100 for k in ("wfifteenbar_r", "wthirdbar_r", "wsatiated_r"))
            rates = [float(row[k]) * 3.6 for k in ("ksat_l", "ksat_r", "ksat_h")]
            if not (0 <= wp <= fc < sat <= 1 and 0 <= rates[0] <= rates[1] <= rates[2]):
                break
            pieces.append({"chkey": row["chkey"], "thickness_mm": (end - top) * 10,
                           "theta": [wp, fc, sat], "rates_mm_h": rates})
            bottom = end
        if not pieces:
            unknown.append({"mukey": component["mukey"], "component": component["compname"],
                            "weight": weight, "reason": "no contiguous parameterized surface soil"})
            continue
        thickness = np.array([p["thickness_mm"] for p in pieces])
        depth = float(thickness.sum())
        theta = np.average([p["theta"] for p in pieces], axis=0, weights=thickness)
        rates = np.array([p["rates_mm_h"] for p in pieces])
        effective = [0.0 if np.any(rates[:, j] == 0) else depth / float(np.sum(thickness / rates[:, j])) for j in range(3)]
        supported.append({"mukey": component["mukey"], "cokey": component["cokey"],
                          "component": component["compname"], "weight": weight, "depth_mm": depth,
                          "theta_wilting": float(theta[0]), "theta_field_capacity": float(theta[1]),
                          "theta_saturation": float(theta[2]), "k_low_mm_h": effective[0],
                          "k_representative_mm_h": effective[1], "k_high_mm_h": effective[2],
                          "profile_truncated_before_limit": bottom < limit, "horizons": pieces})
    unknown_weight = sum(p["weight"] for p in unknown)
    if abs(sum(p["weight"] for p in supported) + unknown_weight - 1) > 1e-10:
        raise ValueError("soil area weighting does not close")
    return {"profiles": supported, "unsupported": unknown, "unsupported_fraction": unknown_weight,
            "sample_points": summary["point_count"], "mapunits": summary["mapunits"],
            "units": "NRCS water fractions are volumetricpercent /100; ksat micrometres/s multiplied by3.6 givesmm/h; depthcm multiplied by10 givesmm",
            "method_note": "Equal-weight actual catchment sample points and official component percentages; profile harmonicK and depth-integrated storage. No soil-property value selected from gauge scores."}


def gridmet(path, area, variable):
    with netcdf_file(path, mmap=False) as file:
        lon, lat = np.meshgrid(file.variables["lon"][:].copy(), file.variables["lat"][:].copy())
        selected = members(lat, lon, area)
        v = file.variables[variable]
        raw = v[:].copy()
        valid = (raw != v.missing_value) & (raw != v._FillValue)
        decoded = raw.astype(float) * float(v.scale_factor) + float(v.add_offset)
        days = file.variables["day"][:].copy()
    base = int(datetime(1900, 1, 1, tzinfo=timezone.utc).timestamp())
    result = []
    for day, row, good in zip(days, decoded, valid, strict=True):
        values = row[selected]
        flags = good[selected] & np.isfinite(values) & (values >= 0)
        result.append({"start": base + round(float(day) * 86400) + 7 * 3600,
                       "end": base + round(float(day) * 86400) + 31 * 3600,
                       "mm": float(values.mean()) if flags.all() and len(values) else None,
                       "selected_cells": int(len(values)), "valid_cells": int(flags.sum())})
    return result


def hourly(rows, start, end):
    values = np.full((end - start) // 3600, np.nan)
    for row in rows:
        if row["mm"] is None or row["valid_cells"] != row["selected_cells"]:
            continue
        a, b = max(start, row.get("start", row["end"] - 86400)), min(end, row["end"])
        if a < b:
            if np.isfinite(values[(a - start) // 3600:(b - start) // 3600]).any():
                raise ValueError("overlapping weather records")
            values[(a - start) // 3600:(b - start) // 3600] = row["mm"] / ((row["end"] - row.get("start", row["end"] - 86400)) / 3600)
    return values


def prepare(source, storm_data, plan_path, output):
    if output.exists():
        raise ValueError("prepared data must be a new artifact")
    plan = json.loads(plan_path.read_bytes())
    old = json.loads(storm_data.read_bytes())
    catchment = json.loads((ROOT / "regions/sf-bay-delta/catchments.json").read_bytes())["catchments"][plan["catchment"]]
    area = {"points": catchment["points"], "radius_m": 1500.0, "nearest": True}
    pet, rain = [], []
    for year in (2025, 2026):
        pet.extend(gridmet(source / f"gridmet-pet-{year}.nc", area, "potential_evapotranspiration"))
        rain.extend(gridmet(source / f"gridmet-pr-{year}.nc", area, "precipitation_amount"))
    windows = []
    for window in old["windows"]:
        for forcing in ("stage_iv", "mrms_hourly"):
            start, end, spin = window["start"], window["end"], window["spin_start"]
            p = hourly(window["stage_iv"], spin, end)
            if forcing == "mrms_hourly":
                native = {r["valid_start"]: r["millimetres"] for r in window["mrms"]
                          if r["valid_cells"] == r["selected_cells"] and r["selected_cells"] > 0}
                p[(start - spin) // 3600:] = [native.get(t, np.nan) for t in range(start, end, 3600)]
            e = hourly(pet, spin, end)
            bad = np.flatnonzero(~np.isfinite(p) | ~np.isfinite(e))
            n = int(bad[0]) if len(bad) else len(p)
            if spin + n * 3600 <= start:
                raise ValueError("known-window initialization forcing incomplete")
            windows.append({"name": window["name"] + "_" + forcing, "classification": "previously_inspected_event",
                            "start": start, "end": spin + n * 3600, "requested_end": end, "spin_start": spin,
                            "rain_mm": p[:n].tolist(), "pet_mm": e[:n].tolist(),
                            "forcing_tail_excluded_hours": len(p) - n})
    v = plan["separate_validation"]
    start, end, spin = map(stamp, (v["start"], v["end"], v["initialization_start"]))
    p, e = hourly(rain, spin, end), hourly(pet, spin, end)
    if not np.isfinite(p).all() or not np.isfinite(e).all():
        raise ValueError("separate validation needs complete rainfall and PET initialization")
    windows.append({"name": v["name"], "classification": "separate_calendar_temporal_transfer", "start": start,
                    "end": end, "requested_end": end, "spin_start": spin, "rain_mm": p.tolist(), "pet_mm": e.tolist(),
                    "forcing_tail_excluded_hours": 0})
    usgs = json.loads((source / "usgs-january-2026.json").read_bytes())
    if any(link.get("rel") == "next" for link in usgs.get("links", [])):
        raise ValueError("USGS pagination incomplete")
    gauge = list(old["gauge_rows_cfs"])
    for feature in usgs["features"]:
        row = feature["properties"]
        if row.get("statistic_id") != "00011" or row.get("parameter_code") != "00060" or row.get("monitoring_location_id") != plan["gauge"]:
            raise ValueError("unexpected gauge series identity")
        gauge.append({"t": stamp(row["time"]), "value": row["value"], "qualifier": row.get("qualifier"),
                      "approval_status": row.get("approval_status")})
    hashes = {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source.rglob('*')
              if p.is_file() and (p.suffix in ['.nc', '.json']) and ('ssurgo' in p.parts or p.name.startswith(('gridmet-', 'usgs-january')))}
    result = {"schema": 1, "plan_sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest(), "source_sha256": hashes,
              "original_storm_data_sha256": hashlib.sha256(storm_data.read_bytes()).hexdigest(),
              "soils": profiles(source / "ssurgo"), "windows": windows, "gauge_rows_cfs": gauge,
              "nwm_rows_m3s": old["nwm_rows_m3s"], "nwm_source_vintage": old["nwm_source_vintage"],
              "limitations": ["Atmospheric demand is short-grass referenceET, not measured actual catchmentET.",
                              "Root-zone initial condition is unknown; use declared physical bounds without gauge fitting.",
                              "Unsupported rock/soil/land fraction is explicit and never renormalized into supported area.",
                              "Daily rainfall cannot resolve hourly intensity; nativeMRMS is a separate forcing case.",
                              "The default StreamCat watershed area2332.97km2 differs from actual842.9km2; its parameters were rejected."]}
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", newline="\n")
    print(json.dumps({"windows": [{k: w[k] for k in ['name','start','end','forcing_tail_excluded_hours']} for w in windows],
                      "soil_profiles": len(result['soils']['profiles']), "unsupported_fraction": result['soils']['unsupported_fraction'],
                      "plan_sha256": result['plan_sha256']}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "storm_data", "plan", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    prepare(args.source, args.storm_data, args.plan, args.output)
