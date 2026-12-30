"""Regional water features and pairwise topology before any candidate transformation."""

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely as sh
from fdmr_runner import display_water
from pyproj import Transformer
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[3]


def audit(path):
    data = display_water.read(path.parent)
    features = data["geojson"]["features"]
    raw = np.array([shape(f["geometry"]) for f in features], dtype=object)
    parts, ix = sh.get_parts(raw, return_index=True)
    valid = sh.is_valid(parts)
    summary = {
        "source": hashlib.sha256(path.read_bytes()).hexdigest(),
        "features": len(raw),
        "parts": len(parts),
        "rings": int(np.sum(sh.get_num_interior_rings(parts))) + len(parts),
        "vertices": int(np.sum(sh.get_num_coordinates(parts))),
        "feature_errors": {
            str(i): sh.is_valid_reason(g) for i, g in enumerate(raw) if not g.is_valid
        },
        "part_errors": {
            str(i): sh.is_valid_reason(parts[i]) for i in np.flatnonzero(~valid)
        },
    }
    accepted = np.flatnonzero(valid)
    summary["used_for_area"] = len(accepted)
    assert accepted.size
    safe = parts[valid]
    # Index before exact tests. Parts of a single feature can touch at individual points.
    tree = sh.STRtree(safe)
    u, v = tree.query(safe, predicate="intersects")
    choose = u < v
    a, b = accepted[u[choose]], accepted[v[choose]]
    contacts = []
    for i, j in sorted(zip(a, b, strict=True)):
        rel = parts[i].relate(parts[j])
        kind = "overlap" if rel[0] == "2" else "seam" if rel[4] == "1" else "point"
        contacts.append([int(i), int(j), kind, bool(ix[i] == ix[j])])
    summary["contact_counts"] = {
        kind: [
            sum(int(c == kind and same == own) for _, _, c, same in contacts)
            for own in (True, False)
        ]
        for kind in ("overlap", "seam", "point")
    }
    summary["conflicts"] = [r for r in contacts if r[2] != "point"]
    projection = Transformer.from_crs(4326, 6933, always_xy=True).transform

    def area(poly):
        return sh.area(sh.transform(poly, projection, interleaved=False))

    summary["part_area_m2"] = float(area(safe).sum())
    merged = sh.union_all(safe)
    assert merged.is_valid
    summary["union_area_m2"] = float(area(merged))
    summary["union_parts"] = int(sh.get_num_geometries(merged))
    summary["union_vertices"] = int(sh.get_num_coordinates(merged))
    summary["diff_m2"] = summary["part_area_m2"] - summary["union_area_m2"]
    summary["excess_edge_m"] = float(
        sh.length(sh.transform(safe, projection, interleaved=False)).sum()
        - sh.length(sh.transform(merged, projection, interleaved=False))
    )
    summary["examples"] = {}
    for i, j, k, own in summary["conflicts"]:
        if k in summary["examples"]:
            continue
        o = parts[i].intersection(parts[j])
        summary["examples"][k] = {
            "point": list(o.representative_point().coords[0]),
            "indices": [i, j],
            "same_feature": own,
        }
    return summary


def run():
    paths = sorted((ROOT / "regions").glob("*/display_water.json"))
    assert len(paths) == 9
    with ProcessPoolExecutor(max_workers=3) as ex:
        for path, result in zip(paths, ex.map(audit, paths), strict=True):
            region = path.parent.name
            (Path(sys.argv[1]) / (region + ".json")).write_text(
                json.dumps(result, indent=1, allow_nan=False) + "\n"
            )
            print(
                region,
                result["parts"],
                len(result["feature_errors"]),
                len(result["part_errors"]),
                result.get("contact_counts"),
                round(result.get("diff_m2", 0), 2),
                flush=True,
            )


if __name__ == "__main__":
    run()
