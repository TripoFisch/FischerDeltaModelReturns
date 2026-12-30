"""Compact edits from original packed bank lines to the exposed coastline."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from mapped import banks, edges, keys
from merge import AUDIT, ROOT
from shapely.geometry import shape


def digest(packet):
    return hashlib.sha256(packet.astype("<f8", copy=False).tobytes()).hexdigest()


def build(source, folder):
    raw = source.read_bytes()
    name = source.parent.name
    assert (
        hashlib.sha256(raw).hexdigest()
        == json.loads((AUDIT / (name + ".json")).read_bytes())["source"]
    )
    obj = json.loads(raw)
    w, s, e, n = obj["coverage_bbox"]
    frame = np.array([[w, s, w, n], [w, n, e, n], [e, n, e, s], [e, s, w, s]], float)
    parts = sh.get_parts([shape(f["geometry"]) for f in obj["geojson"]["features"]])
    outline = sh.from_wkb((folder.parent / (name + ".wkb")).read_bytes())
    original = edges(parts)[0]
    packet = np.vstack([frame, original])
    exposed = banks(parts, outline)[0]["exposed"]
    raw_keys, _ = keys(original)
    expected, _ = keys(exposed)
    _, ok, match = np.intersect1d(raw_keys, expected, return_indices=True)
    preserve = np.zeros(len(original), dtype=bool)
    preserve[ok] = True
    # Keep each flagged component in its entirety, even a second copy.
    invalid = ~sh.is_valid(parts)
    if invalid.any():
        counts = sh.get_num_coordinates(parts) - 1 - sh.get_num_interior_rings(parts)
        if counts.sum() != len(original):
            counts = np.array([len(edges([p])[0]) for p in parts])
        preserve |= np.repeat(invalid, counts)
    new = np.ones(len(exposed), dtype=bool)
    new[match] = False
    insert = exposed[new]
    updated = np.vstack([frame, original[preserve], insert])
    assert np.array_equal(np.unique(keys(updated[4:])[0]), np.unique(expected))
    cuts = (np.flatnonzero(np.diff(np.r_[True, preserve, True])) + 4).tolist()
    record = {
        "source": digest(packet),
        "target": digest(updated),
        "remove": cuts,
        "insert": insert.ravel().tolist(),
    }
    assert len(cuts) % 2 == 0 and (not cuts or cuts[0] >= 4)
    (folder / (name + ".json")).write_text(
        json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n"
    )
    print(
        name,
        len(packet),
        len(updated),
        len(cuts) // 2,
        len(insert),
        record["source"] == record["target"],
        flush=True,
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    for path in sorted((ROOT / "regions").glob("*/display_water.json")):
        build(path, folder)
