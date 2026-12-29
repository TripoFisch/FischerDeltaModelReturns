"""Decode each forecast column intact and test a strict startup cutoff."""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from zipfile import ZipFile

import numpy as np
from ph_issues import HISTORY, HOURS, archive, issue
from ph_sources import CFS, loc

from hx_sources import DATES, nominal, read, slot


def unpack(day, prod):
    from hx_sources import CODES

    item = read("sources")[day + "-" + prod]
    start = nominal(day)
    n = HOURS[prod] + 20
    meta = {"cycle": start.isoformat(), "hours": n - 20, "used": False}
    if item["raw"]["status"] != 200 or not item["raw"]["source_modified"]:
        return None, meta | {"skip": "unavailable"}
    release = parsedate_to_datetime(item["raw"]["source_modified"]).astimezone(UTC)
    meta.update(
        {
            "source_modified": release.isoformat(),
            "first_scored": (start + timedelta(hours=20)).isoformat(),
        }
    )
    if not start < release < start + timedelta(hours=20):
        return None, meta | {"skip": "outside public issue window"}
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
            index = [
                [i for i, v in enumerate(places) if v == k and units[i] == "QINE"]
                for k in CODES
            ]
            m = len(index[0])
            meta["columns"] = dict(zip(CODES, map(len, index), strict=True))
            if any(len(ix) != m for ix in index) or (
                m < 2 if prod == "hefs" else m != 1
            ):
                return None, meta | {"skip": "missing forecast columns"}
            cols = np.array(index)
            data = np.full((n, len(CODES), m), np.nan)
            slots = set()
            for r in rdr:
                t = datetime.fromisoformat(r[0]).replace(tzinfo=UTC)
                assert len(r) == len(places)
                h = (t - start).total_seconds() / 3600
                assert int(h) == h and h not in slots
                slots.add(int(h))
                if not 0 <= h < n:
                    continue
                assert t.year in (2023, 2024)
                a = [r[i].strip() for i in cols.ravel()]
                data[int(h)] = np.array(
                    [
                        np.nan if v in ("", "NA", "N/A", "M") else float(v) * CFS * 1000
                        for v in a
                    ]
                ).reshape(cols.shape)
    valid = np.isfinite(data) & (data >= 0)
    meta.update(
        {
            "members": m,
            "first_hour": min(slots),
            "last_hour": max(slots),
            "covered": valid.all(axis=2).sum(axis=0).tolist(),
        }
    )
    if not valid.all():
        return None, meta | {"skip": "incomplete, missing or negative rates"}
    if day.startswith("2024"):
        old = archive(day, prod)[0]
        assert np.array_equal(old, data[:, :6].mean(axis=-1))
    return data, meta


def startup(data, at, q):
    x, age = issue(data, at, q.mean(axis=-1))
    assert np.array_equal(x, issue(data[: at - 1], at, q.mean(axis=-1))[0])
    assert np.array_equal(x[-len(q) :], q[:, :3].mean(axis=-1))
    # Each trajectory begins from the same already known river state.
    past = x[: HISTORY + 1]
    assert len(past) + len(q) == len(x)
    return past, age


def collect(g, product, data):
    tags = {}
    ready = []
    for d in DATES[g]:
        q, m = unpack(d, product)
        tags[d] = m
        if q is None:
            continue
        j = slot(g, d)
        hist, age = startup(data, j, q)
        m.update({"last_age_hours": age, "same_after_cutoff": True})
        if max(age) > 5:
            m.update({"skip": "no recent observation"})
            continue
        m["used"] = True
        assert j + len(q) <= len(data)
        ready.append((d, q, hist, data[j + 20 : j + len(q), :]))
    return ready, tags
