"""Route frozen agency guidance in the original Feather geometry, with an unseen outlet."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import model
from fdmr_runner import contest
from fdmr_runner.forecast import extend
from pairs import FORECASTS, DAY, series, digest, releases
from response import strict_snapshot
from offset import PAIR_DIGEST

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
CODES = {"GRL": "GRIC1", "11421000": "MRYC1"}
SITES = ("THA", "GRL", "11421000", "FSB")
H = 3600
STEP = 900
NOW = 4 * DAY // STEP
CLOCK = np.arange(-4 * DAY, 14 * DAY + STEP, STEP)
SHAPE = VAL / "river_budget" / "inputs" / "tributary_measurements.json"
RIVER = Path("regions/sf-bay-delta/feather.json")
SPEEDS = (1., .8, 1.25)


def geometry():
    assert digest(SHAPE) == "d5550b2cf31d2b8fb27058d2c551210edfc724e90aa34cfa7c68c1b89320d19d"
    assert digest(RIVER) == "3fb76b2ba9cbe0938e9e1db653fa84413e54e12f656dfdefd093e71e3412e569"
    data = json.loads(SHAPE.read_text())["stations"]["gridley_historical"]["measurements"]
    t, flow, area = np.array(data).T
    assert len(t) == 104 and t.max() < 915148800 and min(flow) > 0 and min(area) > 0
    power, scale = np.polyfit(np.log(flow), np.log(area), 1)
    # Width is immaterial to discharge in this area-only wave calculation.
    shape = model.ChannelShape(float(np.exp(scale)), float(power), 1., 0., 0., 0., len(t))
    return json.loads(RIVER.read_text()), shape


def retrieve(db, name, issue, until, retrospective):
    source = "usgs" if name == "11421000" else "cdec"
    quantity = "regulated_release" if name == "THA" else "discharge"
    key, unit = db.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
                           (source, name, quantity)).fetchone()
    assert unit == "m3/s"
    rows = db.execute("SELECT t,value FROM obs WHERE series_id=? AND t BETWEEN ? AND ? "
                      "AND value IS NOT NULL AND (? OR fetched_at<=?) ORDER BY t",
                      (key, issue - 4 * DAY, until, int(retrospective), issue)).fetchall()
    if not rows:
        return np.array([]), np.array([])
    times, flows = np.array(rows).T
    assert np.isfinite(flows).all() and max(times) <= until
    return times.astype(int), flows


def past(records, origin, cutoff):
    history, age = {}, {}
    for key in SITES:
        t, q = records[key]
        use = (t >= cutoff - 36 * H) & (t <= cutoff)
        if not use.any() or t[-1] > cutoff or t[-1] < cutoff - 6 * H or len(np.unique(t[use] // H)) < 20:
            return None, None
        age[key] = int(origin - t[-1])
        history[key] = np.interp(origin + CLOCK, t, q)
    return history, age


def profiles(history, guidance, origin):
    products = {}
    for site, point in CODES.items():
        if point not in guidance:
            return None
        times, q = guidance[point]
        if not times[0] <= origin < times[-1] or not np.all(np.diff(times) == H):
            return None
        timeline = origin + CLOCK
        raw = np.interp(timeline, times, q)
        available = [(float(v) if t <= times[-1] else None) for t, v in zip(timeline, raw)]
        joined, end = extend(history[site], available, NOW, len(CLOCK), DAY // STEP)
        assert end is not None
        signal = np.array(joined)
        assert np.isfinite(signal).all()
        products[site] = {"join": signal, "end": end, "guidance": raw}
        if site != "GRL":
            continue
        # Precisely the earlier change candidate on the finer solver grid.
        delta = history[site][NOW] - raw[NOW]
        h = CLOCK[NOW:] / DAY
        departure = np.maximum.accumulate(abs(raw[NOW:] - raw[NOW]))
        retained = np.maximum(np.maximum(0., 1. - h) * abs(delta), abs(delta) - departure)
        change = history[site].copy()
        change[NOW:] = np.maximum(0., raw[NOW:] + np.sign(delta) * retained)
        assert np.allclose(change[:NOW+1], history[site][:NOW+1])
        products[site]["change"] = change
    return products


def route(origin, source, geom, speed, with_outlet, past_only=False):
    river, shape = geom
    rows = []
    joins = []
    for site in ("THA", "GRL", "FSB"):
        if not with_outlet and site == "FSB":
            continue
        values = source[site][:NOW+1] if past_only else source[site]
        pos = river["gauges_m"].get(site, 0.)
        rows.append(model.GaugeRecord(pos, shape, values.tolist()))
    if not with_outlet:
        yuba = source["11421000"][:NOW+1] if past_only else source["11421000"]
        joins.append((river["tributary_joins_m"]["11421000"], yuba.tolist()))
    field = model.build(river["model_length_m"], rows, origin - 4 * DAY, STEP,
                        wave_scale=[speed] * (len(rows) - 1), inflows=joins)
    q = np.asarray(field.flow)
    assert np.isfinite(q).all() and q.min() > 0.
    f = min(range(len(field.elements)), key=lambda k: abs(field.elements[k].mid - river["gauges_m"]["FSB"]))
    return np.column_stack((q[:, 11], q[:, 12], q[:, f], q[:, -1]))


def last_day(origin, records, control):
    t, values = records["FSB"]
    measured = dict(zip(t, values))
    residual = []
    for i in range(NOW - DAY // STEP + 1, NOW + 1):
        target = origin + CLOCK[i]
        if target % H == 0 and target in measured:
            residual.append(measured[target] - control[i, 2])
    return float(np.median(residual)) if len(residual) >= 20 else None


def forecast(name, records, guidance, geom, folder, day, pub, issue, lag=0, expected=None):
    origin = int(day)
    source, age = past(records, origin, origin - lag)
    info = dict(name=name, origin=origin, pub=pub, source=issue, lag=lag)
    if source is None:
        return dict(info, excluded="thin or stale pre-start support")
    forcing = profiles(source, guidance, origin)
    if forcing is None:
        return dict(info, excluded="missing guidance")
    grl = forcing["GRL"]
    if expected:
        for when, results in expected:
            i = NOW + (when-origin)//STEP
            assert CLOCK[i] + origin == when
            np.testing.assert_allclose([grl[k][i] for k in ("join", "change")],
                                       [results[k] for k in ("join", "change")], atol=1.e-8)
    data = dict(times=origin + CLOCK[NOW+1:], guidance=grl["guidance"][NOW+1:],
                hold=[source[k][NOW] for k in ("GRL", "FSB")])
    for speed in SPEEDS:
        key = str(speed)
        background = route(origin, source, geom, speed, False, True)
        shift = last_day(origin, records, background)
        if shift is not None:
            data["residual_" + key] = np.array([shift])
        for method in ("join", "change"):
            path = dict(source, GRL=grl[method])
            fields = route(origin, path, geom, speed, True)[NOW+1:, :]
            path["11421000"] = forcing["11421000"]["join"]
            held_out = route(origin, path, geom, speed, False)[NOW+1:, :]
            data[method + "_" + key] = np.column_stack((fields, held_out[:, 2], held_out[:, 3]))
    output = folder / (name + ".npz")
    np.savez(output, **data)
    values = records["THA"]
    recent = values[1][values[0] >= origin - lag - 36 * H]
    return dict(info, ages=age, sha=digest(output), end=int(origin + CLOCK[grl["end"]]),
                release_range=float(np.ptp(recent)))


def december(args, db, gauges):
    assert digest(args.tracks) == FORECASTS
    assert digest(args.offset) == "46bbcee8097ad3032fe155430b913944f41c0be309dc2b56f50dff02bdbdb386"
    assert digest(args.pairs) == PAIR_DIGEST
    indices = {}
    for text in args.tracks.read_text().splitlines():
        r = json.loads(text)
        if r["site"] in SITES:
            indices[r["issue"], r["site"]] = r
    controls = {r["issue"]: r["values"] for text in args.offset.read_text().splitlines()
                if (r := json.loads(text))["site"] == "GRL"}
    published = releases(args.agency, {k: ("FeatherYuba", v) for k, v in CODES.items()})["FeatherYuba"]
    for text in args.pairs.read_text().splitlines():
        r = json.loads(text)
        if r["site"] != "GRL":
            continue
        t = r["issue"]
        known = {}
        for site in SITES:
            if site == "THA":
                known[site] = retrieve(gauges, site, t, t, False)
                continue
            ref = indices[t, site]
            times, vals = strict_snapshot(db, ref, Counter())
            assert times[-1] <= t and vals[-1] == ref["forecast"]["strict"][0]
            known[site] = times[times >= t - 4 * DAY], vals[times >= t - 4 * DAY]
        chosen = [x for x in published if x[-1] == r["sha"]]
        assert len(chosen) == 1 and max(chosen[0][:2]) <= t
        yield dict(name=str(t), records=known, guidance=chosen[0][2], day=t, pub=r["pub"],
                   issue=chosen[0][0], expected=controls[t])


def summer(directory, gauges):
    old = VAL / "bay_gridley_boundary_20261229/issued-2026.json"
    receipts = json.loads(old.read_text())
    for tag in ("20260526", "20260609", "20260701", "20260803"):
        item = receipts[tag + "-det"]
        path = directory / (tag + ".zip")
        assert digest(path) == item["sha256"]
        start = int(datetime.strptime(tag, "%Y%m%d").replace(hour=8, tzinfo=timezone.utc).timestamp())
        stamp = start - 20 * H
        if not item.get("modified") or not stamp < item["modified"] < start:
            for delay in (6, 20):
                yield dict(name=tag + "-" + str(delay), day=start, pub=start, issue=stamp,
                           lag=delay*H, excluded="source revision unavailable before start",
                           modified=item.get("modified"))
            continue
        file_tag = datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y%m%d%H")
        given = series(path.read_bytes(), file_tag, "FeatherYuba", CODES.values())
        for delay in (6, 20):
            lag = delay * H
            records = {s: retrieve(gauges, s, start, start - lag, True) for s in SITES}
            yield dict(name=tag + "-" + str(delay), records=records, guidance=given,
                       day=start, pub=start, issue=stamp, lag=lag)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("pairs", "agency", "tracks", "offset", "ledger", "observations", "summer", "destination"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    args.destination.mkdir()
    geo = geometry()
    report = dict(inputs={}, runs=[])
    for path in (RIVER, SHAPE, Path(model.__file__)):
        report["inputs"][path.name] = digest(path)
    with closing(contest._read_only(args.ledger.resolve())) as db, closing(
            contest._read_only(args.observations.resolve())) as store:
        for cases in (december(args, db, store), summer(args.summer, store)):
            for trial in cases:
                if "excluded" in trial:
                    row = dict(trial, origin=trial["day"])
                else:
                    row = forecast(**trial, geom=geo, folder=args.destination)
                report["runs"].append(row)
                print(row["name"], row.get("excluded", "computed"), flush=True)
    (args.destination / "receipt.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
