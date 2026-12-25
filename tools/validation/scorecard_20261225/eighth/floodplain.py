"""Use the same gauge comparisons as inlet.py. Change only storage and fluxes."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import inlet
import numpy as np
import tifffile
from support import DATA, save

HERE = Path(__file__).resolve().parent


def wind_field(scale, cfg, pairs):
    """Sensitivity to the observed spatial wind contrast, without a gauge fit."""
    import gzip
    from datetime import datetime, timezone

    def stamp(t):
        return datetime(*map(int, t), tzinfo=timezone.utc).timestamp()

    at = stamp([2012, 10, 28, 6, 0]) + np.arange(len(cfg["sea"])) * 360
    west = json.loads((DATA / "second/sandy_wind_8519483.json").read_bytes())
    reef = json.loads((DATA / "second/sandy_wind_8530973.json").read_bytes())

    def position(row):
        return [float(row["metadata"][k]) for k in ("lon", "lat")]

    def stress(samples):
        t, s, d = np.array(samples).T
        accel = -0.001 * np.clip(0.49 + 0.065 * s, 0.75, 2.64) * s**2 * 1.225 / 1025
        assert t.min() <= at[0] and t.max() >= at[-1]
        return [
            np.interp(at, t, accel * k).tolist()
            for k in (np.sin(np.radians(d)), np.cos(np.radians(d)))
        ]

    with gzip.open(DATA / "fifth/44065h2012.txt.gz", "rt") as f:
        records = [l.split() for l in f if l.startswith("2012 10 ")]
    sea = stress(
        [
            (stamp(r[:5]), float(r[6]), float(r[5]))
            for r in records
            if float(r[6]) < 99 and float(r[5]) <= 360
        ]
    )
    local = stress(
        [
            (inlet.stamp(r["t"]), float(r["s"]), float(r["d"]))
            for r in west["data"]
            if r["s"] and r["d"]
        ]
    )
    with tifffile.TiffFile(DATA / "seventh/harbor.tif") as f:
        meta = f.geotiff_metadata
    sx, sy, _ = meta["ModelPixelScale"]
    x, y = meta["ModelTiepoint"][3:5]
    i = int((y - 40.7) / sy)
    row, col = np.divmod(np.array(pairs), cfg["nx"])
    X = x + sx * scale * (col.mean(1) + 1.5)
    Y = y - sy * (i + (cfg["ny"] - row.mean(1) - 0.5) * scale)
    distance = np.column_stack(
        [
            ((X - a) * np.cos(np.deg2rad(40.54))) ** 2 + (Y - b) ** 2
            for a, b in (position(reef), position(west), [-73.701, 40.368])
        ]
    )
    w = 1 / np.maximum(1e-10, distance)
    w /= w.sum(1)[:, None]
    return {
        "west": w[:, 1].tolist(),
        "sea": w[:, 2].tolist(),
        "components": local + sea,
    }


def pack(cfg, scale, mode):
    with tifffile.TiffFile(DATA / "seventh/harbor.tif") as f:
        meta = f.geotiff_metadata
        i = int((meta["ModelTiepoint"][4] - 40.7) / meta["ModelPixelScale"][1])
        m, n = cfg["nx"], cfg["ny"]
        raw = f.asarray()[i : i + n * scale, scale : (m + 1) * scale]
    blocks = (
        raw[::-1]
        .reshape(n, scale, m, scale)
        .transpose(0, 2, 1, 3)
        .reshape(n * m, scale, scale)
    )
    assert np.allclose(-blocks.mean((1, 2)), cfg["depth"], atol=1e-5)
    wet = cfg["active"]
    terrain = [b.ravel().tolist() if wet[k] else None for k, b in enumerate(blocks)]
    ridges = []
    pairs = []
    for k, b in enumerate(blocks):
        if not wet[k]:
            continue
        for l in (k + 1, k + m):
            if l >= len(wet) or (l == k + 1 and not l % m) or not wet[l]:
                continue
            if mode == "volume":
                face = [-min(cfg["depth"][k], cfg["depth"][l])]
            else:
                left, right = (
                    (b[:, -1], blocks[l][:, 0]) if l == k + 1 else (b[-1], blocks[l][0])
                )
                face = np.maximum(left, right).tolist()
            pairs.append((k, l))
            ridges.append(face)
    return {
        "terrain": terrain,
        "ridges": ridges,
        "vector": mode == "vector",
        "field": wind_field(scale, cfg, pairs) if mode == "field" else None,
    }


def run(event, mode, scale=8):
    assert mode in ("volume", "faces", "vector", "calm", "halfstep", "field")
    if mode == "field":
        assert event == "sandy"

    def solve(cfg):
        if mode == "calm":
            cfg["tx"] = cfg["ty"] = [0] * len(cfg["sea"])
        if mode == "halfstep":
            cfg["dt"] /= 2
        data = {**cfg, **pack(cfg, scale, mode)}
        p = subprocess.run(
            ["node", str(HERE / "storage.mjs"), "--solve"],
            input=json.dumps(data, allow_nan=False),
            text=True,
            capture_output=True,
            check=False,
        )
        if p.returncode:
            raise RuntimeError(p.stderr[-800:])
        result = json.loads(p.stdout)
        z = np.array(result.pop("result"))
        assert (
            result["peakCourant"] < 1
            and result["lost"] == 0
            and result["closure"] < 1e-9
        )
        return z, result

    def write(_, row):
        row["mode"] = mode
        series = row["checks"].pop("storageSeries")
        row["storage_m3"] = series[240:]
        print(
            mode, round(row["checks"]["peakFlood"] / 1e6, 3), "million m3", flush=True
        )
        save(f"storage_{mode}_{event}_{scale}", row)

    with patch.object(inlet, "solve", solve), patch.object(inlet, "save", write):
        inlet.trial(event, "banks", scale)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
