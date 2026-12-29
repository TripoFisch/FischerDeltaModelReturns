"""Reconcile archived and extended CDEC JSON. Preserve event clocks and flags."""

import json
import sys
from collections import Counter
from datetime import datetime
from functools import lru_cache

import collect_spawn
import numpy as np
import spawn_inputs
from forcing_source import issued
from source_hours import clock, measure, stamp

from feather_inputs import (
    BIO,
    CACHE,
    DAY,
    FRA,
    OBS,
    THERMAL,
    YEARS,
    H,
    digest,
    read,
    save,
)

# The earlier readers use their own sealed input archive.
spawn_inputs.CACHE = OBS
collect_spawn.CACHE = OBS
SITES = ("FTA", "FOW", "GRL", "FRA")
KEYS = ("FTA25", "FOW25", "GRL25", "FRA25", "THA85", "GRL20", "ORO15")
EARLY = 39
LATE = 4
DATES = ("08-03", "08-17", "08-31", "09-14")
SCENARIOS = ("main", "civil", "embargo", "warm", "cold")
assert tuple(d.replace("-", "") for d in DATES) == FRA


def positions(y):
    return np.concatenate(
        [
            stamp(f"{y}-05-26") + DAY * np.arange(22),
            stamp(f"{y}-07-01") + DAY * np.arange(17),
            [stamp(f"{y}-" + d) for d in DATES],
        ]
    )


