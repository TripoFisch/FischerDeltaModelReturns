import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import shapely as sh
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AUDIT = HERE.with_name("shoreline_collection_audit_20261230")


def merge(path):
    region = path.parent.name
    rec = json.loads((AUDIT / f"{region}.json").read_bytes())
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == rec["source"]
    data = json.loads(raw)
    parts = sh.get_parts([shape(f["geometry"]) for f in data["geojson"]["features"]])
    valid = sh.is_valid(parts)
    assert len(parts) == rec["parts"] and int((~valid).sum()) == len(rec["part_errors"])
    union = sh.union_all(parts[valid])
    assert union.is_valid and sh.get_num_coordinates(union) == rec["union_vertices"]
    out = Path(sys.argv[1]) / f"{region}.wkb"
    out.write_bytes(sh.to_wkb(union, byte_order=1))
    return region, hashlib.sha256(out.read_bytes()).hexdigest()


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as jobs:
        for name, digest in jobs.map(
            merge, sorted((ROOT / "regions").glob("*/display_water.json"))
        ):
            print(name, digest, flush=True)
