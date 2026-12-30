"""Empirical heat and air response at the water inputs, isolated from transport."""

import json
from pathlib import Path
import sqlite3
from statistics import mean
import sys

import numpy as np

from fdmr_runner import delta
from fdmr_plugins.river_routing import heat
from source import forcing
from clock_scores import ARCHIVE, digest, KEYS, DT, HOUR, readings, metric, HERE
from sky import CONTROL
from forcing import weather
from local_cycles import revise

NAMES = ("constant", "heat", "diurnal", "air")
NDAY = 96
PAST = 7 * NDAY


def meteorology(data, root, key, ref, scalars):
    path = root / ("sky_extra" if key == "09-18" else "sky") / "driver.json"
    assert digest(path) == ref["driver_sha256"]
    sky = json.loads(path.read_bytes())[key]
    full, extent = weather(data, sky)
    packet, _ = revise(full, data, sky, "L")
    t0 = data["issue"]
    n = int(ref["supported_h"] * HOUR) // DT
    assert n * DT <= extent and t0 == ref["issue"]
    t = t0 + np.arange(1 - PAST, n + 1) * DT
    ix = (t - data["start"]) // DT
    assert ix[0] >= 0 and np.all(t == data["start"] + ix * DT)

    def get(field):
        return np.array(packet["weather"][field])[ix]

    cloud = get("cloud_cover")
    sun = heat.sunlight(
        t, scalars["lat"], -scalars["long"], scalars["elev"] * 0.3048, cloud
    )
    return (
        t,
        ix,
        np.column_stack(
            (get("air_temperature"), get("dew_point"), get("wind_speed"), sun, cloud)
        ),
    )


def fit(times, series, driver, origin):
    assert max(series, default=origin) <= origin
    if not series:
        return None
    t = np.array(sorted(series))
    ix = np.searchsorted(times, t)
    np.testing.assert_array_equal(times[ix], t)
    response = np.array([series[s][0] for s in t])
    X = np.column_stack((np.ones(len(ix)), (t - origin) / (24 * HOUR), driver[ix]))
    solution, _, rank, _ = np.linalg.lstsq(X, response, rcond=None)
    return float(solution[-1]) if rank == 3 else None


