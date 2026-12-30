"""Verification-only access. No model adjustment from target measurements."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
from audit import BANDS, summary
from fetch import DAYS, load, stamp
from freeze import CODES, CONFIG, FIELDS, MODES, connect, select, stations
from memory import ARCHIVE
from sources import wind


def measurements(db, cfg, field, start, end):
    if field != "east":
        rows, checks = select(db, cfg, field, start, end)
    else:
        rows = {}
        checks = {"rejected": 0, "duplicates": 0}
        for source in ("ghcnh", "nws", "ndbc"):
            if source not in cfg:
                continue
            only = {source: cfg[source]}
            speed, a = select(db, only, "wind_speed", start, end)
            direction, b = select(db, only, "wind_direction", start, end)
            checks["rejected"] += a["rejected"] + b["rejected"]
            for t in speed.keys() & direction.keys():
                assert speed[t][1] == direction[t][1] == source
                u = wind(speed[t][0], direction[t][0])[0]
                checks["duplicates"] += int(t in rows)
                rows[t] = (float(u), source, None)
    checks["raw_count"] = len(rows)
    checks["by_source"] = dict(Counter(x[1] for x in rows.values()))
    checks["bounds"] = [min(rows), max(rows)] if rows else []
    assert not rows or start < min(rows) <= max(rows) <= end
    return rows, checks


def match(rows, times, width):
    assert np.all(np.diff(times) > 2 * width)
    values = np.full(len(times), np.nan)
    offsets = []
    for x, t in enumerate(times):
        selected = [(k, row[0]) for k, row in rows.items() if abs(k - t) <= width]
        if selected:
            values[x] = median(v for _, v in selected)
            offsets.extend(abs(int(k - t)) for k, _ in selected)
    return values, {
        "reports": len(offsets),
        "matched": int(np.isfinite(values).sum()),
        "max_offset_s": max(offsets, default=None),
    }


def metric(y, p, wind_field=False):
    err = p - y
    assert np.isfinite(err).all() and len(err) > 0
    out = {"bias": float(err.mean()), "mae": float(abs(err).mean()), "rmse": float(np.sqrt(np.mean(err**2)))}
    if wind_field:
        out["direction_agreement"] = float(np.mean((y > 0) == (p > 0)))
    return out


def verification(db, folder, day, meta):
    packet = meta["runs"][day]
    issue = packet["issue"]
    with np.load(folder / (day + ".npz"), allow_pickle=False) as f:
        pred = {k: f[k] for k in f.files}
    digest = hashlib.sha256(
        b"".join(np.ascontiguousarray(pred[k], dtype="<f8").tobytes() for k in sorted(pred))
    ).hexdigest()
    assert digest == packet["fields_sha256"]
    times = pred["times"]
    hours = (times - issue) / 3600
    assert hours[0] > 0 and hours[-1] <= 336 and len(times) == 112 and np.all(np.diff(hours) == 3)
    report = {}
    for field in (*FIELDS, "east"):
        row = report[field] = {"availability": {}, "scores": {}}
        names = CODES[:3] if field == "cloud_cover" else CODES
        modes = MODES if field != "east" else ("center", "site")
        measured = {width: np.full((len(times), len(names)), np.nan) for width in (1800, 900)}
        for i, name in enumerate(names):
            records, receipt = measurements(db, stations()[name], field, issue, issue + 14 * 86400)
            for width, obs in measured.items():
                obs[:, i], receipt[str(width)] = match(records, times, width)
            row["availability"][name] = receipt
        for width, obs in measured.items():
            present = np.isfinite(obs)
            amps = present.sum(axis=1)
            enough = amps >= 2
            errors = row["scores"][str(width)] = {}
            for band, (lo, hi) in BANDS.items():
                in_band = (hours > lo) & (hours <= hi)
                group = errors[band] = {"possible": int(in_band.sum()), "sites": {}}
                for j, name in enumerate(names):
                    valid = in_band & present[:, j]
                    n = int(valid.sum())
                    slot = group["sites"][name] = {"n": n}
                    if n:
                        y = obs[valid, j]
                        for mode in modes:
                            arr = pred[field + "_" + mode]
                            slot[mode] = metric(y, arr[valid, j], field == "east")
                        if field != "east":
                            last = pred[field + "_hold"][j]
                            if np.isfinite(last):
                                slot["hold"] = metric(y, np.full_like(y, last))
                if field != "east" and (enough & in_band).any():
                    useful = enough & in_band
                    p = present[useful]

                    def departures(matrix, useful=useful, p=p):
                        v = matrix[useful]
                        bar = np.where(p, v, 0).sum(axis=1) / p.sum(axis=1)
                        return (v - bar[:, None])[p]

                    x = departures(obs)
                    group["contrasts"] = {
                        "n": len(x),
                        "times": int(useful.sum()),
                        **{k: metric(x, departures(pred[field + "_" + k])) for k in modes},
                    }
    return report


def run(folder, ref):
    frozen = load(folder / "forecasts.json")
    assert (
        stamp(CONFIG) == frozen["config_sha256"]
        and stamp(folder / "sources.json") == frozen["source_receipt"]
    )
    assert stamp(ref) == ARCHIVE and stamp(ref) != frozen["issue_archive"]
    db = connect(ref)
    try:
        cases = {d: verification(db, folder, d, frozen) for d in DAYS}
    finally:
        db.close()
    result = {
        "frozen_sha256": stamp(folder / "forecasts.json"),
        "verification_sha256": ARCHIVE,
        "cases": cases,
    }
    # The second file holds derived summaries only, keeping detailed receipts separate.
    (folder / "scores.json").write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n")
    (folder / "summary.json").write_text(json.dumps(summary(cases), indent=2, allow_nan=False) + "\n")
    print("Scored all frozen cases")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
