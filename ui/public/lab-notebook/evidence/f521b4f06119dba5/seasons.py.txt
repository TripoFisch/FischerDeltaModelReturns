"""Seal historical river replays using only pre-start data and agency files."""
from collections import Counter
from contextlib import closing
import datetime as dt
import json
from pathlib import Path
import sys

import numpy as np
from fdmr_runner import contest
from agency import GROUPS, ROOT, TAGS
from pairs import series, digest
from pulse import projection, widths
from waves import PAIR_DIGEST, weights

H = 3600
DAY = 24*H
LAST_MONTHLY = 1796083200
NAMES = ("hold", "join", "change", "block", "daily", "restricted")


def station_id(db, source, site):
    row = db.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter='discharge'",
                     (source, site)).fetchone()
    if row is None or row[1] != "m3/s":
        raise ValueError("incorrect flow series")
    return row[0]


def initial(db, key, start, strict):
    """Use a conservative reporting delay even in the received subset."""
    rows = db.execute("""SELECT t,value,fetched_at FROM obs WHERE series_id=?
        AND t BETWEEN ? AND ? AND value IS NOT NULL ORDER BY t DESC""",
                      (key, start-6*H, start-2*H)).fetchall()
    for t, v, arrived in rows:
        if np.isfinite(v) and v >= 0. and (not strict or t <= arrived <= start):
            return dict(value=v, age=(start-t)/H, received=arrived <= start)
    return None


def extract(folder, issued, group, names, audit):
    tag = dt.datetime.fromtimestamp(issued, dt.timezone.utc).strftime("%Y%m%d%H")
    f = folder / f"{tag}_{group}.zip"
    row = json.loads(f.with_suffix(".json").read_bytes())
    assert row["issue"] == tag and row["group"] == group and row["url"] == ROOT + f.stem + "_csv_export.zip"
    if "error" in row:
        audit[f.stem] = row["error"]
        return {}
    assert issued <= row["modified"] <= issued+12*H
    assert row["sha256"] == digest(f) and row["bytes"] == f.stat().st_size
    audit[f.stem] = [row["modified"], row["sha256"]]
    return series(f.read_bytes(), tag, group, names)


def hourly(series_pair, start, min_days):
    if series_pair is None:
        return None
    times, values = series_pair
    if start not in times or not start+min_days*DAY <= times[-1] <= start+10*DAY:
        return None
    i = times.index(start)
    if set(np.diff(times[i:])) != {H}:
        return None
    x = np.asarray(values[i:], float)
    return x if np.isfinite(x).all() and np.min(x) >= 0 else None


def constrained(x, proposal, old=None):
    """Hold both endpoints and the volume of a complete or partial calendar day."""
    if len(x) <= 3 or np.ptp(x) == 0.:
        return x.copy()
    out = x.copy()
    lo, hi = np.full(len(x)-2, x.min()), np.full(len(x)-2, x.max())
    interior = x[1:-1]
    if old is not None:
        # The control is feasible everywhere, even when every earlier
        # estimate is on the same side, or a zero-flow constraint binds.
        lo = np.maximum(lo, np.minimum(interior, old[1:-1]))
        hi = np.minimum(hi, np.maximum(interior, old[1:-1]))
    if np.all(proposal == x):
        return out
    trial = proposal[1:-1]
    low, high = min(lo-trial), max(hi-trial)
    goal = interior.sum()
    for _ in range(60):
        shift = (low+high)*.5
        y = np.clip(trial+shift, lo, hi)
        if y.sum() < goal:
            low = shift
        else:
            high = shift
    out[1:-1] = y
    return out


