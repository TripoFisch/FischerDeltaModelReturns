"""Chronology, meter identity and raw support of the two new transfer periods."""

import csv
import json
import os
from collections import Counter
from datetime import datetime
from io import StringIO
from itertools import pairwise
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from of_fetch import CACHE, digest, fetch, spec
from pw_source import DAY, SITES, H, clock, iso

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WAVES = Path(os.environ["PW"])
YEARS = (2024, 2026)
WINDOWS = ("10-23", "11-12", "12-02", "12-23")
OLDER = Path(os.environ["PT"])
OLD_YEARS = (2021, 2023)
CIVIL = ZoneInfo("America/Los_Angeles")


def civil_stamp(dt, civil):
    if not civil:
        return clock(dt.isoformat())
    first = dt.replace(tzinfo=CIVIL, fold=0)
    second = dt.replace(tzinfo=CIVIL, fold=1)
    if first.utcoffset() != second.utcoffset():
        return None
    return int(first.timestamp())


def read(key, base=HERE):
    return json.loads((base / (key + ".json")).read_bytes())


def save(key, z):
    (HERE / (key + ".json")).write_text(
        json.dumps(z, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def registry():
    entries = {
        f"pool-{year}-{a}": spec(
            "req/JSONDataServlet",
            {
                "Stations": "WQ4,WQ5",
                "SensorNums": "25,61",
                "dur_code": "E",
                "Start": f"{year}-{a}",
                "End": f"{year}-{b}",
            },
        )
        for year in YEARS
        for a, b in pairwise(WINDOWS)
    }
    earlier = read("queries", OLDER)
    for y in OLD_YEARS:
        url = earlier[f"pool-{y}-08-02"]
        assert url.startswith(
            "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
        )
        entries[f"csv-{y}-08-02"] = url.replace("JSONDataServlet", "CSVDataServlet")
    return entries


def acquire():
    from pa_lock import verify

    verify()
    for name, url in registry().items():
        rec = fetch(name, url, 11000000)
        print(name, rec["status"], rec["bytes"], flush=True)


def source(year):
    assert year in YEARS
    result = {}
    for name, url in registry().items():
        if name.startswith(f"pool-{year}-"):
            path = CACHE / (name + ".bin")
            record = read_receipt(path)
            assert record["url"] == url and record["status"] == 200
            result[name] = record
    assert len(result) == 3
    return result


def read_receipt(path):
    r = json.loads(path.with_suffix(".receipt").read_bytes())
    assert r["sha256"] == digest(path) and r["bytes"] == path.stat().st_size
    return r


def timeline(year, civil=False):
    key = f"{year}-"
    assert year in YEARS
    sub = H // 4
    t = np.arange(clock(key + "10-23") + sub, clock(key + "12-23") + 1, sub)
    rows = np.full((2, 2, len(t)), np.nan)
    flags = np.zeros_like(rows, bool)
    counts = Counter()
    seen = {}
    receipt = source(year)
    sample = {}
    for name in receipt:
        records = json.loads((CACHE / (name + ".bin")).read_bytes())
        assert isinstance(records, list)
        for r in records:
            sensor = r["SENSOR_NUM"]
            site = r["stationId"]
            assert site in SITES and sensor in (25, 61)
            assert r["date"] == r["obsDate"] and r["durCode"] == "E"
            assert r["units"].strip() == ("DEG F" if sensor == 25 else "MG/L")
            sample.setdefault(
                f"{site}-{sensor}",
                {
                    k: r[k]
                    for k in (
                        "stationId",
                        "SENSOR_NUM",
                        "units",
                        "date",
                        "obsDate",
                        "durCode",
                        "dataFlag",
                    )
                },
            )
            stamp = civil_stamp(datetime.strptime(r["date"], "%Y-%m-%d %H:%M"), civil)
            if stamp is None:
                counts["ambiguous"] += 1
                continue
            counts["seen"] += 1
            if stamp % sub or not t[0] <= stamp <= t[-1]:
                counts["outside"] += 1
                continue
            value = r["value"]
            if value is None or value in (-9997, -9998, -9999):
                counts["missing"] += 1
                continue
            key = (SITES.index(site), int(sensor == 61), int((stamp - t[0]) // sub))
            flag = (r["dataFlag"] or "").strip()
            if key in seen:
                counts["duplicate"] += 1
                if seen[key] != value:
                    counts["conflict"] += 1
                    value = np.nan
                    flag = "conflict"
            seen[key] = value
            rows[key] = value
            flags[key] |= bool(flag)
    hourly = rows[:, :, 3::4].copy()
    hourly[:, 0] = (hourly[:, 0] - 32.0) * 5.0 / 9.0
    meta = {
        "queries": receipt,
        "counts": dict(counts),
        "sample_headers": sample,
        "sites": {},
    }
    for i, s in enumerate(SITES):
        temp, o = rows[i]
        zero = (temp == 32.0) & (o == 0.0)

        def indicator(z):
            return np.flatnonzero(z)

        first = indicator(zero)
        bad = []
        for j, (lo, hi) in enumerate(((0.5, 35.0), (0.0, 30.0))):
            series = hourly[i, j]
            v = series[np.isfinite(series)]
            unsafe = (series < lo) | (series > hi)
            pieces = np.split(series, np.flatnonzero(np.diff(series) != 0) + 1)
            bad.append(
                {
                    "reported": len(v),
                    "raw_range": [v.min(), v.max()] if len(v) else None,
                    "outside": unsafe.sum(),
                    "flagged": flags[i, j, 3::4].sum(),
                    "longest_h": max(
                        (len(a) for a in pieces if np.isfinite(a[0])), default=0
                    ),
                }
            )
            series[unsafe] = np.nan
        meta["sites"][s] = {
            "raw_hourly_temperature_then_oxygen": bad,
            "joint_zero_quarters": len(first),
            "joint_span": [iso(t[first[0]]), iso(t[first[-1]])] if len(first) else [],
            "quarters_below6": (o < 6.0).sum(),
            "paired_h": np.isfinite(hourly[i]).all(axis=0).sum(),
        }
    return t[3::4], hourly, flags[:, :, 3::4], meta


def frame(year, mode, cache):
    t, data, flags, _meta = cache[mode == "civil"]
    issue = clock(f"{year}-10-26") + np.arange(44) * DAY + 12 * H * int(mode == "noon")
    idx = np.searchsorted(t, issue)
    assert np.array_equal(t[idx], issue)
    age = int(mode in ("civil", "embargo"))
    k = idx[:, None] - age + np.arange(-47, 1)
    assert k.min() >= 0
    x = data[:, :, k].transpose(2, 0, 1, 3)
    valid = np.isfinite(x).all(axis=(1, 2, 3))
    oxygen = np.isfinite(x[:, :, 1]).all(axis=(1, 2))
    if mode == "strict":
        valid &= ~flags[:, :, k].any(axis=(0, 1, 3))
    assert not (valid & ~oxygen).any()
    future = idx[:, None] + np.arange(1, 337)
    assert future.max() < len(t) and (t[k] <= issue[:, None] - age * H).all()
    assert (t[future] > issue[:, None]).all()
    for i, j in enumerate(idx):
        before = data.copy()
        before[:, :, j - age + 1 :] = np.nan
        np.testing.assert_array_equal(x[i], before[:, :, k[i]])
    raw = data[:, :, future].transpose(2, 0, 1, 3)
    pair = np.isfinite(raw).all(axis=2)
    if mode == "strict":
        mask = ~flags[:, :, future].any(axis=1).transpose(1, 0, 2)
        pair = np.repeat(
            (pair & mask).reshape(len(pair), 2, 14, 24).all(axis=-1), 24, axis=-1
        )
    clean = np.where(pair[:, :, None], raw, np.nan)
    support = {
        "planned": len(idx),
        "paired": valid.sum(),
        "oxygen": oxygen.sum(),
        "mode": mode,
        "age": age,
        "kept": [iso(h) for h in issue[valid]],
        "extra": [iso(h) for h in issue[oxygen & ~valid]],
        "paired_targets": np.isfinite(clean[valid, 0, 1]).sum(),
        "raw_oxygen_targets": np.isfinite(raw[valid, 0, 1]).sum(),
    }
    starts = idx[valid] - age
    return (
        x[valid],
        clean[valid],
        raw[valid],
        t[future[valid]],
        starts,
        t,
        data,
        support,
        (x[oxygen, :, 1], raw[oxygen], t[future[oxygen]]),
    )


def crosscheck():
    result = {}
    for yr in OLD_YEARS:
        key = f"csv-{yr}-08-02"
        p = CACHE / (key + ".bin")
        r = read_receipt(p)
        assert r["url"] == registry()[key] and r["status"] == 200
        body = p.read_text(encoding="utf-8-sig")
        data = [a for a in csv.reader(StringIO(body)) if any(v.strip() for v in a)]
        head = data[0] if data else []
        check = bool(head) and "STATION_ID" in head
        truth = read(f"support-{yr}", OLDER)["primary"]["queries"][f"pool-{yr}-08-02"]
        assert r["url"].replace("CSVDataServlet", "JSONDataServlet") == truth["url"]
        assert truth["bytes"] == 4
        result[yr] = {
            "csv": r,
            "json": truth,
            "rows": max(0, len(data) - 1) if check else None,
            "valid_header": check,
            "fields": head if check else [],
            "empty_response": not body.strip(),
            "comment": "No observations inferred without valid header.",
        }
    return result
