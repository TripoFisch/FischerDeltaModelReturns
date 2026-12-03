"""Paired free/assimilated transport forecasts at a run's actual forecast origin.

python tools/validation/assimilation/forecast_origin.py REGION RUN STORE OUTPUT

The run must already contain the intended archived forecast forcing. This
script does not fetch inputs, alter the run or enable production assimilation.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

import h5py
import numpy as np

from fdmr_plugins.dsm2 import output, qual_driver
from fdmr_plugins.transport import CELL_LENGTH
from fdmr_plugins.transport.assimilate import Assimilation, snapshot
from fdmr_runner import assimilation as a, delta
from fdmr_store import Value


class Readings:
    def __init__(self, db):
        self.db = db

    def values(self, source, site, parameter, start, end):
        return [Value(*row) for row in self.db.execute(
            "SELECT o.t,o.value,o.qualifier FROM obs o JOIN series s ON s.id=o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? ORDER BY o.t",
            (source, site, parameter, start, end))]


def run(region, run_dir, store_path):
    cfg = delta.load(region)
    settings = a.settings(cfg)
    origin = int(datetime.strptime(run_dir.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    water, main = output.tidefile(run_dir), run_dir / "qual_ec.inp"
    grid = qual_driver.grid(water, CELL_LENGTH)
    with h5py.File(water, "r") as f:
        last = f["hydro/data/channel flow"].shape[0] - 1
    given, ge, miss = a.points(settings["stations"], grid, main)
    held, he, miss_h = a.points(settings["held_out"], grid, main)
    a.check_apart(given, ge, held, he)
    # Store's normal constructor migrates; use a read-only connection instead.
    store = Readings(sqlite3.connect(f"{store_path.resolve().as_uri()}?mode=ro", uri=True))
    store.db.execute("PRAGMA query_only=ON")
    store.db.execute("BEGIN")
    try:
        verification = a.observed(store, ge + he, grid, last)
        analysis_obs = a.observed(store, ge, grid, last, through=origin)
    finally:
        store.db.close()
    times = grid.t0 + grid.dt * np.arange(last + 1, dtype=np.int64)
    src = qual_driver.sources(main, grid, times, str(delta.DSM2_ROOT / "bin/dsstool"))
    def array_digest(values):
        return hashlib.sha256(np.asarray(values, dtype="<f8").tobytes()).hexdigest()

    input_hashes = {"analysis_observations": array_digest(analysis_obs),
                    "verification_observations": array_digest(verification)}
    for kind, arrays in (("concentration", src.conc), ("boundary", src.boundary)):
        for name, values in sorted(arrays.items(), key=lambda item: str(item[0])):
            input_hashes[f"{kind}:{name}"] = array_digest(values)
    first_t, c0 = qual_driver.qual_start(main)
    first, issue = qual_driver.record_of(grid, first_t), qual_driver.record_of(grid, origin)
    every, window = a.STEP // grid.dt, int(settings["window_h"] * 3600) // grid.dt
    branch = first + ((issue - window - every - first) // every) * every
    if branch < first:
        raise ValueError("insufficient spin-up before analysis window")
    snapshots = {}
    def keep(r, tr, *_):
        if r == branch:
            snapshots[r] = snapshot(tr)
    points = given + held
    print("Running free transport on archived forecast forcing", flush=True)
    rec, free, _, free_check = qual_driver.run(water, src, grid, first, last, points, c0,
                                              every=every, tally=keep)
    analysis = Assimilation(grid.net, given, analysis_obs, [issue], window, settings["length_m"],
        settings["error_ratio"], settings["space"], settings["min_share"], np.log(settings["max_factor"]),
        base=settings["base"])
    print("Running the paired analysis branch", flush=True)
    rb, corrected, _, check = qual_driver.run(water, src, grid, branch, last, points, c0,
        every=every, start=snapshot(snapshots[branch]), assimilate=analysis)
    indices = np.searchsorted(rec, rb)
    if not np.array_equal(rec[indices], rb):
        raise ValueError("free and analysis outputs are not on identical target records")
    dates = grid.t0 + rb * grid.dt
    scores = []
    for j, point in enumerate(points):
        rows = a.daily_errors(dates, corrected[:, j], free[indices, j], verification[rb, j], origin, 14,
                              settings["min_share"])
        scores.extend({"gauge": point[0], "group": "given" if j < len(given) else "held_out", **r} for r in rows)
    with water.open("rb") as stream:
        water_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"schema": 1, "origin": origin, "end": int(grid.t0 + last * grid.dt),
        "hydraulics": "DSM2 archived forecast run; tests transport initialization conditional on these flows",
        "run": str(run_dir), "tidefile_sha256": water_hash, "effective_inputs_sha256": input_hashes,
        "settings": {k: v for k, v in settings.items() if k not in ("stations", "held_out")},
        "given": [p[0] for p in given], "held_out": [p[0] for p in held], "not_placed": miss + miss_h,
        "analysis": analysis.log, "free_mass_check": free_check, "analysis_mass_check": check,
        "rows": scores, "held_out_by_day": a.summarise([r for r in scores if r["group"] == "held_out"], 14),
        "limitations": ["Single archived forecast origin; not an independent multi-event calibration.",
            "Pre-origin observations are their latest revisions; historical receipt times are unknown.",
            "Weather and other forcing limitations are inherited from the supplied run."]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "run_dir", "store", "output"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    result = run(args.region, args.run_dir, args.store)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result["held_out_by_day"], indent=2))
