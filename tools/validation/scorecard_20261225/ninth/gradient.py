"""Use the same gauge comparisons as inlet.py. Change only storage and fluxes."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import inlet
import numpy as np
from support import DATA, save

HERE = Path(__file__).resolve().parent


import gzip
from datetime import datetime, timezone

from floodplain import pack


def pressure(cfg):
    # Least squares pressure plane from three coastal NOAA stations and
    # NDBC buoy 44065. The Sandy Hook barometer failed before the crest.
    t = inlet.stamp("2012-10-28 06:00") + np.arange(len(cfg["sea"])) * 360
    xy = []
    rows = []
    for key in ("8516945", "8518750", "8530973"):
        doc = json.loads(
            (DATA / "fourth" / ("sandy" + key + "air_pressure.json")).read_bytes()
        )
        xy.append([float(doc["metadata"][k]) for k in ("lon", "lat")])
        x = {inlet.stamp(r["t"]): float(r["v"]) for r in doc["data"] if r["v"]}
        a, b = np.array(list(x.items())).T
        assert (
            a[0] <= t.min() < t.max() <= a[-1]
            and np.max(np.diff(a[(a >= t.min()) & (a <= t.max())])) <= 7200
        )
        rows.append(np.interp(t, a, b))
    with gzip.open(DATA / "fifth/44065h2012.txt.gz", "rt") as f:
        obs = [line.split() for line in f if line.startswith("2012 10 ")]
    a, b = np.array(
        [
            (datetime(*map(int, r[:5]), tzinfo=timezone.utc).timestamp(), float(r[12]))
            for r in obs
            if 900 < float(r[12]) < 1100
        ]
    ).T
    assert (
        a[0] <= t.min() < t.max() <= a[-1]
        and np.max(np.diff(a[(a >= t.min()) & (a <= t.max())])) <= 7200
    )
    rows.append(np.interp(t, a, b))
    xy.append([-73.701, 40.368])
    points = (np.array(xy) - [-74, 40.54]) * [
        111195 * np.cos(np.deg2rad(40.54)),
        111195,
    ]
    return gradient(points, np.asarray(rows)).tolist()


def gradient(xy, hpa):
    plane = np.column_stack((xy, np.ones(len(xy))))
    assert np.linalg.matrix_rank(plane) == 3
    return -100 * np.linalg.lstsq(plane, hpa, rcond=None)[0][:2] / 1025.0


def run(event, mode, scale=8):
    flags = mode.split("-")
    if "field" in flags or "pressure" in flags:
        assert event == "sandy"

    def solve(cfg):
        if "calm" in flags or "north" in flags:
            cfg["tx"] = [0] * len(cfg["sea"])
        if "calm" in flags or "east" in flags:
            cfg["ty"] = [0] * len(cfg["sea"])
        if "half" in flags:
            cfg["dt"] /= 2
        data = {
            **cfg,
            **pack(cfg, scale, "field" if "field" in flags else "faces"),
            "vector": "plain" not in flags,
            "rotation": "turn" in flags,
            "pressure": pressure(cfg) if "pressure" in flags else None,
            "velocity": "velocity" in flags or "advect" in flags,
            "transport": "advect" in flags,
            "resistance": "bed" in flags,
        }
        p = subprocess.run(
            ["node", str(HERE / "momentum.mjs"), "--momentum"],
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
        save(f"momentum_{mode}_{event}_{scale}", row)

    with patch.object(inlet, "solve", solve), patch.object(inlet, "save", write):
        inlet.trial(event, "banks", scale)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