def alternatives(held, raw, previous):
    t = np.arange(len(raw))
    prior = np.maximum(1.-t/24., 0.)
    gap = held - raw[0]
    change = np.maximum.accumulate(abs(raw - raw[0]))
    join = np.maximum(0., raw + gap*prior)
    x = np.maximum(0., raw + np.sign(gap) * np.maximum(abs(gap)*prior, abs(gap)-change))
    x[0] = held
    limit = min(len(previous), len(raw))
    earlier = held + previous[:limit] - previous[0]
    proposed = x.copy()
    for k in range(6, min(limit, len(raw)-6)):
        window = raw[[k-6, k, k+6]]-raw[0]
        w = weights(window[1], previous[k]-previous[0], (window.min(), window.max()))[2]
        proposed[k] = held + w*(x[k]-held)
    block, daily, restricted = x.copy(), x.copy(), x.copy()
    for i in range(1, limit, 48):
        end = min(limit, i+48)
        if end-i >= 4 and np.ptp(previous[i:end]) != 0:
            block[i:end] = projection(widths(t[i:end]), x[i:end], proposed[i:end])
    for i in range(0, limit-1, 24):
        sl = slice(i, min(i+25, limit))
        if np.ptp(previous[sl]) == 0.:
            continue
        daily[sl] = constrained(x[sl], proposed[sl])
        restricted[sl] = constrained(x[sl], proposed[sl], earlier[sl])
    result = dict(hold=np.full(len(raw), held), join=join, change=x,
                  block=block, daily=daily, restricted=restricted)
    w = widths(t)
    closure = {}
    for method in ("daily", "restricted"):
        y = result[method]
        assert np.array_equal(y[::24], x[::24]) and y[-1] == x[-1]
        residual = abs(w @ (y-x))/max(1.e-12, w @ x)
        assert residual <= 1.e-10
        closure[method] = float(residual)
    assert all(np.isfinite(y).all() and min(y) >= 0 for y in result.values())
    return {k: np.pad(y[1:], (0, 337-len(y)), mode="edge").tolist() for k, y in result.items()}, closure


def forecast(db, sites, folder, audit, counts):
    for tag in TAGS:
        day = dt.datetime.strptime(tag, "%Y%m%d").replace(tzinfo=dt.timezone.utc)
        start = int((day+dt.timedelta(days=1)).timestamp())
        strict = day.day != 8
        assert strict or start+14*DAY < LAST_MONTHLY
        for group in GROUPS:
            selected = [s for s in sites if s[2] == group]
            names = [s[3] for s in selected]
            inputs = [extract(folder, start-12*H-d*DAY, group, names, audit) for d in (0, 1)]
            for site, source, _, point in selected:
                kind = "received" if strict else "monthly"
                base = dict(start=start, site=site, point=point, source=source, cohort=kind)
                key = station_id(db, source, site)
                held = initial(db, key, start, strict)
                raw, old = [hourly(g.get(point), start, d) for d, g in zip((8, 7), inputs)]
                if raw is None or old is None or held is None:
                    reason = "guidance" if raw is None else "prior" if old is None else "gauge"
                    counts[kind+"_"+reason] += 1
                    yield dict(base, missing=reason)
                    continue
                alt, closure = alternatives(held["value"], raw, old)
                counts[kind+"_predicted"] += 1
                yield dict(base, initial=held, closure=closure, values=dict(cnrfc=raw[1:].tolist(), **alt))


def prepare(snapshot, pairing, folder, destination):
    assert digest(pairing) == PAIR_DIGEST
    records = [json.loads(s) for s in pairing.read_text().splitlines()]
    sites = sorted({tuple(r[k] for k in ("site", "source", "group", "point")) for r in records})
    assert len(sites) == 14 and {s[2] for s in sites} == set(GROUPS)
    audit, counts = {}, Counter()
    destination.mkdir()
    out = destination/"forecasts.jsonl"
    with closing(contest._read_only(snapshot.resolve())) as db, out.open("x") as f:
        for row in forecast(db, sites, folder, audit, counts):
            f.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")
    assert len(audit) == 168 and sum(counts.values()) == 210
    receipt = dict(files=audit, output=digest(out), counts=counts)
    (destination/"receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(counts, receipt["output"])


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
