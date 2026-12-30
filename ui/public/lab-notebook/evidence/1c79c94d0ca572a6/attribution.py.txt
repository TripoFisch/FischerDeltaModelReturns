"""Future-informed thermal attribution. Never attach these results to an issued cycle."""
from collections import defaultdict
import json
import hashlib
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

import numpy as np

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing import heat
from fdmr_runner import delta
from fdmr_store import Value
from read_thermometers import ARCHIVE, END, ISSUE, ROOT, STEP, digest

sys.path.insert(0, str(ROOT / "tools/validation/delta_quality_paths_20261230"))
from extract import inputs
from trials import bulk

UNITS = dict(air_temperature="degC", dew_point="degC", wind_speed="m/s", cloud_cover="1", air_pressure="hPa")


class Weather:
    def __init__(self, path):
        if digest(path) != ARCHIVE:
            raise ValueError("Only use the November reference archive")
        self.db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
        self.counts = defaultdict(dict)
        self.grid_support = defaultdict(list)
        self.grid = delta.on_grid

    def values(self, source, station, key, t0, t1, present=False):
        if key not in UNITS or source not in {"ghcnh", "nws", "ndbc"} or t1 > END+1:
            raise ValueError("Observed weather only")
        self.key = key
        rows = []
        for t, x, flag, unit in self.db.execute(
                "SELECT o.t,o.value,o.qualifier,s.unit FROM obs o JOIN series s ON s.id=o.series_id "
                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? ORDER BY o.t",
                (source, station, key, t0, t1)):
            if unit != UNITS[key]:
                raise ValueError(f"Unexpected {key} unit {unit}")
            if x is not None and np.isfinite(x):
                rows.append(Value(t, x, flag))
        actual = [v for v in rows if v.t > ISSUE]
        self.counts[key][source+"-"+station] = len(actual)
        return rows

    def on_grid(self, pts, start, step, count, **kwargs):
        out = self.grid(pts, start, step, count, **kwargs)
        exact = {t for t, _ in pts}
        self.grid_support[self.key].append(np.array([0 if v is None else 2 if start+i*step in exact else 1
                                                    for i, v in enumerate(out) if start+i*step > ISSUE]))
        return out


def change_weather(data, path, config):
    store = Weather(path)
    n = (END - data["start"]) // STEP + 1
    i = (ISSUE - data["start"]) // STEP + 1
    assert data["step"] == STEP and data["issue"] == ISSUE
    try:
        with patch.object(delta, "on_grid", store.on_grid):
            measured, _ = delta.weather(store, config, data["start"], n, END, use_forecast=False)
    finally:
        store.db.close()
    receipt = {}
    for key, values in data["weather"].items():
        support = np.max(store.grid_support[key], axis=0)
        if not np.any(support):
            raise ValueError("No post-issue support for " + key)
        future = measured[key][i:n]
        assert len(future) == len(support) == (END-ISSUE)//STEP and np.isfinite(future).all()
        receipt[key] = dict(unit=UNITS[key], source_rows=store.counts[key],
                            exact=int((support==2).sum()), interpolated=int((support==1).sum()),
                            gaps_or_extension=int((support==0).sum()),
                            held_mean=float(np.mean(values[i:n])), replacement_mean=float(np.mean(future)),
                            replacement_sha256=hashlib.sha256(np.asarray(future, dtype="<f8").tobytes()).hexdigest())
        values[i:n] = future
    return receipt


def run(work, base, observations, out, mode):
    if mode not in ("original-held", "original-observed", "lake-held", "lake-observed"):
        raise ValueError("Unknown mode")
    g, water, geometry, data = inputs(work, base)
    cfg = delta.load(ROOT/"regions/sf-bay-delta")
    clock = oq.clock_of(g, water)
    assert clock[-1] == END
    times = clock[clock % STEP == 0]
    # Keep all boundary inputs, including the air-derived temperature of agricultural drains, fixed.
    src, init, surface = oq.forcing(data, cfg, "temperature", g, clock)
    wx = {}
    if mode.endswith("-observed"):
        wx = change_weather(data, observations, cfg["temperature"])
        _, _, surface = oq.forcing(data, cfg, "temperature", g, clock)
    original_flux = heat.net_flux
    try:
        if mode.startswith("lake-"):
            bulk(surface, data, clock, .0014, .001)
        layer, budget = oq.carry("temperature", g, water, times, geometry, (src, init, surface), first=1)
    finally:
        heat.net_flux = original_flux
    signature = hashlib.sha256(layer.channels[times <= ISSUE].astype("<f4").tobytes()).hexdigest()
    np.savez(out/(mode+".npz"), times=times, channels=layer.channels)
    print(json.dumps(dict(mode=mode, weather=wx, budget=budget, prior_sha256=signature), indent=2, allow_nan=False))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
