"""Forecast station concentrations with verified nominal-start histories.

Input contains the paired immutable candidate attempts. Never open the later
verification database until the output and its digest are fixed.
"""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import zlib

import numpy as np
from fdmr_runner import baselines, contest
from memory import tidal, smooth
from predict import DAY, archive
from vintage import vintage


def infer(db, row, counts):
    start, pub, kind = row["issue"], row["pub"], row["kind"]
    state, recorded, receipt = db.execute(
        "SELECT state,recorded,published FROM baseline_snapshots "
        "JOIN cycles USING(cycle,kind) JOIN publication_receipts USING(cycle,kind) "
        "WHERE cycle=? AND kind=? AND point=?", (start, kind, row["pid"])).fetchone()
    state = json.loads(state)
    assert receipt == pub and state["history_sha256"] == row["frozen"]
    assert archive(state, start, recorded, pub) is not None
    raw = json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))["rows"]
    ts, observed = vintage(db, row, raw, counts)
    if len(ts) < 100 or ts[-1] - ts[0] < 7 * DAY or start - ts[-1] > 21600:
        counts["unsupported"] += 1
        return
    assert ts[-1] <= start and np.all(np.diff(ts) > 0)
    fit = baselines.fit_tide(ts, observed, start)
    if fit is None:
        counts["no_fit"] += 1
        return
    q = dict(db.execute("SELECT t,value FROM predictions WHERE cycle=? AND kind=? AND point=? "
                        "AND t>=? AND t<=? ORDER BY t", (start,kind,row["pid"],start,pub+14*DAY)))
    axis = [s for s in q if s <= pub or s in row["targets"]]
    h = (np.array(axis)-start)/3600
    later = np.array(axis) > pub
    assert axis[0] == start and np.array(axis)[later].tolist() == row["targets"]
    trajectory = np.array([q[t] for t in axis])
    t = (ts - start) / 3600
    strict = dict(state, harmonic_coefficients=fit[0].tolist())
    residual = observed - tidal(strict, t)
    recent = residual[t >= -25]
    prior = residual[(t >= -50) & (t < -25)]
    if len(recent) < 3 or len(prior) < 3:
        counts["gap"] += 1
        return
    level = np.median(recent)
    harmonic = level + tidal(strict, h)
    data_change = (level - np.median(prior)) * -np.expm1(-h/25.)
    low, high = np.quantile(observed, [.1, .9])
    slow = smooth(h, trajectory)
    trend = min(1., (high-low) / max(1e-8, np.ptp(trajectory))) * (slow - slow[0])
    week = t >= -7*24
    weight = np.clip(np.var(residual[week])/max(1e-12, np.var(observed[week])), 0., 1.)
    candidates = dict(strictTrend=harmonic+trend, tide=harmonic, slope=harmonic+data_change,
                      damped=harmonic+trend*weight)
    forecast = {k: v for k,v in row["forecast"].items() if k in ("DSM2","issued")}
    forecast["hold"] = [float(observed[-1])] * later.sum()
    for name, values in candidates.items():
        forecast[name] = np.maximum(0, values[later]).tolist()
    assert np.allclose(forecast["strictTrend"], row["forecast"]["nominal"], atol=1e-9, rtol=0)
    assert forecast["hold"] == row["forecast"]["nominalHold"]
    counts["eligible"] += 1
    return dict(row, age=int(start-ts[-1]), limits=[low,high], forecast=forecast, weight=float(weight))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("vintage_predictions", type=Path)
    p.add_argument("forecast", type=Path)
    args = p.parse_args()
    counts = Counter()
    with closing(contest._read_only(args.ledger)) as db, args.forecast.open("x") as out:
        for line in args.vintage_predictions.read_text().splitlines():
            forecast = infer(db, json.loads(line), counts)
            if forecast:
                out.write(json.dumps(forecast, separators=(",",":"), allow_nan=False)+"\n")
    print(counts, hashlib.sha256(args.forecast.read_bytes()).hexdigest())


if __name__=="__main__":
    main()
