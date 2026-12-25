"""Thin records for charts. Gauge targets enter only after transport."""

import sys
from unittest.mock import patch

import bay_data
import numpy as np
import rhine
from external import inputs
from storm import interpolate, usgs
from support import save, utc

import rebound
import waves
import wedge
from forcing import CACHE


def pack(observed, predicted):
    def finite(series):
        return [float(z) if np.isfinite(z) else None for z in series]

    return {"observed": finite(observed), "model": finite(predicted)}


def salt(region, method):
    if region == "bay":
        t = bay_data.clock("flood")[-480:]
        score = bay_data.score

        def capture(p, m):
            value = score(p, m)
            y = bay_data.observations(p)
            for i, k in enumerate(("upper", "lower")):
                record[k] = pack(y[-480:, i], m[-480:, i])
            return value

        record = {"first": utc(t[0]), "interval": 900}
        with patch.object(bay_data, "score", capture):
            rebound.run("flood", method)
    else:
        record = {}
        stats = rhine.stats

        def measure(y, m):
            if len(record) < 3:
                record[("upper", "middle", "lower")[len(record)]] = pack(y, m)
            return stats(y, m)

        with inputs(), patch.object(rhine, "stats", measure):
            r = (
                rhine.simulate("aug25", "local")
                if method == "local"
                else wedge.run("aug25", method)
            )
        record.update(first=r["start"], interval=600)
    save(f"trace_{region}_{method}", record)


def storm():
    out = {}
    raw = np.load(CACHE / "sandy.npz")
    t = raw["t"]
    for i, site in enumerate((waves.KB, waves.SA)):
        z = raw["z"][:, i]
        setup, _ = waves.waves("sandy", site, raw["probes"][i], t, z)
        obs = interpolate(usgs("sandy", site), t, 360)
        out[site] = {
            **pack(obs, z + setup["sheltered"]),
            "grid": z,
            "setup": setup["sheltered"],
            "first": utc(t[0]),
            "interval": 360,
        }
    save("trace_wave", out)


if __name__ == "__main__":
    region = sys.argv[1]
    if region == "wave":
        storm()
    else:
        for name in sys.argv[2:]:
            salt(region, name)
