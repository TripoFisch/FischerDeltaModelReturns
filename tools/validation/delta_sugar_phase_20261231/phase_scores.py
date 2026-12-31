"""Reconcile the recovered levels with same-clock measurements and flow."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from pathlib import Path

import numpy as np

from gauge_levels import CASES, GAUGES, HERE, SUGAR, digest, field, read, require, write
from library import series
from tidefit import lag, level_score, signed_timing
from versus import observations, records
from entrance import FOOT


def rollup(rows):
    totals = {}
    for site in (*GAUGES, "all"):
        valid = [r for r in rows if r["qualified"] and (site == "all" or site == r["station"])]
        grouped = defaultdict(dict)
        for r in valid:
            grouped[(r["case"], r["station"])][r["method"]] = r
        if not grouped:
            continue
        summary = totals[site] = dict(starts=len(grouped), records=sum(x["sturgeon"]["n"] for x in grouped.values()))
        for key in ("rms_ft", "demeaned_ft"):
            output = summary[key] = {}
            for compare in ("dsm2", "hold", "dsm2_ends"):
                own = "sturgeon_ends" if compare == "dsm2_ends" else "sturgeon"
                pairs = np.array([[x[own][key], x[compare][key]] for x in grouped.values() if compare in x])
                if not len(pairs):
                    continue
                a, b = pairs.T
                output[compare] = dict(n=len(a), sturgeon=float(a.mean()), reference=float(b.mean()),
                                       wins=int((a < b).sum()), wins5=int((a < .95 * b).sum()),
                                       losses5=int((a > 1.05*b).sum()))
    return totals


def paired_signals(previous, stage, case, registry, meta, water):
    prior, predictions = records(previous, case)
    require(meta["targets"] == prior["targets"] and meta["issue"] == prior["issue"] and
            meta["end"] == prior["end"], "times")
    path = stage / case / "levels.npz"
    require(meta["sha256"] == digest(path), "changed model record")
    with np.load(path) as z:
        estimates = {k: z[k] for k in z.files}
    np.testing.assert_array_equal(predictions["sturgeon"]["time"], estimates["times"])
    checks = {}
    heights = {}
    rows = []
    for site in GAUGES:
        obs, hold, log = field(previous, stage / "readings", registry, case, site, meta)
        checks[site] = log
        models = {}
        for name in ("sturgeon", "dsm2", "sturgeon_ends", "dsm2_ends"):
            models[name] = estimates[site + "_" + name]
        if hold is not None:
            models["hold"] = np.full(len(obs), hold)
        for name, values in models.items():
            require(np.isfinite(values).all(), "non-finite model result")
            rows.append(dict(station=site, case=case, method=name, **level_score(obs, values)))
        heights[site] = dict(observed=obs, sturgeon=models["sturgeon"], dsm2=models["dsm2"])
    cdec = observations(previous / "observations", case, meta)
    # Use the same SGA acceptance set as the prior trial.
    np.testing.assert_array_equal(heights["SGA"]["observed"], cdec[1][0])
    q_obs = cdec[20][0]
    q_alt = water[case][20][0]
    own = predictions["sturgeon"]["flow"] / FOOT**3
    dsm = predictions["dsm2"]["flow"]
    flow = dict(observed=q_obs, sturgeon=own, dsm2=dsm)
    individual = {station: lag(group) for station, group in heights.items()}
    individual["flow"] = lag(flow, True)
    conditions = {}
    panel = {k: heights[k] for k in ("SGA", "OLD", "ORX")}
    for mode in ("full", "single", "hourly"):
        conditions[mode] = signed_timing(dict(panel, flow=flow), mode)
    pulse = dict(observed=q_obs, sturgeon=estimates["instant_sturgeon"], dsm2=estimates["instant_dsm2"])
    conditions["instant"] = signed_timing(dict(panel, flow=pulse), "full")
    wdl = dict(observed=q_alt, sturgeon=own, dsm2=dsm)
    verify = read(SUGAR / "coverage.json")["starts"][case]["wdl_clock"]["verified"]
    require(verify, "unsupported secondary clock")
    conditions["reviewed_flow"] = signed_timing(dict(panel, flow=wdl), "full")
    return rows, dict(checks=checks, stations=individual, common=conditions)


def run(previous, stage, out):
    locked = read(HERE / "levels-lock.json")
    require(locked == read(stage / "levels-lock.json"), "changed historical lock")
    readings = read(HERE / "level-sources.json")
    require(readings == read(stage / "readings/level-sources.json"), "changed station lock")
    require(readings["seal"] == digest(HERE / "levels-lock.json") and
            all(r["received"] > locked["sealed"] for r in readings["responses"].values()), "retrieval order")
    require(read(previous / "wdl/library.json") == read(SUGAR / "library.json"), "unexpected WDL")
    water, _ = series(previous / "wdl")
    combined = []
    detail = {}
    for case in CASES:
        rows, detail[case] = paired_signals(previous, stage, case, readings, locked["runs"][case], water)
        combined.extend(rows)
    totals = rollup(combined)
    out.mkdir(exist_ok=False)
    with (out / "heights.csv").open("x", newline="") as f:
        columns = list(dict.fromkeys(k for row in combined for k in row))
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(combined)
    write(out / "heights.json", totals)
    write(out / "phase.json", detail)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for item in ("previous", "stage", "out"):
        p.add_argument(item, type=Path)
    run(**vars(p.parse_args()))
