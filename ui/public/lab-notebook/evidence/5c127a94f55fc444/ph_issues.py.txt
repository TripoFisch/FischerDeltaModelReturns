"""Issued river forecasts, two timing guards and one-way startup history."""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from zipfile import ZipFile

import numpy as np

from ph_sources import CFS, DATES, SENSORS, SITES, index, loc, nominal, read

HISTORY = 7 * 24
HOURS = {"det": 9 * 24, "hefs": 14 * 24}


def archive(day, product):
    item = read("sources")[day + "-" + product]
    start = nominal(day)
    release = parsedate_to_datetime(item["raw"]["source_modified"]).astimezone(UTC)
    origin = start + timedelta(hours=20)
    assert start < release < origin
    n = HOURS[product] + 20
    with ZipFile(loc(item)) as z:
        assert len(z.namelist()) == 1
        name = z.namelist()[0]
        assert name.startswith(day + "12_UpperSacramento") and name.endswith(".csv")
        with (
            z.open(name) as blob,
            io.TextIOWrapper(blob, encoding="utf-8-sig", newline="") as s,
        ):
            rdr = csv.reader(s)
            places, units = next(rdr), next(rdr)
            assert places[0] == "GMT" and len(places) == len(units)
            cols = np.array(
                [
                    [i for i, v in enumerate(places) if v == k and units[i] == "QINE"]
                    for k in SENSORS
                ]
            )
            m = cols.shape[-1]
            assert m == 1 if product == "det" else m >= 2
            rows = np.full((n, len(SITES), m), np.nan)
            slots = set()
            for r in rdr:
                t = datetime.fromisoformat(r[0]).replace(tzinfo=UTC)
                assert t.year == 2024 and len(r) == len(places)
                h = (t - start).total_seconds() / 3600
                assert int(h) == h and h not in slots
                slots.add(int(h))
                if not 0 <= h < n:
                    continue
                a = [r[i].strip() for i in cols.ravel()]
                rows[int(h)] = np.array(
                    [
                        np.nan if v in ("", "NA", "N/A", "M") else float(v) * CFS * 1000
                        for v in a
                    ]
                ).reshape(cols.shape)
    assert np.min(rows[:, :3]) >= 0 and np.all(np.isfinite(rows[:, :3]))
    return rows.mean(axis=-1), {
        "nominal": start.isoformat(),
        "available_proxy": release.isoformat(),
        "score_origin": origin.isoformat(),
        "minimum_hour": min(slots),
        "maximum_hour": max(slots),
        "compare_hours": n - 20,
        "members": m,
        "full_coverage": np.isfinite(rows).all((0, 2)).tolist(),
    }


def past_only(data):
    # Hold missing readings only from strictly earlier or simultaneous values.
    x = np.array(data, copy=True)
    assert x.ndim == 2
    for j in range(x.shape[1]):
        seen = np.isfinite(x[:, j])
        positions = np.maximum.accumulate(np.where(seen, np.arange(len(x)), -1))
        x[positions >= 0, j] = x[positions[positions >= 0], j]
    return x


def issue(data, i, flow):
    hist = data[: i - 1, :3]
    assert len(hist) == i - 1
    age = []
    for x in hist.T:
        ok = np.flatnonzero(np.isfinite(x))
        age.append(i - int(ok[-1]))
    window = past_only(hist)[-HISTORY:]
    assert len(window) == HISTORY and np.isfinite(window).all()
    last = window[-1]
    # One missing forecast hour between 10 UTC observation and 12 UTC nominal.
    return np.vstack([window, last, flow[:, :3]]), age


def cases(group, product, data):
    tags = {}
    runs = []
    target = []
    issued = []
    for d in DATES[group]:
        q, meta = archive(d, product)
        i = index(group, d)
        x, age = issue(data, i, q)
        assert np.array_equal(x, issue(data[: i - 1], i, q)[0])
        meta["final_source_age_hours"] = age
        meta["source_identical_after_cutoff"] = True
        tags[d] = meta
        meta["used"] = max(age) <= 5
        if not meta["used"]:
            continue
        # No target hour is visible to the issue function.
        assert i + len(q) <= len(data)
        runs.append(x)
        target.append(data[i + 20 : i + len(q), :])
        issued.append(q[20:])
    return np.array(runs), np.array(target), np.array(issued), tags
