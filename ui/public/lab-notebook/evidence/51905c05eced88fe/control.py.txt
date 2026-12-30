"""Reproduce original guarded movement, validating every coordinate and status byte."""

import hashlib
import json
import struct
import subprocess

import numpy as np
import shapely as sh
from audit import BASE, REPLAY, ROOT, SAVE
from mapped import edges
from shapely.geometry import shape


def packet(data):
    return struct.pack("<d", len(data)) + np.asarray(data, dtype="<f8").tobytes()


def controls():
    original = json.loads((BASE / "atlas" / "mask.json").read_bytes())
    for name, rows in original.items():
        src = json.loads((ROOT / "regions" / name / "display_water.json").read_bytes())
        parts = sh.get_parts([shape(f["geometry"]) for f in src["geojson"]["features"]])
        if sh.is_valid(parts).all():
            continue
        w, s, e, n = src["coverage_bbox"]
        frame = np.array(
            [[w, s, w, n], [w, n, e, n], [e, n, e, s], [e, s, w, s]], float
        )
        lines = np.vstack([frame, edges(parts)[0]])
        samples = [r for r in rows if r["points"]]
        pos = np.array([p for r in samples for p in r["points"]])
        wet = np.array([p for r in samples for p in r["wet"]])
        payload = (
            packet(lines)
            + packet(
                np.fromfile(BASE / "walk" / (name + ".packet"), dtype="<f8").reshape(
                    -1, 4
                )
            )
            + b"".join(packet(r["points"]) for r in samples)
        )
        for seed, item in REPLAY[name]["runs"].items():
            raw = subprocess.check_output([BASE / "walk" / "pair", seed], input=payload)
            assert hashlib.sha256(raw).hexdigest() == item["walk_sha256"]
            dt = np.dtype([("xy", "<f8", (4,)), ("status", "u1")])
            walks = np.frombuffer(raw, dtype=dt).reshape(-1, 60)
            end = walks["xy"][:, :, :2]
            prev = np.concatenate([pos[:, None, :], end[:, :-1, :]], axis=1)
            accepted = wet[:, None] & ((walks["status"] & 1) != 0)
            assert accepted.sum() == sum(r["moves"][0] for r in item["rows"])
            np.column_stack([prev[accepted], end[accepted]]).astype("<f8").tofile(
                SAVE / (name + "-" + seed + ".bin")
            )


if __name__ == "__main__":
    controls()
