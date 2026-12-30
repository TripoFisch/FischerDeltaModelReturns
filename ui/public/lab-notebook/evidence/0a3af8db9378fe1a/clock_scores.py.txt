"""Frozen eligibility and independent pairing for retrospective thermometer predictions."""

from pathlib import Path
import json
import sqlite3
from statistics import mean
from unittest.mock import patch

import numpy as np
from memory import ARCHIVE, digest, SITES, readings
from trace_heat import KEYS
from evaluate import metric
import bands
from change import forecast
from sky import CONTROL
from native_clock import WINDOWS, make

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "delta_light_20261230"
KNOWN = ("base", "hold", "eligible", "change")
HOUR = 3600
DT = 900


def inputs(key, root, db, control, old, apply, history):
    """No current-window verification values are supplied to the predictor."""
    origin = control["meta"]["issue"]
    end = int(origin + control["meta"]["supported_h"] * HOUR)
    rows = {k: {} for k in WINDOWS}
    diagnostics, daily = {}, []
    with (
        np.load(root / "switch" / (key + ".npz")) as first,
        np.load(root / "travelsky" / (key + ".npz")) as joint,
    ):
        times = joint["times"]
        np.testing.assert_array_equal(times, first["times"])
        assert tuple(first["sites"]) == tuple(joint["sites"]) == tuple(SITES)
        t = times[times <= end]
        np.testing.assert_array_equal(t, np.arange(origin + DT, end + DT, DT))
        for j, site in enumerate(SITES):
            if site not in old["all"]:
                continue
            past = readings(db, site, origin - history * HOUR + 1, origin)
            assert past and max(past) <= origin
            prior = {s: v for s, v in past.items() if origin - s < 25 * HOUR}
            y = joint["eligible"][: len(t), j].astype(float)
            controls = forecast(prior, origin, y, np.zeros_like(y))
            assert controls is not None
            held, model, anchor, same, _ = controls.T
            shifted = make(prior, origin, model)
            np.testing.assert_allclose(shifted, same, atol=1e-10, rtol=0)
            variations, report = apply(
                origin,
                t - origin,
                {s: r[0] for s, r in past.items()},
                held[0],
                model,
                anchor[0],
                shifted,
                replay=(key, root, j, first["base"][: len(t), j].astype(float)),
            )
            assert not set(variations).intersection(KNOWN)
            methods = dict(
                base=first["base"][: len(t), j].astype(float),
                hold=held,
                eligible=model,
                change=shifted,
                **variations,
            )
            assert all(
                np.isfinite(a).all() and a.shape == t.shape for a in methods.values()
            )
            report.update(
                prior_count=len(past),
                recent_count=len(prior),
                late=sum(r[1] is None or r[1] > origin for r in past.values()),
                age_min=(origin - max(past)) // 60,
                limits={
                    n: [float(a.min()), float(a.max())] for n, a in variations.items()
                },
            )
            diagnostics[site] = report
            obs = readings(db, site, origin + 1, end)
            stamps = np.array(sorted(obs))
            indices = np.searchsorted(t, stamps)
            np.testing.assert_array_equal(t[indices], stamps)
            a = np.column_stack(
                ([obs[u][0] for u in stamps], *[f[indices] for f in methods.values()])
            )
            for day, nh, nq, means in bands.daily(stamps - origin, a):
                daily.append((key, site, day, nh, nq, means))
            for period, (lo, hi) in WINDOWS.items():
                take = (stamps > origin + lo * HOUR) & (stamps <= origin + hi * HOUR)
                if not np.any(take):
                    assert site not in old[period]
                    continue
                score = {
                    n: metric(a[take, i] - a[take, 0]) for i, n in enumerate(methods, 1)
                }
                for n in KNOWN:
                    assert score[n] == old[period][site][n], (key, site, n, period)
                rows[period][site] = score
    return rows, diagnostics, daily


def aggregate(cases, names):
    tables = {}
    for window in WINDOWS:
        by = {k: v[window] for k, v in cases.items()}
        records = [row for group in by.values() for row in group.values()]
        n = sum(r["base"]["n"] for r in records)
        starts = {
            k: {m: mean(r[m]["rmse"] for r in v.values()) for m in names}
            for k, v in by.items()
            if v
        }
        sites = {
            s: {m: mean(v[s][m]["rmse"] for v in by.values() if s in v) for m in names}
            for s in SITES
        }
        tables[window] = dict(
            starts=starts,
            sites=sites,
            n=n,
            equal={m: mean(v[m] for v in starts.values()) for m in names},
            pooled={
                m: (sum(r[m]["n"] * r[m]["rmse"] ** 2 for r in records) / n) ** 0.5
                for m in names
            },
        )
    return tables


