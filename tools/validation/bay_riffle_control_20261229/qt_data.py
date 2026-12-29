"""Read only initial water for the forecasts. Preserve complete truth windows."""

import os
from pathlib import Path
from unittest.mock import patch

import az_records
import numpy as np
import of_sources
import rs_data
from prepare_spawn import times
from rs_data import KEYS, SOURCE, mean
from source_hours import DAY, H, stamp

from qt_source import EARLY, TS, YEARS


def hours(y, spring, mode):
    assert y in YEARS and mode in ("main", "civil", "embargo")
    if spring:
        assert y >= 2023 and mode == "main"
        with patch.object(of_sources, "CACHE", Path(os.environ["OFRAW"])):
            t, data, _ = of_sources.unpack(y)
        name = {
            "FRA25": "FRA",
            "FTA25": "FTA",
            "FOW25": "FOW",
            "GRL25": "GRL",
            "THA85": "THA",
        }
        out = {k: data[name.get(k, k)] for k in KEYS + SOURCE}
        flags = {k: data[name.get(k, k) + "flag"] for k in KEYS + SOURCE}
        return t, out, flags, 0, times(y)
    if y <= 2022:
        with patch.object(rs_data, "CACHE", EARLY):
            raw, _ = rs_data.read_history(y)
    else:
        with patch.object(az_records, "CACHE", Path(os.environ["AZRAW"])):
            raw, _ = az_records.records(y)
    with np.load(TS / f"water-{y}.npz", allow_pickle=False) as water:
        t = water["hours"]
        use = (t >= stamp(f"{y}-07-23")) & (t <= stamp(f"{y}-11-21"))
        for k in KEYS[2:] + ("THA85",):
            raw[k] = {
                u: (v, str(b))
                for u, v, b in zip(
                    t[use], water[k][use], water[k + "_flags"][use], strict=True
                )
            }
    return (*az_records.hourly(y, raw, mode), stamp(f"{y}-08-03") + np.arange(96) * DAY)


def assemble(y, spring, mode):
    t, a, b, pivot, issue = hours(y, spring, mode)
    j = np.searchsorted(t, issue)
    np.testing.assert_array_equal(t[j], issue)
    target = j[:, None] + np.arange(1, 15)
    np.testing.assert_array_equal(t[target], issue[:, None] + np.arange(1, 15) * DAY)
    i = j[:, None] + np.arange(-9, 1)
    assert (i >= 0).all() and (t[i] <= issue[:, None]).all()
    later = (mode == "embargo") | ((mode == "civil") & (issue < pivot))
    with np.load(TS / f"water-{y}.npz", allow_pickle=False) as obs:
        past = issue[:, None] + np.arange(-23, 1) * H
        past += ((mode == "civil") & (issue < pivot))[:, None] * H
        ix = np.searchsorted(obs["hours"], past)
        q = obs["ORO15"][ix].copy() / 1233.48183754752
        q[later, -1] = np.nan
        assert (
            past[np.isfinite(q)]
            <= np.broadcast_to(issue[:, None], q.shape)[np.isfinite(q)]
        ).all()
    x = {"start": issue, "storage": mean(q)}
    z = {}
    for k in KEYS + SOURCE:
        hist = a[k][i].copy()
        hist[later, -1, -1] = np.nan
        last = hist[:, -1]
        x[k] = mean(last)
        if k in KEYS:
            x[k + "_cycle"] = last
            x[k + "_last"] = np.where(
                np.isfinite(last[:, -1]),
                last[:, -1],
                np.where(np.isfinite(last[:, -2]), last[:, -2], last[:, -3]),
            )
            future = a[k][target]
            z[k] = {
                "hours": future,
                "daily": mean(future),
                "dates": t[target],
                "clean": np.isfinite(future).all(-1) & ~b[k][target].any(-1),
            }
        if k == "ORF25":
            good = np.isfinite(hist).all(-1) & ~b[k][i].any(-1)
            low = np.where(good, hist.mean(-1), np.inf).min(-1)
            x["minimum"] = np.where(np.isfinite(low), low, np.nan)
    return x, z