def predict(t, met, past, constant):
    origin = t[PAST - 1]
    assert all(origin - 7 * 24 * HOUR < s <= origin for s in past)
    hours = {(origin - s) // HOUR for s in past}
    days = {i // 24 for i in hours}
    support = len(hours) >= 72 and len(days) >= 5
    early = met[:PAST]
    factor = DT / heat.RHO_CP
    q = heat.net_flux(constant, *early.T)
    energy = np.cumsum(q) * factor
    cold = fit(t[:PAST], past, energy, origin) if support else None
    sensitivity = fit(t[:PAST], past, early[:, 0], origin) if support else None
    active = lambda value: value is not None and 0.0 < value <= 1.0
    scale = cold if active(cold) else 0.0
    gain = sensitivity if active(sensitivity) else 0.0
    out = np.full((len(t) - PAST, 4), constant, dtype=float)
    mean_flux = float(q.mean())
    ref = q.reshape(7, NDAY).mean(axis=0)
    pair = np.array([constant, constant], dtype=float)
    for j, atm in enumerate(met[PAST:]):
        rates = heat.net_flux(pair, *atm) - [ref[j % NDAY], mean_flux]
        pair += rates * factor * scale
        out[j, 1:3] = pair
    air = np.convolve(met[:, 0], np.ones(NDAY) / NDAY, mode="valid")
    out[:, 3] += gain * (air[PAST - NDAY + 1 :] - air[PAST - NDAY])
    assert np.isfinite(out).all() and out.min() >= -2 and out.max() <= 45
    return out, dict(
        hours=len(hours),
        days=len(days),
        history=support,
        heat_slope=cold,
        air_slope=sensitivity,
        heat_active=active(cold),
        air_active=active(sensitivity),
    )


def evaluate(work, root, db, predictor=predict, methods=NAMES):
    old = json.loads((HERE / "source.json").read_bytes())["boundaries"]
    cfg = delta.load(Path("regions/sf-bay-delta"))["temperature"]
    catalog = json.loads(CONTROL.read_bytes())["issues"]
    rows = {}
    for key in KEYS:
        data = forcing(key, work, root)
        origin = data["issue"]
        t, ix, met = meteorology(data, root, key, catalog[key]["meta"], cfg["scalars"])
        cases = rows[key] = {}
        for station in cfg["water"]:
            name, site = station["name"], station["site"]
            after = np.asarray(data["temperature"][name])[ix[PAST:]]
            assert np.all(after == after[0])
            prior = readings(db, site, t[0], origin)
            pred, info = predictor(t, met, prior, float(after[0]))
            ref = old[key][name]
            cases[name] = dict(info=info, scores={})
            if ref["score"] is None:
                continue
            obs = readings(db, site, origin + 1, t[-1])
            stamps = np.array(sorted(obs))
            at = np.searchsorted(t[PAST:], stamps)
            np.testing.assert_array_equal(t[PAST:][at], stamps)
            error = pred[at, :] - np.array([obs[s][0] for s in stamps])[:, None]
            h = (stamps - origin) / HOUR
            for window, mask in (
                ("all", h > 0),
                ("first", h <= 168),
                ("second", h > 168),
            ):
                if mask.sum() >= 48:
                    values = {n: metric(error[mask, j]) for j, n in enumerate(methods)}
                    cases[name]["scores"][window] = values
            assert cases[name]["scores"]["all"]["constant"] == ref["score"]
    return rows


def summarize(rows, methods=NAMES):
    out = {}
    for window in ("all", "first", "second"):
        groups = {
            k: {s: r["scores"][window] for s, r in v.items() if window in r["scores"]}
            for k, v in rows.items()
        }
        sites = sorted(set(s for v in groups.values() for s in v))

        def avg(seq):
            return {n: mean(r[n]["rmse"] for r in seq) for n in methods}

        by_start = {k: avg(v.values()) for k, v in groups.items()}
        by_site = {s: avg([v[s] for v in groups.values() if s in v]) for s in sites}
        overall = {m: mean(r[m] for r in by_start.values()) for m in methods}
        dense = {
            m: mean(
                mean(
                    r[m]["rmse"]
                    for r in v.values()
                    if r[m]["n"] >= 0.75 * (168 if window != "all" else 334)
                )
                for v in groups.values()
            )
            for m in methods
        }
        out[window] = dict(
            sites=by_site,
            starts=by_start,
            equal=overall,
            at_least_75_percent_of_hour_count=dense,
            n=sum(r["constant"]["n"] for v in groups.values() for r in v.values()),
        )
    full = out["all"]
    checks = {}
    for m in methods[1:]:
        gains = {k: v["constant"] - v[m] for k, v in full["starts"].items()}
        ratios = {s: v[m] / v["constant"] for s, v in full["sites"].items()}
        dates = {k: mean(x for j, x in gains.items() if k != j) for k in gains}
        lead = {w: v["equal"][m] / v["equal"]["constant"] for w, v in out.items()}
        target = rows["09-18"]["sac"]["scores"]["all"]
        special = target[m]["rmse"] / target["constant"]["rmse"]
        wins = sum(x > 0 for x in gains.values())
        passed = (
            wins >= 5
            and min(dates.values()) > 0
            and sum(x < 1 for x in ratios.values()) >= 4
            and max(special, max(lead.values()), max(ratios.values())) <= 1.05
        )
        checks[m] = dict(
            wins=wins,
            sites=ratios,
            omitted=dates,
            windows=lead,
            freeport=special,
            passed=passed,
        )
    return dict(summary=out, checks=checks, records=rows)


if __name__ == "__main__":
    work, root, archive = map(Path, sys.argv[1:])
    assert digest(archive) == ARCHIVE
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    result = summarize(evaluate(work, root, db))
    db.close()
    print(json.dumps(result, allow_nan=False, indent=2))
