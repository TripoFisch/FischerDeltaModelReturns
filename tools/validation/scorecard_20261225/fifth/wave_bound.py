"""Offshore setup sensitivity only. Do not treat the offshore buoy as a local gauge."""

import gzip
from datetime import datetime, timezone

import numpy as np
from surge import DATA, STORMS


def offshore(event, t):
    year = STORMS[event][0][:4]
    times = []
    heights = []
    with gzip.open(DATA / "fifth" / ("44065h" + year + ".txt.gz"), "rt") as f:
        assert f.readline().split()[8] == "WVHT"
        for line in f:
            if line.startswith("#"):
                continue
            words = line.split()
            wave = float(words[8])
            if 0 <= wave < 99:
                times.append(
                    datetime(*map(int, words[:5]), tzinfo=timezone.utc).timestamp()
                )
                heights.append(wave)
    times = np.asarray(times)
    assert np.all(np.diff(times) > 0)
    idx = np.searchsorted(times, t)
    assert (idx > 0).all() and (idx < len(times)).all()
    gap = float(np.max(times[idx] - times[idx - 1]))
    assert gap <= 3 * 3600, gap
    # A published *maximum* for other locations. Deliberately apply the full
    # fraction even in shelter to show why inferring local setup would be unsafe.
    return 0.035 * np.interp(t, times, heights), gap