def comparisons(tables, cases, methods, diagnostics):
    summary = tables["all"]
    veto = cases["09-18"]["all"]["RVB"]
    checks = {}
    for method in methods:
        relative = {}
        for reference in ("hold", "eligible", "change", "base"):
            gains = {k: v[reference] - v[method] for k, v in summary["starts"].items()}
            wins = sum(v > 0 for v in gains.values())
            omitted = {k: mean(x for p, x in gains.items() if k != p) for k in gains}
            sites = {s: v[method] / v[reference] for s, v in summary["sites"].items()}
            lead = {
                l: v["equal"][method] / v["equal"][reference] for l, v in tables.items()
            }
            relative[reference] = dict(
                wins=wins,
                omitted=omitted,
                sites=sites,
                lead=lead,
                guard=wins >= 5
                and min(omitted.values()) > 0
                and max(max(sites.values()), max(lead.values())) <= 1.05,
            )
        safe = all(
            -2 <= v["limits"][method][0] <= v["limits"][method][1] <= 45
            for group in diagnostics.values()
            for v in group.values()
        )
        ratio = veto[method]["rmse"] / veto["base"]["rmse"]
        early = relative["hold"]["lead"]["day_one"] < 1.0
        better = all(relative["change"]["lead"][k] < 1.0 for k in ("all", "day_one"))
        checks[method] = dict(
            relative=relative,
            sep18_rvb=ratio,
            safe=safe,
            better_than_change=better,
            passes=safe
            and early
            and ratio <= 1.05
            and all(relative[k]["guard"] for k in ("eligible", "hold")),
        )
    return checks


def study(root, archive, apply, history=25):
    assert history in (25, 168) and digest(archive) == ARCHIVE
    catalog = json.loads(CONTROL.read_bytes())["issues"]
    old = json.loads((PREVIOUS / "native.json").read_bytes())["records"]
    previous = json.loads((PREVIOUS / "bands.json").read_bytes())
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        grouped = {
            k: inputs(k, root, db, catalog[k], old[k], apply, history) for k in KEYS
        }
    finally:
        db.close()
    cases = {k: r[0] for k, r in grouped.items()}
    diagnostics = {k: r[1] for k, r in grouped.items()}
    days = [d for r in grouped.values() for d in r[2]]
    names = tuple(next(iter(cases["09-18"]["all"].values())))
    assert names[:4] == KNOWN
    assert all(
        tuple(r) == names
        for bundle in cases.values()
        for rows in bundle.values()
        for r in rows.values()
    )
    assert sum(map(len, diagnostics.values())) == 39
    tables = aggregate(cases, names)
    assert tables["all"]["n"] == 50345 and len(days) == 514
    checks = comparisons(tables, cases, names[4:], diagnostics)
    with patch.object(bands, "METHODS", names):
        daily = {
            w: bands.measures([r for r in days if lo <= r[2] <= hi], previous["bands"])
            for w, lo, hi in (
                ("all", 1, 14),
                ("week_one", 1, 7),
                ("week_two", 8, 14),
                ("partial_day_14", 14, 14),
            )
        }
    for win, values in daily.items():
        for n in ("days", "hours", "quarters"):
            assert previous[win][n] == values[n]
        for n in ("base", "eligible", "hold"):
            np.testing.assert_allclose(
                values["daily_rms_C"][n],
                previous[win]["daily_rms_C"][n],
                rtol=0,
                atol=1.0e-9,
            )
    for n, record in checks.items():

        def range_ok(test):
            by = test["methods"]
            return (
                test["enough"]
                and by[n]["balanced_error"] < by["hold"]["balanced_error"]
            )

        record["ranges"] = all(
            range_ok(daily["all"][s]["all"]) for s in previous["bands"]
        )
    return dict(
        archive=ARCHIVE,
        history_hours=history,
        summary=tables,
        checks=checks,
        daily=daily,
        diagnostics=diagnostics,
        records=cases,
    )


def main(argv, method, hours):
    print(
        json.dumps(
            study(Path(argv[1]), Path(argv[2]), method, hours),
            indent=2,
            allow_nan=False,
        )
    )
