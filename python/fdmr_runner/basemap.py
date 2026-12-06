"""Cut a region's basemap extract from the latest Protomaps build (specification section 5.1).

    python -m fdmr_runner.basemap REGION_DIR OUT_DIR --geometry PUBLISHED_GEOMETRY

Reads [basemap] bbox and maxzoom from the region package and writes
OUT_DIR/<region>.pmtiles, downloading only the tiles inside the box. Needs
the `pmtiles` command-line tool (github.com/protomaps/go-pmtiles). Build into a
staging directory; runner/web/deploy_basemap.py activates verified main assets.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from .region import load_region

BUILDS = "https://build-metadata.protomaps.dev/builds.json"
BUILD_BASE = "https://build.protomaps.com/"
SOURCE_FILES = ("basemap.py", "region.py")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def bounds(points):
    if not points or any(len(p) != 2 or not all(math.isfinite(v) for v in p)
                         or not -180 <= p[0] <= 180 or not -85.051129 <= p[1] <= 85.051129 for p in points):
        raise ValueError("nonempty finite geographic model coordinates required")
    return [min(p[0] for p in points), min(p[1] for p in points),
            max(p[0] for p in points), max(p[1] for p in points)]


def geometry_points(document):
    """Published lines, mesh vertices and pool polygons; never projected x/y."""
    points = []

    def nested(value):
        if not isinstance(value, list):
            raise ValueError("geographic coordinate arrays must be lists")
        if len(value) == 2 and all(isinstance(v, (int, float)) for v in value):
            points.append(value)
        else:
            for child in value:
                nested(child)

    if "lon" in document or "lat" in document:
        points.extend(zip(document["lon"], document["lat"], strict=True))
    nested(document.get("lines", []))
    for item in document.get("nodes", []) + document.get("pools", []):
        if "lon" in item or "lat" in item:
            points.append((item["lon"], item["lat"]))
        nested(item.get("points", []))
        nested(item.get("outline", []))
    bounds(points)  # Refuse an unrecognized or empty geometry rather than omit it.
    return points


def coverage(geometry: Path, bbox, margin_km: float = 5.0):
    """Require a modest context margin around every published model point."""
    if len(bbox) != 4 or not all(math.isfinite(v) for v in bbox) or not (
            -180 <= bbox[0] < bbox[2] <= 180 and -85.051129 <= bbox[1] < bbox[3] <= 85.051129):
        raise ValueError("ordered finite west/south/east/north map bounds required")
    if not math.isfinite(margin_km) or margin_km < 0:
        raise ValueError("finite nonnegative map margin required")
    files = sorted(geometry.glob("*.json"))
    if not files:
        raise ValueError("published geometry directory has no JSON files")
    rows, points = [], []
    for path in files:
        coordinates = geometry_points(json.loads(path.read_text(encoding="utf-8")))
        rows.append({"file": path.name, "sha256": sha256(path), "points": len(coordinates),
                     "bbox": bounds(coordinates)})
        points.extend(coordinates)
    west, south, east, north = bounds(points)
    km_per_degree = math.pi * 6371.0088 / 180
    lon_scale = km_per_degree * math.cos(math.radians(max(abs(south), abs(north))))
    margins = dict(zip(("west", "south", "east", "north"),
                       ((west - bbox[0]) * lon_scale, (south - bbox[1]) * km_per_degree,
                        (bbox[2] - east) * lon_scale, (bbox[3] - north) * km_per_degree), strict=True))
    return {"status": "pass" if min(margins.values()) >= margin_km else "fail",
            "model_bbox": [west, south, east, north], "basemap_bbox": list(bbox),
            "minimum_margin_km": margin_km, "clearance_km": margins,
            "distance_method": "spherical degree distances; longitude uses most poleward model latitude",
            "geometry": rows}


def archive_header(path: Path, bbox, maxzoom: int, pmtiles: str):
    header = json.loads(subprocess.check_output([pmtiles, "show", str(path), "--header-json"], text=True))
    if (header.get("minzoom") != 0 or header.get("maxzoom") != maxzoom
            or len(header.get("bounds", [])) != 4
            or any(not math.isfinite(a) or abs(a - b) > 1e-6 for a, b in zip(header["bounds"], bbox, strict=True))):
        raise ValueError("archive zooms or bounds differ from the reviewed configuration")
    if header.get("tile_type") != "mvt":
        raise ValueError("vector basemap archive required")
    return header


def latest_build() -> str:
    req = urllib.request.Request(BUILDS, headers={"User-Agent": "fdmr-runner/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return BUILD_BASE + json.load(r)[-1]["key"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("out")
    ap.add_argument("--pmtiles", default="pmtiles", help="path to the pmtiles tool")
    ap.add_argument("--geometry", type=Path, required=True, help="published cycle's geometry directory")
    ap.add_argument("--margin-km", type=float, default=5.0, help="minimum map context beyond all model geometry")
    ap.add_argument("--check-only", action="store_true", help="read-only coverage audit; no network or output writes")
    ap.add_argument("--source", help="pin an official Protomaps archive URL instead of resolving latest")
    ap.add_argument("--download-threads", type=int, default=2)
    args = ap.parse_args(argv)
    region = Path(args.region)
    r = load_region(region)
    rid, bm = r.id, r.basemap
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", rid) or bm is None:
        raise ValueError("valid region id and basemap configuration required")
    if not 1 <= args.download_threads <= 8:
        raise ValueError("download threads must be between one and eight")
    w, s, e, n = bm["bbox"]
    proof = coverage(args.geometry, bm["bbox"], args.margin_km)
    print(json.dumps({"region": rid, "coverage": proof}), flush=True)
    if proof["status"] != "pass":
        return 1
    if args.check_only:
        return 0
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tmp, final = out / f"{rid}.pmtiles.tmp", out / f"{rid}.pmtiles"
    receipt_path = out / f"{rid}.basemap.json"
    if any(path.exists() for path in (tmp, final, receipt_path)):
        raise ValueError("stage into a new directory; existing archives or receipts are not overwritten")
    src = args.source or latest_build()
    if not src.startswith(BUILD_BASE) or not src.endswith(".pmtiles") or "?" in src or "#" in src:
        raise ValueError("an official build.protomaps.com PMTiles archive URL is required")
    maxzoom = bm.get("maxzoom", 15)
    print(f"extracting {rid} from {src}", flush=True)
    subprocess.run(
        [args.pmtiles, "extract", src, str(tmp), f"--bbox={w},{s},{e},{n}", f"--maxzoom={maxzoom}",
         f"--download-threads={args.download_threads}", "--overfetch=0.05"],
        check=True,
    )
    subprocess.run([args.pmtiles, "verify", str(tmp)], check=True)
    header = archive_header(tmp, bm["bbox"], maxzoom, args.pmtiles)
    receipt = {"schema": 1, "region": rid, "built_at": datetime.now(timezone.utc).isoformat(),
               "source_url": src, "config_sha256": sha256(region / "region.toml"),
               "generator_sha256": {name: sha256(Path(__file__).with_name(name)) for name in SOURCE_FILES},
               "archive_sha256": sha256(tmp), "archive_bytes": tmp.stat().st_size,
               "bounds": bm["bbox"], "maxzoom": maxzoom, "archive_header": header,
               "download_threads": args.download_threads, "overfetch": 0.05, "coverage": proof}
    receipt_path.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(final)  # staging only; activation has its own main/config/hash guard
    print(f"{final}: {final.stat().st_size / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
