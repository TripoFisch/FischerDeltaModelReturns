"""Download water levels for independent checks of the tidal heads."""

import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import collect
from support import DATA

from evaluate12 import ELEVEN, read

SITES = {
    "botlek.geulhaven": [4.3125, 51.8918],
    "europoort.harmsenbrug": [4.2109, 51.9018],
    "vlaardingen": [4.349, 51.8996],
}


def acquire(periods):
    collect.DATA = DATA / "twelfth"
    jobs = []
    for p in periods:
        start = (
            int(
                datetime.fromisoformat(
                    read("nl_current_" + p, ELEVEN)["start"]
                ).timestamp()
            )
            - 289 * 600
        )
        for site in SITES:
            jobs.append(
                (
                    p + site,
                    *collect.rws_query(site, "water_level", start, start + 864000),
                )
            )
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(collect.download, jobs))


if __name__ == "__main__":
    acquire(sys.argv[1:])


def compare(p, t0, levels, n):
    import json

    import numpy as np
    import rhine
    from support import ROOT

    # Projected distances on the same channel polylines as the replay.
    points = {"botlek.geulhaven": 22, "vlaardingen": 25}
    if n:
        ch = next(
            c
            for c in json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())[
                "channels"
            ]
            if c["id"] == "hartelkanaal"
        )
        xy = np.array(ch["coords"]) * [111195 * np.cos(np.radians(51.92)), 111195]
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        s = "europoort.harmsenbrug"
        k = np.argmin(
            np.linalg.norm(
                xy - np.array(SITES[s]) * [111195 * np.cos(np.radians(51.92)), 111195],
                axis=1,
            )
        )
        points[s] = 60 + int(n * d[k] / d[-1])
    result = {}
    for site, col in points.items():
        if (p, site) == ("autumn", "europoort.harmsenbrug") and not (
            DATA / "twelfth" / (p + site + ".json")
        ).exists():
            result[site] = {"n": 0}
            continue
        series = collect.rws.parse(
            json.loads((DATA / "twelfth" / (p + site + ".json")).read_bytes()), 0.01
        )
        y = rhine.interpolate(
            [(v.t, v.value) for v in series], t0 + np.arange(len(levels)) * 600, 600
        )
        m = levels[:, col]
        keep = np.isfinite(y)
        e = m[keep] - y[keep]
        if not len(e):
            result[site] = {"n": 0}
            continue
        result[site] = {
            "n": len(e),
            "cell": int(col),
            "rmse": float(np.mean(e**2) ** 0.5),
            "bias": float(e.mean()),
            "sd_ratio": float(np.std(m[keep]) / np.std(y[keep])),
        }
    return result
