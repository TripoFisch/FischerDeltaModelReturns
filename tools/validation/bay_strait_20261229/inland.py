"""A second level station and a separate check on local direction at the pier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from atmos import ALTERNATE, DATES
from corridor import datum, forcing, propagate
from forecast_strait import STORE
from reliability import uncertainty
from river import SITES
from river_dwr import GAUGES, inspect, request
from sequence import custom, ramp
from support_strait import dump

DAYS = sorted(DATES + ALTERNATE)
ROUTES = ("extended", "west", "east", "strait", "both", "complete")
MODELS = (*ROUTES, *[m + "Pressure" for m in ROUTES], "full", "linear")


def flows(fetch):
    if fetch:
        for d in ALTERNATE:
            request(d)
    q = {d: {s: inspect(d, c, s, False) for s, c in zip(SITES, GAUGES)} for d in DAYS}
    dump("inland-drivers", q)
    print(
        {
            d: [r["hours"] for r in x.values()]
            for d, x in q.items()
            if any(not r["eligible"] for r in x.values())
        }
    )


def solve(day, flow):
    if not all(flow[k]["eligible"] for k in SITES):
        return {"failed": "one or both flows unavailable"}
    qs, qj = [flow[k]["mean_m3_s"] for k in SITES]
    base, factor = ramp(forcing(day, 336, 144)[1], 24)
    z = base[::2]
    weight = factor[2::2]
    x, _ = uncertainty(day)
    if x is None:
        return {"failed": "no weather"}
    terms = {}
    for k in ("exponential", "slow", "linear"):
        correction = np.interp(
            np.arange(336 * 4 + 1) / 4, np.arange(337), np.r_[0, x[k][:, 0]]
        )
        terms[k] = np.r_[np.zeros(120 * 4), correction]
    checks = {}
    records = {}
    for name in MODELS:
        if name in ROUTES:
            entry = z
            key = name
        elif name in ("full", "linear"):
            entry = z + terms["slow" if name == "full" else "linear"]
            key = "extended"
        else:
            entry = z + terms["exponential"]
            key = name.removesuffix("Pressure")
        series = []
        try:
            port, meta = propagate(
                entry, qs, qj, key, 900, custom(key), 120, weight, series
            )
            series = np.stack(series)
            assert series.shape == (1345, 3) and np.isfinite(series).all()
            np.testing.assert_allclose(
                port, series[4::4, 1] + datum("9414290")[1] - datum("9415144")[0]
            )
            records[name] = series
            checks[name] = meta
        except (ValueError, RuntimeError) as e:
            checks[name] = {"failed": str(e)}
    np.savez_compressed(STORE / f"inland-{day}.npz", **records)
    return checks


if __name__ == "__main__":
    if "collect" in sys.argv:
        flows(True)
    else:
        flows(False)
        drivers = json.loads(Path("inland-drivers.json").read_bytes())
        receipts = {}
        for day in DAYS:
            receipts[day] = solve(day, drivers[day])
            print(
                day, [k for k, v in receipts[day].items() if "failed" in v], flush=True
            )
        dump("inland-audit", receipts)
