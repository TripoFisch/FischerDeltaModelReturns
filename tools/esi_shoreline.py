"""Fetch a region's shoreline types (NOAA's Environmental Sensitivity Index
classes) into its region data, for stranding on a mesh's shores (#114).

    python tools/esi_shoreline.py REGION_DIR

Reads REGION_DIR/banks.toml [esi] (the layer's ArcGIS feature service and the
box) and writes REGION_DIR/shoreline_esi.json: each shoreline line with its
seaward class (`shoretype_1`: where a slick meets the shore first; ESI lists a
shore's classes from the water landward), simplified to within `simplify_deg`.
The mesh's land edges take their bank types from it when the reach is
published (fdmr_runner.bay; substances/banks.toml maps classes to types).
An off-cycle tool: run when the source changes.
"""

from __future__ import annotations

import json
import sys
import tomllib
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

from fdmr_adapters.http import USER_AGENT  # noqa: E402


def fetch(service: str, box: list[float], simplify_deg: float) -> list[dict]:
    out, offset = [], 0
    while True:
        q = {"where": "1=1", "geometry": ",".join(str(v) for v in box), "geometryType": "esriGeometryEnvelope", "inSR": "4326",
             "spatialRel": "esriSpatialRelIntersects", "outFields": "shoretype_1,most_sensitive,source", "outSR": "4326",
             "maxAllowableOffset": str(simplify_deg), "resultOffset": str(offset), "resultRecordCount": "2000", "f": "json"}
        req = urllib.request.Request(f"{service}/query?{urllib.parse.urlencode(q)}", headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=300) as r:
            d = json.load(r)
        feats = d.get("features", [])
        for f in feats:
            a = f.get("attributes", {})
            for path in (f.get("geometry") or {}).get("paths", []):
                if len(path) >= 2 and a.get("shoretype_1"):
                    out.append({"esi": str(a["shoretype_1"]).strip(), "line": [[round(x, 5), round(y, 5)] for x, y in path]})
        if not d.get("exceededTransferLimit") and len(feats) < 2000:
            return out
        offset += len(feats)


def main(argv: list[str]) -> int:
    region = Path(argv[0])
    cfg = tomllib.loads((region / "banks.toml").read_text(encoding="utf-8"))["esi"]
    lines = fetch(cfg["service"], cfg["box"], cfg.get("simplify_deg", 0.0001))
    out = {"source": cfg["service"], "ref": cfg["ref"], "licence": cfg.get("licence", ""), "class_field": "shoretype_1",
           "lines": lines}
    (region / "shoreline_esi.json").write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    classes: dict[str, int] = {}
    for x in lines:
        classes[x["esi"]] = classes.get(x["esi"], 0) + 1
    print(f"{len(lines)} lines; classes: {dict(sorted(classes.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
