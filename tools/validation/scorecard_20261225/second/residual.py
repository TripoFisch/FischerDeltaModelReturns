"""Puget gauge diagnostics. Keep the hydraulic simulation separate from tide-table postprocessing."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage
from fdmr_plugins import open_network
from october import START, read, source
from support import save, stats


def period(name):
    start = stage.DATES[name]
    data = source if name == "oct" else stage.source_data
    suffix = {"earlier": "_20261121", "later": "_20261208", "oct": ""}[name]

    def tide(sid):
        return read(sid + "_tide" + suffix)

    def forcing(src, sid, q, a, b):
        if q == "water_level":
            return [(t, x) for t, x in tide(sid) if a <= t <= b]
        return data(src, sid, q, a, b)

    def run(loader):
        with patch.object(stage, "source_data", loader):
            d, info = stage.build("puget-sound", name, 0.025)
            m = open_network.simulate(d, every=3)
            return m, info

    main, info = run(data)
    astronomical, _ = run(forcing)
    assert np.array_equal(main["times"], astronomical["times"])
    ix = (main["times"] >= start) & (main["times"] < start + 14 * 86400)
    times = main["times"][ix]

    def observed(s):
        return stage.interpolate(
            data(
                "noaa-tides",
                s,
                "water_level",
                int(times[0]) - 3600,
                int(times[-1]) + 3600,
            ),
            times,
        )

    residual = observed("9444900") - stage.interpolate(tide("9444900"), times)
    by = {}
    for sid in stage.PS:
        y = observed(sid)
        table = stage.interpolate(tide(sid), times)
        raw = main["stations"][sid][ix]
        response = raw - astronomical["stations"][sid][ix]
        ok = np.isfinite(y + residual + table + raw + response)
        if ok.sum() < 0.85 * len(y):
            raise ValueError((sid, ok.sum()))
        by[sid] = {
            k: stats(y[ok], v[ok])
            for k, v in {
                "hydraulic": raw,
                "harmonic": table,
                "port_residual": table + residual,
                "propagated": table + response,
            }.items()
        }
        print(
            name,
            sid,
            [round(r["centered"] * 100, 2) for r in by[sid].values()],
            flush=True,
        )
    return {"scores": by, "forcing": info}


if __name__ == "__main__":
    with patch.dict(stage.DATES, oct=START):
        save("residual", {p: period(p) for p in ("earlier", "later", "oct")})
