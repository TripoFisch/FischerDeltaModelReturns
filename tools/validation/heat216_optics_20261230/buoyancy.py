"""Within-day density variability due to temperature alone on fixed salinity scenarios."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from density import (
    ARCHIVE,
    KEYS,
    PREVIOUS,
    SITES,
    THERMAL,
    baseline,
    connect,
    digest,
    get,
    load,
    readings,
)
from fdmr_plugins.stratification import density


def thermal(obs, forecasts, salt, q):
    values = density(salt, obs)
    lo, hi = np.quantile(values, [q, 1.0 - q])
    threshold = density(salt + 0.5, obs.mean()) - density(salt, obs.mean())
    # Move every temperature toward the midpoint of the two temperature quantiles.
    middle = np.quantile(obs, [q, 1.0 - q]).mean()
    contracted = obs + np.clip(middle - obs, -0.1, 0.1)
    low, high = np.quantile(density(salt, contracted), [q, 1.0 - q])
    estimates = {
        k: float(np.ptp(np.quantile(density(salt, x), [q, 1.0 - q])))
        for k, x in forecasts.items()
    }
    assert estimates["hold"] == 0 and threshold > 0
    return {
        "density_range": float(hi - lo),
        "reference": float(threshold),
        "contracted": float(high - low),
        "estimates": estimates,
    }


def collect(db, d, root, eligible):
    _, data, meta = baseline(d, root)
    t = data["times"][: 4 * int(meta["supported_h"])]
    blocks = []
    for j, station in enumerate(SITES):
        if station not in eligible:
            continue
        actual, _ = get(db, station, THERMAL, t[0], t[-1])
        hist = readings(db, station, meta["issue"] - 90000, meta["issue"])
        assert len(actual) == eligible[station]["base"]["n"]
        held = hist[max(hist)][0]
        for k in range(0, len(t) - 99, 100):
            ix = [p for p in range(k, k + 100) if t[p] in actual]
            if len(ix) < 80 or max(np.diff([k - 1, *ix, k + 100])) > 9:
                continue
            temp = np.array([actual[t[i]] for i in ix])
            est = {name: data[name][ix, j] for name in ("base", "pair")}
            est["hold"] = np.full(len(ix), held)
            stats = {
                label: thermal(temp, est, salt, rank)
                for label, salt, rank in (
                    ("fresh", 0.0, 0.1),
                    ("brackish", 10.0, 0.1),
                    ("middle", 0.0, 0.25),
                    ("middle_brackish", 10.0, 0.25),
                )
            }
            blocks.append(
                {
                    "date": d,
                    "station": station,
                    "window": k // 100,
                    "quarters": len(ix),
                    "metrics": stats,
                }
            )
    return blocks


def run():
    dbfile = Path(os.environ["REF"])
    assert digest(dbfile) == ARCHIVE
    prior = load(PREVIOUS)["issues"]
    cases = []
    with closing(connect(dbfile)) as db:
        for d in KEYS:
            cases += collect(db, d, Path(os.environ["X"]), prior[d]["metrics"]["all"])
    summary = {"archive": ARCHIVE, "support": digest(PREVIOUS), "cases": cases}
    (Path(os.environ["U"]) / "buoyancy.json").write_text(
        json.dumps(summary, separators=(",", ":"), allow_nan=False) + "\n"
    )
    print(len(cases))


if __name__ == "__main__":
    run()
