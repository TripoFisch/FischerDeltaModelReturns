"""Align the pool loggers, hatchery and upstream riffle on the exact hours."""

import os
from pathlib import Path
from unittest.mock import patch

import az_records
import numpy as np
import of_sources
import pw_source
from source_hours import H

from qi_source import POOL

STATIONS = ("WQ5", "WQ4", "ORF", "FRA")


def assemble(tag, mode):
    civil = mode == "civil"
    spring = tag.startswith("summer-")
    y = int(tag.split("-")[1])
    assert y in (2024, 2026)
    with patch.object(pw_source, "CACHE", POOL):
        h, start, z, q, info = pw_source.decode(tag, civil)
    if spring:
        with patch.object(of_sources, "CACHE", Path(os.environ["OFRAW"])):
            t, data, _ = of_sources.unpack(y, civil)
        l, j = "ORF25", "FRA"
        flags = {k: data[k + "flag"] for k in (l, j)}
    else:
        with patch.object(az_records, "CACHE", Path(os.environ["AZRAW"])):
            records, _ = az_records.records(y)
        t, data, flags, _ = az_records.hourly(y, records, mode)
        l, j = "ORF25", "FRA25"
    grid = (t[:, None] + np.arange(-23, 1) * H).ravel()
    ids = np.searchsorted(grid, h)
    np.testing.assert_array_equal(grid[ids], h)
    values = {
        "WQ4": z[0, 0],
        "WQ5": z[1, 0],
        "ORF": data[l].ravel()[ids],
        "FRA": data[j].ravel()[ids],
    }
    bad = {
        "WQ4": q[0].any(0),
        "WQ5": q[1].any(0),
        "ORF": flags[l].ravel()[ids],
        "FRA": flags[j].ravel()[ids],
    }
    assert len(start) == (39 if spring else 64) and all(
        v.shape == h.shape for v in values.values()
    )
    return h, start, values, bad, info


def describe(values, bad):
    out = {}
    for k, v in values.items():
        valid = np.isfinite(v)
        parts = np.split(v, np.flatnonzero(np.diff(v) != 0) + 1)
        runs = [len(a) for a in parts if np.isfinite(a[0])]
        rounded = np.unique((1.8 * v[valid] + 32).round(7))
        out[k] = {
            "hours": valid.sum(),
            "missing": (~valid).sum(),
            "flagged": (bad[k] & valid).sum(),
            "distinct": len(rounded),
            "spacing_f": np.diff(rounded).min() if len(rounded) > 1 else None,
            "flat": max(runs, default=0),
        }
    return out