@lru_cache
def station(y):
    old = read("riffle-" + str(y), BIO)
    new = read("fetched-" + str(y))
    a = stamp(f"{y}-05-12")
    b = stamp(f"{y}-10-01")
    meter = {}
    log = {}
    for duration, step in (("H", H), ("E", H // 4)):
        water = np.full((b - a) // step + 1, np.nan)
        flags = np.zeros_like(water, bool)
        seen = set()
        counts = Counter()
        for root, q in ((OBS, old[duration]), (CACHE, new[duration])):
            path = root / q.get("cache", q.get("path"))
            assert digest(path) == q["sha256"]
            for row in json.loads(path.read_bytes()):
                assert row["stationId"] == "FRA" and row["date"] == row["obsDate"]
                t = stamp(datetime.strptime(row["date"], "%Y-%m-%d %H:%M").isoformat())
                assert a - H <= t <= b and (t - a) % step == 0
                # Summer midnight requests begin at 23:00 on the previous PST date.
                if t < a:
                    counts["outside_earlier"] += 1
                    continue
                j = (t - a) // step
                value = measure(row, 25)
                v = value if value is not None else np.nan
                flag = (row["dataFlag"] or "").strip()
                if j in seen:
                    counts["duplicates"] += 1
                    if (
                        not np.isclose(v, water[j], equal_nan=True)
                        or bool(flag) != flags[j]
                    ):
                        counts["revision"] += 1
                    # Original copy takes precedence at the overlap.
                    continue
                seen.add(j)
                water[j] = v
                flags[j] = bool(flag)
                counts["flag_" + (flag or "empty")] += 1
                counts["valid" if np.isfinite(v) else "invalid"] += 1
        counts["unreported"] = len(water) - len(seen)
        log[duration] = dict(counts)
        meter[duration] = (water, flags)
    h, e = meter["H"][0], meter["E"][0][::4]
    match = np.isfinite(h) & np.isfinite(e)
    log["on_hour"] = {
        "both": int(match.sum()),
        "different": int((h[match] != e[match]).sum()),
        "only_h": int((np.isfinite(h) & ~np.isfinite(e)).sum()),
        "only_e": int((np.isfinite(e) & ~np.isfinite(h)).sum()),
    }
    return meter, log


@lru_cache
def panel(y, civil=False):
    assert y in YEARS
    full = clock(y)
    start = stamp(f"{y}-05-12")
    n = (stamp(f"{y}-09-29") - start) // DAY
    ticks = start + DAY * np.arange(1, n + 1)
    take = slice(int(civil), n * 24 + int(civil))
    q = station(y)[0]
    with np.load(THERMAL / f"water-{y}.npz", allow_pickle=False) as src:
        assert np.array_equal(src["hours"], full) and np.array_equal(
            full[23 : n * 24 : 24], ticks
        )
        values = np.stack(
            [src[k][take] if k != "FRA25" else q["H"][0][1:][take] for k in KEYS],
            axis=1,
        )
        flag = np.stack(
            [
                src[k + "_flags"][take] != "" if k != "FRA25" else q["H"][1][1:][take]
                for k in KEYS
            ],
            axis=1,
        )
    event = slice(1 + 4 * int(civil), n * 96 + 1 + 4 * int(civil))
    sub = q["E"][0][event].reshape(n, 24, 4)
    tag = q["E"][1][event].reshape(n, 24, 4)
    return (
        ticks,
        values.reshape(n, 24, -1).transpose(0, 2, 1),
        flag.reshape(n, 24, -1).transpose(0, 2, 1),
        sub,
        tag,
    )


def average(z):
    n = np.isfinite(z).sum(-1)
    return np.where(n >= 18, np.nansum(z, axis=-1) / np.maximum(1, n), np.nan)


@lru_cache
def sky(y):
    ix = positions(y)
    q = np.concatenate([issued(y, "spring", ix[:22]), issued(y, "summer", ix[22:])])
    assert q.shape == (EARLY + LATE, 15, 3)
    return q


def launch(y, variant="main", last=None):
    assert y in YEARS[2:] and variant in SCENARIOS
    t = positions(y)[:last]
    ticks, observed, flags, event, tag = panel(y, variant == "civil")
    sample = observed.copy()
    h = np.searchsorted(ticks, t)
    assert np.array_equal(ticks[h], t)
    if last is not None:
        sample[h[-1] + 1 :] = np.nan
    w = sample[h[:, None] + np.arange(-13, 1)]
    if variant in ("civil", "embargo"):
        w[:, -1, :, -1] = np.nan
    if variant in ("warm", "cold"):
        sign = 1 if variant == "warm" else -1
        w[:, :, :4] += sign * 0.3
        w[:, :, 4:6] *= 1 + sign * 0.05
    near = w[:, -1]
    initial = np.where(
        np.isfinite(near[:, :, -1]),
        near[:, :, -1],
        np.where(np.isfinite(near[:, :, -2]), near[:, :, -2], near[:, :, -3]),
    )
    days = average(w)
    x = {
        "start": t,
        "hours": w,
        "days": days,
        "latest": initial,
        "ready": np.isfinite(days[:, -1, :4]) & np.isfinite(initial[:, :4]),
        "met": sky(y)[:last],
    }
    nxt = h[:, None] + np.arange(1, 15)
    water = sample[nxt, :, :][:, :, :4]
    y = {
        "observed": water,
        "daily": average(water),
        "clean": np.isfinite(water).all(-1) & ~flags[nxt, :, :][:, :, :4].any(-1),
        "flow": average(sample[nxt, 4:6, :]),
        "event": event[nxt],
        "subflags": tag[nxt],
    }
    return x, y


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        years = YEARS[:3]
    elif sys.argv[1:] == ["challenge"]:
        from seal_feather import check

        check()
        years = YEARS[3:]
    else:
        raise ValueError("Specify development or challenge")
    for y in years:
        t, w, flag, sub, tag = panel(y)
        q = station(y)[1]
        q["records"] = {
            "first": t[0],
            "last": t[-1],
            "days": len(t),
            "valid_h": np.isfinite(w).sum((0, 2)).tolist(),
            "flagged": flag.sum((0, 2)).tolist(),
            "valid_q": np.isfinite(sub).sum(),
            "flagged_q": tag.sum(),
        }
        if y >= 2023:
            x, z = launch(y)
            q["eligibility"] = x["ready"].sum(0).tolist()
            q["full_days"] = z["clean"].sum((0, 1)).tolist()
        print(y, q["on_hour"], q["records"]["valid_h"], q.get("eligibility"))
        save("clocks-" + str(y), q)
