"""Freeze USDA soil profiles at the actual production catchment sample points.

Public-data acquisition only; no observed discharge is read. Responses and
request descriptions are retained byte-for-byte with checksums.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

SDA = "https://sdmdataaccess.sc.egov.usda.gov/Tabular/post.rest"


def query(sql: str, path: Path) -> dict:
    if path.exists():
        receipt = json.loads(path.with_suffix(".receipt.json").read_bytes())
        if receipt["sql"] != sql or receipt["sha256"] != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError("cached query differs from its immutable receipt")
        return json.loads(path.read_bytes())
    payload = json.dumps({"query": sql, "format": "JSON+COLUMNNAME"}).encode()
    req = urllib.request.Request(SDA, data=payload, headers={
        "Content-Type": "application/json", "User-Agent": "FDMR independent runoff research"})
    with urllib.request.urlopen(req, timeout=60) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("USDA query exceeds bounded response size")
    result = json.loads(data)
    if not isinstance(result.get("Table"), list):
        raise ValueError(f"USDA response has no table: {str(result)[:200]}")
    path.write_bytes(data)
    path.with_suffix(".receipt.json").write_text(json.dumps({
        "url": SDA, "sql": sql, "fetched_at": int(time.time()),
        "sha256": hashlib.sha256(data).hexdigest()}, indent=2) + "\n", newline="\n")
    return result


def freeze(region: Path, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    catchments = json.loads((region / "catchments.json").read_bytes())["catchments"]
    catchment = catchments["dry-creek-mokelumne"]
    points = catchment["points"]
    mapping = []
    for start in range(0, len(points), 50):
        sql = " UNION ALL ".join(
            f"SELECT {i} AS point_id, mukey FROM "
            f"SDA_Get_Mukey_from_intersection_with_WktWgs84('POINT({x} {y})')"
            for i, (x, y) in enumerate(points[start:start + 50], start))
        table = query(sql, output / f"point-map-{start:03d}.json")["Table"]
        mapping.extend(dict(zip(table[0], row, strict=True)) for row in table[1:])
    keys = sorted({str(r["mukey"]) for r in mapping})
    if any(not key.isdigit() for key in keys):
        raise ValueError("invalid USDA mapunit identity")
    quoted = ",".join("'" + k + "'" for k in keys)
    component = query("SELECT mukey,cokey,compname,comppct_r,majcompflag,hydgrp "
                      f"FROM component WHERE mukey IN ({quoted}) ORDER BY mukey,cokey",
                      output / "components.json")
    horizons = query(
        "SELECT c.mukey,h.cokey,h.chkey,h.hzname,h.hzdept_r,h.hzdepb_r,"
        "h.ksat_l,h.ksat_r,h.ksat_h,h.wthirdbar_r,h.wfifteenbar_r,h.wsatiated_r,"
        "h.sandtotal_r,h.claytotal_r,h.om_r,h.dbthirdbar_r "
        "FROM chorizon h INNER JOIN component c ON c.cokey=h.cokey "
        f"WHERE c.mukey IN ({quoted}) ORDER BY c.mukey,h.cokey,h.hzdept_r",
        output / "horizons.json")
    restrictions = query(
        "SELECT c.mukey,r.cokey,r.reskind,r.resdept_r,r.reshard "
        "FROM corestrictions r INNER JOIN component c ON c.cokey=r.cokey "
        f"WHERE c.mukey IN ({quoted}) ORDER BY c.mukey,r.cokey,r.resdept_r",
        output / "restrictions.json")
    summary = {"schema": 1, "catchment": "dry-creek-mokelumne", "points": points,
               "area_km2": catchment["area_km2"], "point_count": len(points),
               "point_map_rows": mapping, "mapunits": len(keys),
               "component_rows": len(component["Table"]) - 1,
               "horizon_rows": len(horizons["Table"]) - 1,
               "restriction_rows": len(restrictions["Table"]) - 1,
               "catchments_sha256": hashlib.sha256((region / "catchments.json").read_bytes()).hexdigest(),
               "note": "Equal-weight samples on the production2km grid, not the mismatched StreamCat whole upstream watershed."}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", newline="\n")
    print(json.dumps({k: v for k, v in summary.items() if k not in ["points", "point_map_rows"]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    freeze(args.region, args.output)
