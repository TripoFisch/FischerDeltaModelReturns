"""Offline fractional-cell rainfall extraction; never reads target discharge."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import h5py
import numpy as np
from clocks import stage_clock
from geometry import aggregate, checked_weights, load_basins

DAY, HOUR = 86400, 3600


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp(value):
    return int(datetime.fromisoformat(value).timestamp())


def text(value):
    return value.decode() if isinstance(value, bytes) else str(value)


def stage_row(path, end, basins, plan, cached):
    with h5py.File(path, "r") as f:
        if text(f["observation"].attrs["units"]).lower() != "inches":
            raise ValueError("unexpected precipitation units")
        clock = stage_clock(text(f.attrs["data_time"]), float(f["time"][()]), text(f["time"].attrs["units"]), end)
        actual = datetime.fromtimestamp(end, UTC)
        x, y = np.array(f["x"]), np.array(f["y"])
        projection = text(f["crs"].attrs["proj4"])
        identity = (sha_array(x), sha_array(y), projection)
        if cached is None:
            ix, weights, audit = checked_weights(basins, x, y, projection, plan)
            cached = (identity, ix, weights, audit)
        if identity != cached[0] or f["observation"].shape != (len(y), len(x)):
            raise ValueError("Stage IV grid changed")
        values = np.array(f["observation"], dtype=float).ravel()[cached[1]]
        for key in ("_FillValue", "missing_value"):
            for fill in np.ravel(f["observation"].attrs.get(key, [])):
                values[values == fill] = np.nan
        values[(values < 0) | ~np.isfinite(values)] = np.nan
        row = aggregate(values * 25.4, cached[2], plan["minimum_valid_area_fraction"])
        row.update({"end": end, "sha256": sha(path), "filename": path.name,
                    "clock": clock,
                    "url": f"https://water.noaa.gov/resources/downloads/precip/stageIV/{actual:%Y/%m/%d}/{path.name}",
                    "source_creation_time": text(f.attrs.get("creation_time", "unknown"))})
    return row, cached


def sha_array(value):
    return hashlib.sha256(np.asarray(value).tobytes()).hexdigest()


def mrms_row(directory, end, basins, plan, cached):
    import eccodes as ec
    label = datetime.fromtimestamp(end, UTC).strftime("%Y%m%d-%H%M%S")
    manifest = directory / (label + ".json")
    if not manifest.is_file():
        return {"end": end, "missing": "archive manifest absent"}, cached
    record = json.loads(manifest.read_text())
    url = (f"https://mtarchive.geol.iastate.edu/{datetime.fromtimestamp(end, UTC):%Y/%m/%d}/"
           f"mrms/ncep/MultiSensor_QPE_01H_Pass2/MultiSensor_QPE_01H_Pass2_00.00_{label}.grib2.gz")
    if record["valid_end"] != end or record["url"] != url:
        raise ValueError("MRMS archive identity mismatch")
    raw = directory / (record["sha256"] + ".grib2.gz")
    if sha(raw) != record["sha256"]:
        raise ValueError("MRMS raw digest mismatch")
    handle = ec.codes_new_from_message(gzip.decompress(raw.read_bytes()))
    try:
        get = lambda key: ec.codes_get(handle, key)
        if tuple(get(k) for k in ("discipline", "parameterCategory", "parameterNumber")) != (209, 6, 37):
            raise ValueError("wrong MRMS precipitation product")
        label_dt = datetime.strptime(f"{get('validityDate')}{get('validityTime'):04d}", "%Y%m%d%H%M")
        if int(label_dt.replace(tzinfo=UTC).timestamp()) != end:
            raise ValueError("MRMS timestamp mismatch")
        flags = ("iScansNegatively", "jScansPositively", "jPointsAreConsecutive", "alternativeRowScanning")
        if get("gridType") != "regular_ll" or any(get(flag) for flag in flags):
            raise ValueError("unsupported MRMS grid")
        west = (get("longitudeOfFirstGridPointInDegrees") + 180) % 360 - 180
        identity = tuple(get(k) for k in ("Ni", "Nj", "latitudeOfFirstGridPointInDegrees",
                                          "iDirectionIncrementInDegrees", "jDirectionIncrementInDegrees")) + (west,)
        if cached is None:
            nx, ny, north, dx, dy, west = identity
            x, y = west + np.arange(nx) * dx, north - np.arange(ny) * dy
            ix, w, audit = checked_weights(basins, x, y, 4326, plan)
            cached = (identity, ix, w, audit)
        if identity != cached[0]:
            raise ValueError("MRMS grid changed")
        ec.codes_set(handle, "missingValue", -9999.)
        values = ec.codes_get_double_elements(handle, "values", cached[1].tolist())
        row = aggregate(values, cached[2], plan["minimum_valid_area_fraction"])
        row.update({"end": end, "source": record, "manifest_sha256": sha(manifest)})
        return row, cached
    finally:
        ec.codes_release(handle)


def prepare(args):
    if args.output.exists():
        raise ValueError("output must be new")
    plan = json.loads(args.plan.read_text())
    if sha(args.geometry) != plan["geometry_sha256"] or sha(args.metadata) != plan["metadata_sha256"]:
        raise ValueError("geometry or parameter metadata differs from frozen plan")
    aliases = {f["name"]: f["alias"] for f in json.loads(args.metadata.read_text())["fields"]}
    if (aliases["ConstLoss"], aliases["InitLoss"], aliases["PctImp"]) != (
            "Constant Loss (in/hr)", "Initial Loss (in)", "Impervious (%)"):
        raise ValueError("loss parameter units not verified")
    basins, properties, audit = load_basins(args.geometry, plan)
    daily, cached = [], None
    for end in range(stamp(plan["stage_iv_first_end"]), stamp(plan["stage_iv_last_end"]) + DAY, DAY):
        name = datetime.fromtimestamp(end, UTC).strftime("nws_precip_1day_%Y%m%d_conus.nc")
        path = args.stage_iv / name
        if not path.exists():
            daily.append({"end": end, "missing": "raw Stage IV file absent", "filename": name})
        else:
            row, cached = stage_row(path, end, basins, plan, cached)
            daily.append(row)
    stage_audit = cached[3] if cached else None
    hourly, cached = {}, None
    for window in plan["hourly_windows"]:
        hourly[window["name"]] = []
        for end in range(stamp(window["start"]) + HOUR, stamp(window["end"]) + HOUR, HOUR):
            row, cached = mrms_row(args.mrms, end, basins, plan, cached)
            hourly[window["name"]].append(row)
    output = {"schema": 1, "plan_sha256": sha(args.plan), "geometry_sha256": sha(args.geometry),
              "metadata_sha256": sha(args.metadata), "basins": properties, "geometry": audit,
              "stage_grid": stage_audit, "mrms_grid": cached[3] if cached else None,
              "daily": daily, "hourly": hourly,
              "code_sha256": {p.name: sha(p) for p in Path(__file__).parent.glob("*.py")}}
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    return {"output_sha256": sha(args.output), "stage_iv_days": len(daily),
            "mrms_hours": sum(map(len, hourly.values()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("geometry", "metadata", "stage-iv", "mrms", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("plan.json"))
    print(json.dumps(prepare(parser.parse_args())))
