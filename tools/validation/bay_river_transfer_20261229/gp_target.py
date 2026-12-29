"""One arc-distance label per original survey, never a guessed nearest wet pixel."""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

import numpy as np
from ax_line import points
from ax_sources import summary
from ax_time import prior
from ax_width import scan
from id_location import signed
from id_sections import singleton
from id_sources import archive

from gp_panel import water
from gp_sources import LABELS, read, save, station

BASE = ("registered_m", "closest_m")
PATHS = ("prior", "center")
ZONE = ZoneInfo("America/Los_Angeles")


@lru_cache
def track(site):
    r = read("paths")[site]
    return np.array(r["labels"]), {name: points(r, name) for name in PATHS}


def position(site, origin, row):
    x = signed(row.v)
    if x is None:
        return "unresolved", None
    q = track(site)[0]
    s = station(site)[origin] + x
    if s < q[0] or s > q[-1]:
        return "outside_window", None
    return "within", s


def at(site, method, s):
    labels, points = track(site)
    xy = points[method]
    return np.array([np.interp(s, labels, axis) for axis in xy.T])


def chord(env, site, origin, method, row):
    p, s = position(site, origin, row)
    if s is None:
        return p, None
    d = at(site, method, s + 20.0) - at(site, method, s - 20.0)
    if np.linalg.norm(d) < 1.0e-3:
        return "normal_undefined", None
    return scan(env, at(site, method, s), np.array([-d[1], d[0]]) / np.linalg.norm(d))


def offset_support(site, env):
    records = archive()[LABELS[site]]
    v = []
    counts = {b: Counter() for b in BASE}
    for row in records:
        fields = {}
        for b in BASE:
            code, s = position(site, b, row)
            counts[b][code] += 1
            if s is None:
                continue
            fields[b] = [at(site, path, s) for path in PATHS]
        if len(fields) == 2:
            v.append([fields[b] for b in BASE])
    support = {}
    if v:
        matched = env.distance(np.asarray(v))
        assert np.isfinite(matched).all()
        support = {
            base: {path: summary(matched[:, i, j]) for j, path in enumerate(PATHS)}
            for i, base in enumerate(BASE)
        }
    return {
        "n": len(records),
        "individual": counts,
        "common": len(v),
        "scores": support,
    }


def local_day(row):
    return datetime.fromtimestamp(row.t, ZONE).date()


def error(rows):
    e = np.asarray(rows)
    if not len(e):
        return {"n": 0}
    return {
        "n": len(e),
        "rmsle": np.sqrt(np.mean(e**2, axis=0)),
        "median": 100.0 * np.median(abs(np.expm1(e)), axis=0),
        "mean_log_error": np.mean(e, axis=0),
    }


def sections(site, env, year, origin):
    key = LABELS[site]
    meta = read("observations-" + str(year))["stations"][site]
    dates = [datetime.fromisoformat(day).date() for day in meta["days"]]
    train, model = prior(key, year)
    rows = [
        row
        for row in singleton(archive()[key])
        if row.v.valid and local_day(row).year == year
    ]
    counts = {}
    for limit in (7, 14, 31):
        timely = [
            r
            for r in rows
            if dates and max(abs((local_day(r) - day).days) for day in dates) <= limit
        ]
        flags = Counter()
        pairs = []
        for r in timely:
            chords = []
            outcomes = []
            for path in PATHS:
                state, w = chord(env, site, origin, path, r)
                outcomes.append(state)
                if w is not None:
                    chords.extend(w)
            flags["/".join(outcomes)] += 1
            if len(chords) != 6 or model is None:
                continue
            assert max(v.t for v in train) < r.t
            values = np.r_[chords, model.width(r.m.flow)]
            pairs.append(np.log(values / r.m.width))
        counts[limit] = {
            "annual": len(rows),
            "timely": len(timely),
            "status": flags,
            "fit": model is not None,
            "paired": error(pairs),
        }
    return counts


def run():
    from gp_lock import complete

    complete()
    support = {}
    widths = {}
    for site in LABELS:
        support[site] = {}
        widths[site] = {}
        for y in (2020, 2022):
            masks = water(site, y)
            support[site][y] = {
                str(c): offset_support(site, env) for c, env in masks.items()
            }
            widths[site][y] = {b: sections(site, masks[0.0], y, b) for b in BASE}
    save("offsets", support)
    save("widths", widths)


if __name__ == "__main__":
    run()
