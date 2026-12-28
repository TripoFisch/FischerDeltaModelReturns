"""Reproduce frozen water and sample the original channel on the same model clock."""
from pathlib import Path
from unittest.mock import patch
import json
import math
import sqlite3
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"assimilation"))
import forecast_origin as driver
from fdmr_plugins.transport.assimilate import Assimilation


class Coverage(Assimilation):
    """Hour coverage is a gate on paired observations, not an averaging weight."""

    def innovations(self, r):
        assert self.window % 12 == 0
        # Ask the regular implementation for each innovation and its existing
        # safety checks. Replace only the network-wide reading count test.
        minimum = self.min_share
        try:
            self.min_share = 0.
            d, info = super().innovations(r)
        finally:
            self.min_share = minimum
        for j, row in enumerate(info):
            hours = {(r-k)//12 for k, m in self.model.items()
                     if r-self.window < k <= r and np.isfinite(m[j])
                     and np.isfinite(self.observed[k, j])}
            if len(hours) < minimum * (self.window//12):
                info[j] = dict(name=row["name"], readings=row["readings"], left_out="too few hours")
                d[j] = np.nan
            info[j]["occupied_hours"] = len(hours)
        return d, info


def run(base, case):
    sparse = case == "nov19"
    archive = (HERE.parent/"bay_marsh_20261227/november.json" if sparse
               else HERE.parent/"bay_seasons_20261227"/(case+".json"))
    history = json.loads(archive.read_bytes())
    original = history if sparse else history["control"]
    start, end = history["origin"], history["end"]
    folder = "20261119T1200Z-asof" if sparse else "run"
    args = {} if sparse else dict(origin=start, end=end, warmup_days=7,
                                  conditional_observed_boundaries=True)
    old = driver.paired
    solver = driver.qual_driver.run
    tables, candidate, info = {}, {}, {}

    def paired(water, src, grid, first, last, initial, origin, settings, given, held, obs, verification):
        assert grid.dt == 300 and start == origin
        points = given + held
        targets = {name: j for j, (name, *_) in enumerate(points)
                   if name.endswith(("Port Chicago", "Mallard Island", "Collinsville"))}
        info["stations"] = {}
        for name, j in targets.items():
            _, c, x, *op = points[j]
            info["stations"][name] = dict(channel=int(grid.channel_ids[c]), x=float(x), operator=op,
                                            length=float(grid.net.length[c]),
                                            up=int(grid.node_ids[grid.net.up[c]]),
                                            down=int(grid.node_ids[grid.net.down[c]]))
        p = next(j for n, j in targets.items() if n.endswith("Port Chicago"))
        c = points[p][1]
        extra = [("sample"+str(k), c, float(grid.net.length[c])*k/4.) for k in range(5)]

        def sample(w, sources, g, f, l, stations, *a, **kw):
            if kw.get("assimilate") is None:
                return solver(w, sources, g, f, l, stations, *a, **kw)
            rb, y, state, budget = solver(w, sources, g, f, l, stations+extra, *a, **kw)
            t = grid.t0 + rb * grid.dt
            keep = t > origin
            tables["t"] = t[keep]
            tables["profile"] = y[keep, -5:]
            for name, j in targets.items():
                tables[name] = np.stack([y[keep, j], verification[rb[keep], j]], axis=1)
            for node, v in src.boundary.items():
                tables["node"+str(grid.node_ids[node])] = v[rb[keep]]
            return rb, y[:, :-5].copy(), state, budget

        inputs = water, src, grid, first, last, initial, origin, settings, given, held, obs, verification
        with patch.object(driver.qual_driver, "run", sample):
            ref = old(*inputs)
        assert ref["prediction_sha256"] == original["prediction_sha256"]
        with patch.object(driver, "Assimilation", Coverage):
            candidate.update(old(*inputs))
        return ref

    with patch.object(driver, "paired", paired):
        result = driver.run(base/"region", base/folder, base/"gauges.sqlite", "own", 21,
                            dsstool=base/"runtime/dsstool", **args)

    for k in ("own_water_sha256", "origin", "end", "region_sha256", "observation_store_sha256",
              "effective_inputs_sha256", "held_out"):
        assert result[k] == history[k], k
    for k in ("records", "free"):
        assert candidate["prediction_sha256"][k] == original["prediction_sha256"][k]
    assert candidate["pairing"]["identical_before_analysis"]
    assert candidate["pairing"]["analysis_observation_cutoff"] == start
    assert np.array_equal(tables["t"], np.arange(start+900, end+1, 900))
    with sqlite3.connect((base/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1", uri=True) as db:
        rows = db.execute("SELECT o.t, o.value, s.unit FROM obs o JOIN series s ON s.id=o.series_id "
                          "WHERE s.source='cdec' AND s.site='MRZ' AND s.parameter='specific_conductance' "
                          "AND o.t>? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t", (start, end)).fetchall()
    info["MRZ"] = dict(units=sorted(set(row[2] for row in rows)), samples=len(rows))
    tables["mrz"] = np.asarray([r[:2] for r in rows], dtype=float).reshape(-1, 2)
    np.savez_compressed(case+"-profile.npz", **tables)
    info["sha256"] = {f.name: driver.file_digest(f) for f in
                      [Path(__file__), archive, Path(driver.__file__), Path(case+"-profile.npz"),
                       Path(sys.modules[Assimilation.__module__].__file__)]}
    keys = ("rows", "analysis", "pairing", "prediction_sha256", "analysis_mass_check", "free_mass_check")
    info["candidate"] = {k: candidate[k] for k in keys}
    info["control"] = result["prediction_sha256"]
    info["water"] = result["own_water_sha256"]
    info["seconds"] = result.get("preparation", {}).get("seconds", {})
    Path(case+"-trial.json").write_text(json.dumps(info, allow_nan=False, indent=2)+"\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), sys.argv[2])
