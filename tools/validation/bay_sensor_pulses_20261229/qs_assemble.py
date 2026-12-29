"""Link the original observed times without interpolating clock or temperature."""

import json
from collections import Counter
from datetime import UTC, datetime
from zipfile import ZipFile

import numpy as np
from source_hours import measure, stamp
from tg_data import SITES, archive

from qs_source import BIO, CACHE, EVENT, ORIG, TS, YEARS, digest, digest_data, read, url


def event(site, y):
    if site == "FRA":
        info = read(f"riffle-{y}", BIO)["E"]
        p = ORIG / info["cache"]
    else:
        k = f"{site}-{y}"
        info = json.loads((CACHE / (k + ".receipt")).read_bytes())
        p = CACHE / (k + ".bin")
        assert info["body"] == p.name
    assert digest(p) == info["sha256"] and info["url"] == url(site, y)
    if info.get("status", 200) != 200 or "issue" in info:
        return info, []
    return info, json.loads(p.read_bytes())


def original(y):
    out = {s[:3]: [] for s in SITES}
    with ZipFile(TS / f"raw-{y}.zip") as z:
        ledger = read(f"source-{y}", TS)["receipts"]
        for name in z.namelist():
            if not name.endswith("-25.json") or name[:10] > f"{y}-07-31":
                continue
            data = z.read(name)
            assert digest_data(data) == ledger[name[:-5]]["sha256"]
            for r in json.loads(data):
                out[r["stationId"]].append(r)
    info = read(f"riffle-{y}", BIO)["H"]
    path = ORIG / info["cache"]
    assert digest(path) == info["sha256"]
    out["FRA"] = json.loads(path.read_bytes())
    return out


def unpack(rows, site, y, duration):
    start = stamp(f"{y}-05-12")
    step = 900 if duration == "E" else 3600
    n = 80 * 86400 // step + 3600 // step
    seq = np.full(n, np.nan)
    tags = np.full(n, "absent", dtype="U12")
    raw = Counter()
    flags = Counter()
    units = Counter()
    minutes = Counter()
    statuses = {}
    seen = []
    for r in rows:
        assert (
            r["stationId"] == site
            and int(r["SENSOR_NUM"]) == 25
            and r["durCode"] == duration
        )
        assert r["date"] == r["obsDate"]
        utc = stamp(datetime.strptime(r["date"], "%Y-%m-%d %H:%M").isoformat())
        assert datetime.fromtimestamp(utc, UTC).year == y
        j = utc - start
        if j < step or j > n * step:
            continue
        minutes[str((j // 60) % 60)] += 1
        if j % step:
            raw["off_grid"] += 1
            continue
        i = j // step - 1
        seen.append(j // 60)
        tag = (r.get("dataFlag") or "").strip()
        u = r["units"].strip()
        flags[tag or "blank"] += 1
        units[u] += 1
        value = measure(r, 25)
        if value is None:
            raw["invalid"] += 1
            k = str(r["value"])
            statuses[k] = statuses.get(k, 0) + 1
            if tags[i] == "absent":
                tags[i] = "invalid"
            continue
        if tags[i] in ("good", "flagged", "conflict"):
            raw["duplicate"] += 1
            if seq[i] != value:
                seq[i] = np.nan
                tags[i] = "conflict"
                raw["conflict"] += 1
            continue
        seq[i] = value
        tags[i] = "flagged" if tag else "good"
    report = {
        "rows": len(rows),
        "status": dict(raw),
        "minutes": dict(minutes),
        "flags": dict(flags),
        "units": dict(units),
        "invalid": statuses,
        "response_start": rows[0]["date"] if rows else None,
        "response_end": rows[-1]["date"] if rows else None,
        "cadence_minutes": dict(Counter(str(v) for v in np.diff(sorted(set(seen))))),
        "slots": dict(Counter(tags.tolist())),
    }
    return seq, tags, report


def link(h, e):
    tables = {}
    for offset in range(-8, 9):
        j = np.arange(len(h)) * 4 + 3 + offset
        ok = (j >= 0) & (j < len(e)) & np.isfinite(h)
        x = e[j[ok]] - h[ok]
        z = x[np.isfinite(x)]
        tables[str(offset * 15)] = {
            "n": len(z),
            "exact": (abs(z) < 1e-10).sum(),
            "mae": np.mean(abs(z)) if z.size else None,
            "bias": np.mean(z) if z.size else None,
            "maximum": np.max(abs(z)) if z.size else None,
        }
    base = tables["0"]
    ok = (
        base["n"] >= 500
        and base["n"] == base["exact"]
        and all(
            v["mae"] is not None and v["mae"] > base["mae"] + 1e-10
            for k, v in tables.items()
            if k != "0"
        )
    )
    return tables, bool(ok)


def assemble(y):
    assert y in YEARS
    t, raw, flag = archive(y)
    record = original(y)
    h = np.full((1921, 9), np.nan)
    e = np.full((7684, 9), np.nan)
    ht = np.full(h.shape, "none", dtype="U12")
    et = np.full(e.shape, "none", dtype="U12")
    audit = {}
    eligible = np.zeros(9, bool)
    for i, code in enumerate(SITES):
        site = code[:3]
        h[:, i], ht[:, i], report = unpack(record[site], site, y, "H")
        row = {"hourly": report}
        if site in EVENT:
            receipt, ed = event(site, y)
            e[:, i], et[:, i], item = unpack(ed, site, y, "E")
            linked, ok = link(h[:-1, i], e[:-4, i])
            eligible[i] = (
                ok
                and not np.any(et[:, i] == "conflict")
                and not np.any(ht[:, i] == "conflict")
            )
            row.update(
                event=item, receipt=receipt, lag=linked, accepted=bool(eligible[i])
            )
        audit[site] = row
    np.testing.assert_array_equal(h[:-1].reshape(80, 24, 9).transpose(0, 2, 1), raw)
    np.testing.assert_array_equal(
        (ht[:-1] == "flagged").reshape(80, 24, 9).transpose(0, 2, 1), flag
    )
    return t, h, e, ht, et, eligible, audit


def shape(arr):
    return arr.reshape(80, -1, 9).transpose(0, 2, 1)


def data(source, case="base"):
    t, h, e, ht, et, ok, _ = source
    shift = int(case == "clock")
    raw = h[shift : 1920 + shift].copy()
    events = e[4 * shift : 7680 + 4 * shift].copy()
    flags = ht[shift : 1920 + shift] == "flagged"
    eflags = et[4 * shift : 7680 + 4 * shift] == "flagged"
    if case == "clean":
        raw[flags] = np.nan
        events[eflags] = np.nan
    events[:, ~ok] = np.nan
    coincident = events[3::4]
    missing = ~np.isfinite(raw)
    added = missing & np.isfinite(coincident)
    restored = np.where(added, coincident, raw)
    assert np.all(raw[~missing] == restored[~missing])
    return t, shape(raw), shape(restored), shape(events), shape(added)
