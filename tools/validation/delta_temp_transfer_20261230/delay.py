"""Gauge age and one-reading influence without leaking through the water restart."""

import json
from pathlib import Path
import sqlite3
from statistics import mean
import sys
import numpy as np

from clock_scores import (
    DT,
    HOUR,
    SITES,
    KEYS,
    ARCHIVE,
    digest,
    readings,
    metric,
    aggregate,
    WINDOWS,
)
from combined import HERE, inputs, weather, reference
from sky import CONTROL
from waves import smooth
from agreement import fraction
from parcels import bounded, signals

HISTORY = 25 * HOUR
DELAYS = (0, 1, 6, 24)


def past_only(series, cut, offset=0.0, robust=False):
    t = sorted(s for s in series if cut - HISTORY < s <= cut)
    if not t:
        return None
    age = cut - t[-1]
    h = np.array([(cut - s) // HOUR for s in t])
    if len(h) < 80 or len(set(h)) < 20 or age > 2 * HOUR:
        return None
    x = np.array([series[s][0] for s in t], dtype=float)
    x[-1] += offset
    if robust:
        recent = x[np.array(t) > t[-1] - HOUR]
        if len(recent) < 3:
            return None
        x[-1] = np.median(recent)
    return x[-1], float(np.mean([np.mean(x[h == i]) for i in sorted(set(h))])), age


def make(lead, model, base, w):
    a = smooth(lead, model)
    b = smooth(lead, base)
    x = a - a[0]
    delta = model - a + x * fraction(x, b - b[0])

    def predict(past, delay):
        held, anchor, age = past
        taper = np.clip(1 - (lead + delay * HOUR + age) / HISTORY, 0.0, 1.0)
        p = taper * held + (1 - taper) * (anchor + delta)
        return base + w * (p - base)

    return predict


def compare(root, db, delay, controls, catalog):
    diagnostics = {}
    cases = {}
    for key in KEYS:
        origin = catalog[key]["meta"]["issue"]
        end = origin + int(HOUR * catalog[key]["meta"]["supported_h"])
        t = np.arange(origin + DT, end + DT, DT)
        lead = t - origin
        cut = origin - delay * HOUR
        meta = diagnostics[key] = {}
        windows = cases[key] = {w: {} for w in WINDOWS}
        with np.load(root / "switch" / (key + ".npz")) as raw:
            np.testing.assert_array_equal(t, raw["times"][: len(t)])
            assert tuple(raw["sites"]) == tuple(SITES)
            for site in controls[key]["all"]:
                j = SITES.index(site)
                base = raw["base"][: len(t), j].astype(float)
                replay = key, root, j, base
                P = weather(replay, origin, lead)["P"]
                w, _ = bounded(signals(origin, lead, replay)[0])
                supply = make(lead, P, base, w)
                prior = readings(db, site, cut - HISTORY + 1, cut)
                short = past_only(prior, cut)
                if short is None:
                    meta[site] = dict(supported=False, n=len(prior))
                    continue
                pred = supply(short, delay)
                report = meta[site] = dict(
                    supported=True, n=len(prior), age_hours=delay + short[2] / HOUR
                )
                variants = dict(
                    base=base, hold=np.full(len(pred), short[0]), forecast=pred
                )
                if not delay:
                    for tag, robust in (("raw", False), ("median", True)):
                        clean = past_only(prior, cut, robust=robust)
                        if clean is None:
                            raise ValueError("Missing last hour for median test")
                        if robust:
                            variants[tag] = supply(clean, 0)
                        first = []
                        for sign, delta in (("high", 1.0), ("low", -1.0)):
                            altered = supply(past_only(prior, cut, delta, robust), 0)
                            first.append(float(abs(altered[0] - supply(clean, 0)[0])))
                            variants[tag + "_" + sign] = altered
                        report[tag + "_worst"] = max(first)
                assert all(
                    np.all(np.isfinite(u)) and -2 <= u.min() <= u.max() <= 45
                    for u in variants.values()
                )
                obs = readings(db, site, origin + 1, end)
                stamps = np.array(sorted(obs))
                ix = np.searchsorted(t, stamps)
                np.testing.assert_array_equal(t[ix], stamps)
                actual = np.array([obs[s][0] for s in stamps])
                for win, (lo, hi) in WINDOWS.items():
                    sel = (stamps > origin + lo * HOUR) & (stamps <= origin + hi * HOUR)
                    if sel.any():
                        score = {
                            m: metric(v[ix[sel]] - actual[sel])
                            for m, v in variants.items()
                        }
                        windows[win][site] = score
                        if not delay:
                            rec = controls[key][win][site]
                            assert score["hold"] == rec["hold"]
                            for n, v in score["forecast"].items():
                                np.testing.assert_allclose(
                                    v, rec["adjusted_P"][n], atol=1.0e-10, rtol=0
                                )
    names = tuple(next(iter(cases["09-18"]["all"].values())))
    summary = aggregate(cases, names)
    stats = reference(summary, "forecast", "hold")
    meta = [row for issue in diagnostics.values() for row in issue.values()]
    count = sum(r["supported"] for r in meta)
    severe = max(
        max(stats["lead_ratios"].values()), max(stats["station_ratios"].values())
    )
    out = dict(
        summary=summary,
        matched=count,
        history=diagnostics,
        relative=stats,
        sep18=cases["09-18"]["all"].get("RVB"),
        records=cases,
        passed=count == 39
        and stats["gain"] > 0
        and stats["wins"] >= 5
        and severe <= 1.05,
    )
    if delay == 0:
        first = {k: max(r[k + "_worst"] for r in meta) for k in ("raw", "median")}
        delta = reference(summary, "median", "forecast")
        ratio = max(delta["lead_ratios"][k] for k in ("all", "day_one"))
        out["influence"] = dict(
            first=first,
            clean=delta,
            passed=first["median"] <= first["raw"] * 0.5 and ratio <= 1.05,
        )
    return out


def run(root, archive):
    inputs(root)
    assert digest(archive) == ARCHIVE
    catalog = json.loads(CONTROL.read_bytes())["issues"]
    control = json.loads((HERE / "combined.json").read_bytes())["records"]
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    result = {str(h): compare(root, db, h, control, catalog) for h in DELAYS}
    db.close()
    for v in result.values():
        comparable = {}
        for k, rows in v["records"].items():
            ref = result["0"]["records"][k]["day_one"]
            comparable[k] = mean(
                ref[s]["hold"]["rmse"] - r["forecast"]["rmse"]
                for s, r in rows["day_one"].items()
            )
        v["gain_day_one_vs_fresh"] = mean(comparable.values())
    return result


if __name__ == "__main__":
    print(json.dumps(run(*map(Path, sys.argv[1:])), allow_nan=False, indent=2))
