"""Compare visible chord widths against unadjusted single-channel field sections."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone

import numpy as np
from id_location import signed
from id_sections import singleton
from id_sources import archive
from im_geometry import length, line, register
from im_sources import read as aerial

from ax_sources import normal, save, sites, waters, xy
from ax_time import prior

CROSS = np.arange(-256.0, 257.0, 1.0)
PACIFIC = timezone(-timedelta(hours=7))


def interval(v):
    # Each selected image is in June or July, during Pacific daylight time.
    return datetime.fromtimestamp(v.t, PACIFIC).date()


def scan(env, pt, vec):
    points = pt[None, :] + CROSS[:, None] * vec
    active, ok = env.contains(points)
    if not np.all(ok):
        return "outside", None
    where = np.flatnonzero(active)
    if not len(where):
        return "empty", None
    index = where[np.argmin(abs(CROSS[where]))]
    if abs(CROSS[index]) > 30:
        return "too_far", None
    i = j = index
    while i > 0 and active[i - 1]:
        i -= 1
    while j + 1 < len(active) and active[j + 1]:
        j += 1
    if active[0] or active[-1]:
        return "truncated", None
    return "resolved", np.array(
        [j - i + 1, len(where), where[-1] - where[0] + 1], dtype=float
    )


def offset_width(env, key, offset, base):
    if offset is None:
        return "unknown", None
    k, origin = register(key, base)
    at = origin + offset
    if at < 0 or at > min(length(k), line(k).length):
        return "off_axis", None
    return scan(env, xy(k, at)[0], normal(k, at)[0])


def width(env, key, v, base):
    return offset_width(env, key, signed(v.v), base)


def evaluate(env, key, year, days, window, base):
    eligible = [
        v for v in singleton(archive()[key]) if v.v.valid and interval(v).year == year
    ]
    rows = [
        v
        for v in eligible
        if max(abs((interval(v) - day).days) for day in days) <= window
    ]
    train, fit = prior(key, year)
    counts = Counter()
    pairs = []
    for v in rows:
        status, w = width(env, key, v, base)
        if fit is None:
            counts["unsupported_fit"] += 1
            continue
        counts[status] += 1
        if w is None:
            continue
        assert max(r.t for r in train) < v.t
        reference = fit.width(v.m.flow)
        values = np.r_[w, reference]
        pairs.append(np.log(values / v.m.width))
    result = {
        "available": len(eligible),
        "within_days": len(rows),
        "status": counts,
        "matched": len(pairs),
    }
    if pairs:
        e = np.array(pairs)
        result.update(
            rmsle=np.sqrt(np.mean(e**2, axis=0)),
            median_abs_percent=100.0 * np.median(abs(np.expm1(e)), axis=0),
        )
    return result


def run():
    from ax_lock import complete

    complete()
    data = {}
    for y in (2020, 2022):
        entries = {}
        for site in dict.fromkeys(sites().values()):
            meta = aerial("imagery")["quality"][site][str(y)]
            days = [
                datetime.fromisoformat(day).date()
                for day in meta["index_dates"] + meta["tile_acquisition_dates"]
            ]
            assert days and all(d.month in (6, 7) for d in days)
            env = waters(site, y)[0.0]
            for key, f in sites().items():
                if f != site:
                    continue
                entries[key] = {
                    base: {w: evaluate(env, key, y, days, w, base) for w in (7, 14, 31)}
                    for base in ("registered_m", "closest_m")
                }
        data[y] = entries
    save("width", data)


if __name__ == "__main__":
    run()
