"""Forecast-only alternatives to a constant water-quality extension."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
from pathlib import Path
import json
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_thermal_memory_20261231 import memory  # noqa: E402
from fdmr_runner import baseline_archive  # noqa: E402

paired, score = memory.paired, memory.score
NAMES = ("issued", "mean", "solar", "lunar", "harmonic")
HOUR = 3600
END = int(datetime.fromisoformat("2026-12-31T00:00:00Z").timestamp())


def extend(track, ahead):
    """Hourly source values through zero and elapsed target times in hours."""
    x = np.arange(-25., 1.)
    track = np.asarray(track, float)
    assert track.shape == x.shape and np.all(np.isfinite(track))
    ahead = np.asarray(ahead, float)
    assert np.all(ahead >= 0)
    fit = np.linalg.lstsq(memory.design(x), track, rcond=None)[0]
    prediction = np.column_stack((
        np.full_like(ahead, np.mean(track[1:])),
        np.interp(-np.mod(-ahead, 24.), x, track),
        np.interp(-np.mod(-ahead, 24.8412), x, track),
        np.clip(memory.design(ahead) @ fit, track.min(), track.max())))
    return track[-1] + np.minimum(ahead[:, None] / 6, 1) * (prediction - track[-1])


def cutoff(db, cycle):
    made, = db.execute("SELECT made FROM cycles WHERE kind='live' AND cycle=?", (cycle,)).fetchone()
    meta = score.ledger._made(made)
    bay, = [r for r in meta["reaches"] if r["id"] == "bay"]
    if "extension_from" not in bay:
        return None
    boundary = int(datetime.fromisoformat(bay["extension_from"]).timestamp()) - HOUR
    if bay.get("source_native_through"):
        assert boundary == int(datetime.fromisoformat(bay["source_native_through"]).timestamp())
    return boundary


def issued(db, key, offer, last):
    rows = db.execute(
        "SELECT point,t,value FROM predictions JOIN points ON points.id=point WHERE cycle=? "
        "AND kind='live' AND reach=? AND parameter=? AND points.source IS NOT NULL "
        "AND points.source=? AND site=? AND t<=? ORDER BY t",
        (offer.cycle, key.reach, key.parameter, key.source, key.id, last)).fetchall()
    if len(rows) < 26:
        return None
    ids, times, values = map(np.array, zip(*rows[-26:]))
    if len(set(ids)) != 1 or not np.all(np.diff(times) == HOUR) or not np.all(np.isfinite(values)):
        return None
    pid = int(ids[0])
    snap = db.execute("SELECT state FROM baseline_snapshots WHERE cycle=? AND kind='live' AND point=?",
                      (offer.cycle, pid)).fetchone()
    hold = None
    if snap:
        hold = baseline_archive.predict(json.loads(snap[0]), int(times[-1] + 3*score.DAY), offer.pub)[0]
    return int(times[-1]), values, hold


def series(store, audit):
    inventory = set()
    candidates = score.entries(store, score.BAY, END - 30 * score.DAY, END, inventory, Counter())
    with closing(score.contest._read_only(store / "ledger/sf-bay-delta.sqlite")) as db:
        for key, offer in candidates:
            if (key.reach != "bay" or key.parameter not in (paired.T, paired.S) or key.role != "gauge"
                    or offer.pub + 14 * score.DAY > END or {s.day for s in offer.samples} != paired.DAYS):
                continue
            audit["mature"] += 1
            last = cutoff(db, offer.cycle)
            track = issued(db, key, offer, last) if last else None
            if track is None:
                audit["noTrack"] += 1
                continue
            anchor, values, hold = track
            assert anchor <= last < anchor + HOUR
            selected = [s for s in offer.samples if s.day >= 3 and s.target > last]
            if not selected:
                audit["noLaterTarget"] += 1
                continue
            proposed = extend(values, [(s.target - anchor) / HOUR for s in selected])
            audit["used"] += 1
            for i, s in enumerate(selected):
                err = np.r_[s.error, proposed[i] - s.observed]
                yield key, s, err, hold


def stats(rows):
    n = len(rows)
    if not n:
        return dict(n=0)
    err = np.stack([r[2] for r in rows])
    held = np.array([r[3] if r[3] is not None else np.nan for r in rows], float)
    measured = np.array([r[1].observed for r in rows])
    predicted = measured[:, None] + err
    ok = np.isfinite(held)
    def rmse(e):
        return dict(zip(NAMES, np.sqrt(np.mean(e**2, axis=0)).tolist()))
    result = dict(n=n, nTimes=len({(k.source, k.id, s.t) for k, s, *_ in rows}),
                  rmse=rmse(err), nHold=int(ok.sum()))
    if ok.any():
        result["onHold"] = rmse(err[ok])
        result["hold"] = float(np.sqrt(np.mean((held[ok] - measured[ok])**2)))
    if all(k.id == "SCQC1" and k.parameter == paired.T for k, *_ in rows):
        a, b = paired.read_limits()[paired.T]
        inside = (a <= measured[:, None]) & (measured[:, None] <= b)
        flag = (a <= predicted) & (predicted <= b)
        result["extra"] = dict(zip(NAMES, np.sum(~inside & flag, axis=0).tolist()))
        result["misses"] = dict(zip(NAMES, np.sum(inside & ~flag, axis=0).tolist()))
    return result


def summarize(rows):
    sites, days, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in rows:
        key, s, *_ = row
        sites[key.source + "/" + key.id].append(row)
        days[s.day].append(row)
        groups[(key.source, key.id, s.issued)].append(s.error + s.observed)
    times = sorted({r[1].issued for r in rows})
    spans = [float(np.ptp(v)) for v in groups.values()]
    cut = times[len(times)//2]
    return dict(total=stats(rows), issues=len(times), tracks=len(spans),
                constant=sum(v < 1e-6 for v in spans), maxSpan=max(spans),
                sites={n: stats(v) for n, v in sorted(sites.items())},
                days={n: stats(v) for n, v in sorted(days.items())},
                earlier=stats([r for r in rows if r[1].issued < cut]),
                later=stats([r for r in rows if r[1].issued >= cut]))


def main(store, output):
    audit = Counter()
    raw = list(series(store, audit))
    result = dict(audit=audit)
    for what in (paired.T, paired.S):
        result[what] = summarize([r for r in raw if r[0].parameter == what])
        print(what, result[what]["total"]["rmse"])
    print(audit)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
