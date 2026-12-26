"""Use the archived wind, terrain, storm clock and buoy. No gauge levels in wave inputs."""

import sys
from pathlib import Path
from unittest.mock import patch

import inlet
import numpy as np
import ocean
import waves


def conditions(event, cfg, flags):
    t0 = inlet.stamp(
        {
            "sandy": "2012-10-28 06:00",
            "dec": "2022-12-20 00:00",
            "jan": "2024-01-08 00:00",
        }[event]
    )
    t = t0 + np.arange(len(cfg["sea"])) * 360
    h, p, d, gaps = waves.buoy(event, t)
    clock, s, b = np.array(
        [
            (inlet.stamp(v["t"]), float(v["s"]), np.radians(float(v["d"])))
            for v in inlet.raw(event + inlet.WIND)["data"]
            if v["s"] and v["d"]
        ]
    ).T
    v = np.column_stack([np.interp(t, clock, -s * q) for q in (np.sin(b), np.cos(b))])
    r = np.exp(-360 / 1800)
    for k in range(1, len(t)):
        v[k] = r * v[k - 1] + (1 - r) * v[k]
    return {
        "local": "buoy" not in flags,
        "offshore": "windsea" not in flags,
        "gamma": 0.45 if "early" in flags else 0.60,
        "wind": v.tolist(),
        "height": h.tolist(),
        "period": p.tolist(),
        "bearing": d.tolist(),
        "gaps": gaps,
    }


def run(event, mode, scale):
    flags = set(mode.split("-"))
    old = ocean.pack

    def add(cfg, scale, scheme):
        result = old(cfg, scale, scheme)
        if flags & {"buoy", "windsea", "waves"}:
            result["waves"] = conditions(event, cfg, flags)
        return result

    with (
        patch.object(ocean, "HERE", Path(__file__).resolve().parent),
        patch.object(ocean, "pack", add),
    ):
        ocean.run(event, mode, scale)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
