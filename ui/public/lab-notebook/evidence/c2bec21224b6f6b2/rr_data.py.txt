"""Assemble 10 days of measurements and a single issued weather trajectory."""

import os
from pathlib import Path
from unittest.mock import patch

import az_records
import numpy as np
from forcing_source import DAY, issued, stamp

KEYS = ("FRA25", "ORF25", "TFB20", "ORF20")
MODES = ("main", "embargo", "civil", "hot", "cold", "more", "less")


def mean(v):
    count = np.isfinite(v).sum(-1)
    return np.where(count >= 18, np.nansum(v, axis=-1) / np.maximum(count, 1), np.nan)


def prepare(y):
    with patch.object(az_records, "CACHE", Path(os.environ["AZRAW"])):
        data, _ = az_records.records(y)
    starts = stamp(f"{y}-08-03") + DAY * np.arange(96)
    assert starts[-1] == stamp(f"{y}-11-06")
    weather = issued(y, "summer", starts)
    assert weather.shape == (96, 15, 3)
    return starts, weather, data


def sample(y, archive, mode):
    assert mode in MODES
    issue, met, raw = archive
    t, series, flag, pivot = az_records.hourly(y, raw, mode)
    h = np.searchsorted(t, issue)
    np.testing.assert_array_equal(t[h], issue)
    rows = h[:, None] + np.arange(-9, 1)
    leads = h[:, None] + np.arange(1, 15)
    assert (
        (t[leads] > issue[:, None]).all()
        and (t[rows] <= issue[:, None]).all()
        and rows.min() >= 0
    )
    water = np.stack([series[k] for k in KEYS], axis=1)
    x = water[rows]
    late = (mode == "embargo") | ((mode == "civil") & (issue < pivot))
    x[late, -1, :, -1] = np.nan
    for j, cut in enumerate(h):
        snapshot = water.copy()
        snapshot[cut + 1 :] = np.nan
        if late[j]:
            snapshot[cut, :, -1] = np.nan
        np.testing.assert_array_equal(snapshot[rows[j]], x[j])
    if mode in ("cold", "hot"):
        x[:, :, :2] += -0.3 if mode == "cold" else 0.3
    if mode in ("more", "less"):
        x[:, :, 2:] *= 1.05 if mode == "more" else 0.95
    measured = x[:, -1, 0]
    latest = np.where(
        np.isfinite(measured[:, -1]),
        measured[:, -1],
        np.where(np.isfinite(measured[:, -2]), measured[:, -2], measured[:, -3]),
    )
    valid = np.isfinite(latest + mean(measured))
    fields = {
        "start": issue,
        "air": met,
        "history": mean(x),
        "cycle": x[:, :, 0],
        "last": latest,
        "valid": valid,
    }
    z = water[leads, 0]
    tags = flag[KEYS[0]][leads]
    counts = {
        k: {
            "used": np.isfinite(series[k]).sum(),
            "flagged": flag[k].sum(),
            "missing": (~np.isfinite(series[k])).sum(),
        }
        for k in KEYS
    }
    return (
        fields,
        {
            "hours": z,
            "daily": mean(z),
            "dates": t[leads],
            "clean": np.isfinite(z).all(-1) & ~tags.any(-1),
        },
        counts,
    )
