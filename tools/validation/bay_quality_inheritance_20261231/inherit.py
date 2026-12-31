"""Test local tidal histories against issued Bay forecasts. Sealed inputs only."""
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_quality_tail_20261231 import tail  # noqa: E402
from fdmr_runner.baselines import harmonics  # noqa: E402

paired, score = tail.paired, tail.score
DAY, HOUR = score.DAY, tail.HOUR
NAMES = ("issued", "source", "earlierHold", "local", "shift", "background", "blend")


def unpack(state, pub, origin, units):
    if not (state["schema"] == 1 and state["unit"] == units and state["relation"] is None
            and 0 < state["origin"] <= state["captured_at"] <= pub < origin):
        raise ValueError("Wrong quantity, time or receipt")
    b = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    if hashlib.sha256(b).hexdigest() != state["history_sha256"]:
        raise ValueError("History integrity failure")
    data = json.loads(b)
    if data["unit"] != units or len(data["rows"]) != state["history_count"]:
        raise ValueError("Unexpected unit or count")
    times, values = [], []
    previous = 0
    for t, v, _, receipt in data["rows"]:
        if not (previous < t <= state["origin"] and np.isfinite(v) and 0 < receipt <= state["captured_at"]):
            raise ValueError("Unexpected input row")
        previous = t
        if t >= origin - 14 * DAY and receipt >= t:
            times.append(t)
            values.append(v)
    return np.asarray(times, dtype=np.int64), np.asarray(values)


def history(db, key, cycle):
    snap = db.execute(
        "SELECT b.state,r.published FROM baseline_snapshots b JOIN publication_receipts r "
        "USING (cycle,kind) JOIN points p ON p.id=b.point WHERE b.kind='live' AND p.reach='bay' "
        "AND p.source=? AND p.site=? AND p.parameter=? AND p.relation IS NULL AND r.published<? "
        "AND r.published>=? ORDER BY r.published DESC,b.cycle DESC,p.id DESC LIMIT 1",
        (key.source, key.id, key.parameter, cycle, cycle - DAY)).fetchone()
    if snap:
        return unpack(json.loads(snap[0]), snap[1], cycle, score.BANDS[key.parameter][1])
    return np.array([]), np.array([])


def corrections(times, values, origin, anchor, track, targets):
    if (len(times) < 96 or times[-1] - times[0] < 7 * DAY or times[-1] < origin - 6*HOUR
            or times[-1] >= origin):
        return None
    recent = times >= origin - 25 * HOUR
    if recent.sum() < 12 or np.ptp(times[recent]) < 18 * HOUR:
        return None
    design = harmonics(times - origin)
    fit, _, rank, singular = np.linalg.lstsq(design, values, rcond=None)
    if rank != design.shape[1] or singular[-1] < singular[0] / 1e6:
        return None
    residual = values - design @ fit
    variance = float(np.var(values))
    strength = np.clip(1 - np.var(residual)/variance, 0, 1) if variance > 1e-12 else 0.
    local = harmonics(targets - origin) @ fit
    centered = float(np.mean(residual[recent]))
    background = fit[0] + centered
    elapsed = (targets - anchor)/HOUR
    w = np.clip(elapsed/6, 0, 1)
    source = tail.extend(track, elapsed)[:, -1]
    source_fit = np.linalg.lstsq(tail.memory.design(np.arange(-25., 1.)), track, rcond=None)[0]
    limits = values.min(), values.max()

    def blend_in(field):
        return track[-1] + w * (np.clip(field, *limits) - track[-1])

    trial = blend_in(local + centered)
    inherited = blend_in(np.clip(tail.memory.design(elapsed) @ source_fit, track.min(), track.max())
                         + background - source_fit[0])
    joined = source + strength * (trial - source)
    return np.column_stack([source, np.full_like(source, values[-1]), blend_in(local),
                            trial, inherited, joined])


def samples(store, counts):
    candidates = score.entries(store, score.BAY, tail.END - 30 * DAY, tail.END, set(), Counter())
    with closing(score.contest._read_only(store / "ledger/sf-bay-delta.sqlite")) as db:
        for key, offer in candidates:
            if (key.reach != "bay" or key.parameter not in (paired.T, paired.S) or key.role != "gauge"
                    or offer.pub + 14*DAY > tail.END or {s.day for s in offer.samples} != paired.DAYS):
                continue
            last = tail.cutoff(db, offer.cycle)
            initial = tail.issued(db, key, offer, last) if last else None
            if initial is None:
                counts["noTrack"] += 1
                continue
            anchor, values, hold = initial
            selected = [s for s in offer.samples if s.day >= 3 and s.target > last]
            target = np.array([s.target for s in selected])
            earlier = history(db, key, offer.cycle)
            fields = corrections(*earlier, offer.cycle, anchor, values, target)
            if fields is None:
                counts["insufficient"] += 1
            else:
                counts["eligible"] += 1
            for i, s in enumerate(selected):
                errors = np.full(len(NAMES), s.error)
                if fields is not None:
                    errors[1:] = fields[i] - s.observed
                yield key, s, errors, hold, fields is not None


def metric(rows):
    n = len(rows)
    if not rows:
        return dict(n=0)
    errors = np.stack([r[2] for r in rows])
    recorded = np.array([r[3] if r[3] is not None else np.nan for r in rows])
    y = np.array([r[1].observed for r in rows])
    ok = np.isfinite(recorded)
    result = dict(n=n, nEligible=sum(r[4] for r in rows), nHold=int(ok.sum()))

    def rmse(e):
        return dict(zip(NAMES, np.sqrt(np.mean(e**2, axis=0)).tolist()))

    result["rmse"] = rmse(errors)
    if ok.any():
        result["sameHold"] = float(np.sqrt(np.mean((recorded[ok] - y[ok])**2)))
        result["onSameHold"] = rmse(errors[ok])
    if all(r[0].id == "SCQC1" and r[0].parameter == paired.T for r in rows):
        a, b = paired.read_limits()[paired.T]
        actual = (a <= y[:, None]) & (y[:, None] <= b)
        sim = y[:, None] + errors
        offered = (a <= sim) & (sim <= b)
        result["extra"] = dict(zip(NAMES, np.sum(~actual & offered, axis=0).tolist()))
        result["misses"] = dict(zip(NAMES, np.sum(actual & ~offered, axis=0).tolist()))
    return result


def summarize(rows):
    stations, days, unique = defaultdict(list), defaultdict(list), {}
    times = sorted({r[1].issued for r in rows})
    if not times:
        return dict(total=dict(n=0))
    cut = times[len(times)//2]
    for row in sorted(rows, key=lambda r: r[1].issued):
        site, sample, *_ = row
        stations[site.source + "/" + site.id].append(row)
        days[sample.day].append(row)
        unique.setdefault((site.source, site.id, sample.t), row)
    return dict(total=metric(rows), issues=len(times), earliest=metric(list(unique.values())),
                sites={k: metric(v) for k, v in sorted(stations.items())},
                days={k: metric(v) for k, v in sorted(days.items())},
                earlier=metric([r for r in rows if r[1].issued < cut]),
                later=metric([r for r in rows if r[1].issued >= cut]))


def main(store, output):
    audit = Counter()
    raw = list(samples(store, audit))
    result = dict(audit=audit)
    for what in (paired.T, paired.S):
        rows = [r for r in raw if r[0].parameter == what]
        result[what] = dict(eligible=summarize([r for r in rows if r[4]]), fallback=summarize(rows))
        print(what, result[what]["eligible"]["total"])
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
