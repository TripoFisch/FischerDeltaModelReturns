"""Tide table plus the most recent *already observed* Port Townsend residual at each lead."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from october import START, read, source, stage
from support import save, stats


def persistence(name):
    start = stage.DATES[name]
    data = source if name == "oct" else stage.source_data
    suffix = {"earlier": "_20261121", "later": "_20261208", "oct": ""}[name]
    times = np.arange(start, start + 14 * 86400, 900)

    def observed(sid):
        return data(
            "noaa-tides",
            sid,
            "water_level",
            start - 25 * 3600,
            start + 14 * 86400 + 3600,
        )

    def tide(sid, t):
        return stage.interpolate(read(sid + "_tide" + suffix), t)

    t, y = np.array(observed("9444900")).T
    departures = y - tide("9444900", t)
    estimates = {}
    for lead in (1, 3, 6, 12, 24):
        issued = times - lead * 3600
        j = np.searchsorted(t, issued, side="right") - 1
        valid = (j >= 0) & (issued - t[j] <= 720) & (issued >= t[j])
        estimates[lead] = np.where(valid, departures[j], np.nan)
    result = {}
    for sid in stage.PS:
        obs = stage.interpolate(observed(sid), times)
        h = tide(sid, times)
        ok = np.isfinite(obs + h + sum(estimates.values()))
        if ok.sum() < 0.85 * len(times):
            raise ValueError("missing common samples")
        scores = {"table": stats(obs[ok], h[ok])}
        for lead, v in estimates.items():
            scores[str(lead)] = stats(obs[ok], (h + v)[ok])
        result[sid] = scores
    return result


if __name__ == "__main__":
    with patch.dict(stage.DATES, oct=START):
        save("lead", {p: persistence(p) for p in ("earlier", "later", "oct")})
