"""UTC timing and approval support. Suppress every held-out magnitude until freeze."""

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from fetch_gates import A8, DEPOT, lock, put, sha

N = 14 * 96
TIME = 900
CLOCKS = {"primary": 90.0, "raw": 450.0, "inclusive": 90.0, "cleaned": 90.0}


def files():
    d = json.loads(Path("archive.json").read_bytes())
    assert d["identity"] == lock("archive.sha256")
    extra = json.loads(Path("outage.json").read_bytes())
    assert extra["identity"] == lock("outage.sha256")
    return [z for z in d["requests"] + extra["requests"] if z["parameter"]]


def unpack(r, reveal=False):
    data = (DEPOT / r["file"]).read_bytes()
    assert sha(data) == r["sha256"]
    z = json.loads(data)
    assert len(z["features"]) == r["rows"]
    start = int(datetime(r["year"], 7, 1, tzinfo=UTC).timestamp())
    records = {}
    flags = Counter()
    coordinates, ids = set(), set()
    duplicates = []
    for feature in z["features"]:
        p = feature["properties"]
        assert (
            p["parameter_code"] == r["parameter"]
            and p["monitoring_location_id"] == "USGS-" + r["site"]
        )
        assert p["unit_of_measure"] in r["codes"][r["parameter"]]
        ts = datetime.fromisoformat(p["time"])
        assert ts.tzinfo is not None
        t = ts.timestamp() - start
        assert 0 <= t <= 3 * N * TIME
        j = int(np.floor(t / TIME + 0.5))
        if j >= 3 * N:
            continue
        off = t - j * TIME
        ids.add(p["time_series_id"])
        coordinates.add(tuple(feature["geometry"]["coordinates"]))
        flag = p["approval_status"]
        qualifier = p.get("qualifier")
        flags[flag + " " + str(qualifier)] += 1
        if p.get("value") is None:
            continue
        if j in records:
            duplicates.append(j)
        number = float(p["value"]) if reveal else 0.0
        approved = flag == "Approved" and not qualifier
        eligible = flag in ("Approved", "Provisional")
        records[j] = (t, off, number, approved, eligible)
    excluded = set(duplicates)
    locations = sorted(coordinates)
    readings = np.full((3 * N, 5), np.nan)
    for j, v in records.items():
        if j not in excluded:
            readings[j] = v
    series = sorted(ids)
    timing = [v[1] for v in records.values()]
    return readings, {
        "raw_n": r["rows"],
        "flags": dict(flags),
        "locations": locations,
        "series": series,
        "units": r["codes"],
        "unique_bins": len(records) - len(excluded),
        "multiple_bins": len(excluded),
        "offset_range": [min(timing), max(timing)] if timing else [],
        "offset_histogram": dict(Counter(str(int(t)) for t in timing)),
    }


def selected(sample, variant="primary"):
    _t, o, y, eligible, flagged = sample.T
    clean = (flagged == 1.0) if variant == "inclusive" else (eligible == 1.0)
    valid = clean & (abs(o) <= CLOCKS[variant]) & np.isfinite(y)
    return np.where(valid, y, np.nan)


def counts(y):
    parts = []
    for block in np.split(y, 3):
        valid = np.flatnonzero(np.isfinite(block))
        gaps = np.diff(np.r_[-1, valid, N]) - 1
        parts.append(
            {
                "n": len(valid),
                "gap_bins": int(max(gaps)),
                "meets_support": bool(len(valid) >= 0.8 * N),
            }
        )
    return parts


def resolution(u):
    a = np.round(np.unique(u[np.isfinite(u)]), 6)
    if len(a) < 3:
        return None
    x = np.diff(a)
    return round(float(np.min(x[x > 1e-6])), 6)


def noise(u, increment):
    y = u[:N]
    v = (y[2:] + y[:-2]) * 0.5 - y[1:-1]
    v = v[np.isfinite(v)]
    if len(v) < 0.5 * N or increment is None:
        return None
    return max(increment, float(1.4826 * np.median(abs(v - np.median(v)))))


def suspect(u, scale):
    nan = np.zeros(len(u), dtype=bool)
    if not scale:
        return nan
    centre = 0.5 * (u[2:] + u[:-2])
    nan[1:-1] = (abs(u[1:-1] - centre) >= 6 * scale) & (
        abs(u[2:] - u[:-2]) <= 2 * scale
    )
    # Never use a post-launch observation to clean the last warm-up point.
    for j in (N, 2 * N):
        nan[j - 1 : j + 1] = False
    return nan


def sitekey(r):
    return r["site"] + "-" + r["parameter"]


def metadata(row):
    show = row["year"] == 2016
    array, r = unpack(row, show)
    series = r["series"]
    q = row["parameter"]
    unit = {"00010": "degC", "00095": "uS/cm", "00060": "ft^3/s"}[q]
    site = row["site"]
    expected = (-121.979722, 37.423611) if site == A8 else (-121.998333, 37.4400)
    if row["rows"]:
        assert len(series) >= 1 and r["units"] == {q: [unit]}
        for xy in r["locations"]:
            assert np.linalg.norm(np.array(xy[:2]) - expected) <= 0.005
    ok = len(series) == 1 and len(r["locations"]) == 1
    y = selected(array)
    variants = {k: counts(selected(array, k)) for k in ("primary", "raw", "inclusive")}
    detail = {"clock": r, "support": variants, "eligible": ok, "show_magnitude": show}
    if show:
        increment = resolution(y[:N])
        scale = noise(y, increment)
        cut = suspect(y, scale)
        detail["development"] = {
            "increment": increment,
            "threshold_scale": scale,
            "flagged": int(cut.sum()),
            "cleaned": counts(np.where(cut, np.nan, y)),
            "range": [np.nanmin(y), np.nanmax(y)] if np.isfinite(y).any() else None,
        }
    return detail


def main():
    identity = lock("clock.sha256")
    table = {}
    for r in files():
        key = sitekey(r)
        result = metadata(r)
        table.setdefault(key, {})[str(r["year"])] = result
        print(
            key,
            r["year"],
            result["eligible"],
            [a["n"] for a in result["support"]["primary"]],
            result["clock"]["offset_range"],
            result["clock"]["flags"],
        )
    put(Path("clock.json"), {"identity": identity, "records": table})


if __name__ == "__main__":
    main()
