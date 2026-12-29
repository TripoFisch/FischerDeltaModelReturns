"""Use only hourly stamps from the two instrument sites."""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path

import numpy as np
from of_fetch import CACHE, digest, fetch, spec

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OF = HERE.parent / "bay_feather_outlets_20261229"
OX = HERE.parent / "bay_feather_oxygen_20261229"
OLD = Path(os.environ["OFRAW"])
SITES = ("WQ4", "WQ5")
SETS = ("summer-2024", "summer-2026", "fall-2024", "fall-2026")
H = 3600
DAY = 24 * H
WINDOWS = ("08-02", "08-29", "09-25", "10-22")


def read(name, base=HERE):
    return json.loads((base / (name + ".json")).read_bytes())


def save(name, z):
    (HERE / (name + ".json")).write_text(
        json.dumps(z, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def queries():
    data = {}
    for y in (2024, 2026):
        for a, b in pairwise(WINDOWS):
            query = {
                "Stations": "WQ4,WQ5",
                "SensorNums": "25,61",
                "dur_code": "E",
                "Start": f"{y}-{a}",
                "End": f"{y}-{b}",
            }
            data[f"pool-{y}-{a}"] = spec("req/JSONDataServlet", query)
    return data


def acquire():
    from pw_lock import selected

    selected()
    assert queries() == read("queries")
    for key, url in queries().items():
        r = fetch(key, url, 11000000)
        print(key, r["bytes"], r["status"], flush=True)


def files(tag):
    assert tag in SETS
    phase, y = tag.split("-")
    catalog = {}
    if phase == "summer":
        items = read("support-" + y, OF)["receipts"]
        for k, r in items.items():
            if k.endswith("-e"):
                catalog[k] = (OLD / (k + ".bin"), r)
    else:
        for k, url in queries().items():
            if k.startswith("pool-" + y + "-"):
                p = CACHE / (k + ".bin")
                meta = json.loads(p.with_suffix(".receipt").read_bytes())
                assert meta["url"] == url
                catalog[k] = (p, meta)
    assert len(catalog) == 3
    for p, r in catalog.values():
        assert p.stat().st_size == r["bytes"] and digest(p) == r["sha256"]
    return catalog


def clock(y):
    return int(datetime.fromisoformat(y).replace(tzinfo=UTC).timestamp()) + 8 * H


def iso(t):
    return datetime.fromtimestamp(int(t), UTC).isoformat()


def calendar(tag):
    assert tag in SETS
    phase, y = tag.split("-")
    if phase == "summer":
        start, end = "05-12", "07-31"
        groups = [("05-26", 22), ("07-01", 17)]
    else:
        start, end = "08-02", "10-22"
        groups = [("08-05", 64)]
    t = np.arange(clock(y + "-" + start) + H, clock(y + "-" + end) + 1, H)
    issues = np.concatenate(
        [clock(y + "-" + m) + np.arange(n) * DAY for m, n in groups]
    )
    assert issues[0] - t[0] >= 48 * H and t[-1] - issues[-1] >= 14 * DAY
    return t, issues


def decode(tag, civil=False):
    t, issues = calendar(tag)
    raw = files(tag)
    usage = Counter()
    seen = {}
    flags = {}
    for p, _ in raw.values():
        rows = json.loads(p.read_bytes())
        assert isinstance(rows, list)
        for v in rows:
            if v["stationId"] not in SITES:
                continue
            n = v["SENSOR_NUM"]
            assert v["date"] == v["obsDate"] and v["durCode"] == "E"
            assert n in (25, 61) and v["units"].strip() == (
                "DEG F" if n == 25 else "MG/L"
            )
            h = clock(
                datetime.strptime(v["date"], "%Y-%m-%d %H:%M").isoformat()
            ) - H * int(civil)
            if h % H != 0 or not t[0] <= h <= t[-1]:
                continue
            label = v["stationId"] + "-" + str(n)
            key = (SITES.index(v["stationId"]), int(n == 61), int((h - t[0]) // H))
            usage[label + "_hours"] += 1
            val = v["value"]
            if val is None or val in (-9997, -9998, -9999):
                usage[label + "_missing"] += 1
                continue
            if n == 25:
                val = (val - 32.0) * 5 / 9
            if not (0.5 <= val <= 35.0 if n == 25 else 0.0 <= val <= 30.0):
                usage[label + "_out_of_range"] += 1
                continue
            fg = (v["dataFlag"] or "").strip()
            if key in seen:
                if seen[key] != val:
                    seen[key] = np.nan
                    fg = "conflict"
                    usage[label + "_conflict"] += 1
                else:
                    usage[label + "_duplicate"] += 1
            else:
                seen[key] = val
            flags[key] = bool(fg) or flags.get(key, False)
    z = np.full((2, 2, len(t)), np.nan)
    bad = np.zeros(z.shape, bool)
    quality = {}
    for key, val in seen.items():
        z[key] = val
        bad[key] = flags[key]
    for i, s in enumerate(SITES):
        for j, kind in enumerate(("T", "O")):
            h = z[i, j]
            valid = np.isfinite(h)
            level = 0.8 if j == 0 else 0.5
            same = abs(h[2:] - h[:-2]) < level / 4
            isolated = (abs(h[1:-1] - 0.5 * (h[2:] + h[:-2])) > level) & same
            pieces = np.split(h, np.flatnonzero(np.diff(h) != 0) + 1)
            quality[s + kind] = {
                "n": valid.sum(),
                "flagged": bad[i, j].sum(),
                "spikes": isolated.sum(),
                "flat_run": max(
                    (len(a) for a in pieces if np.isfinite(a[0])), default=0
                ),
                "range": [h[valid].min(), h[valid].max()] if valid.any() else None,
            }
    pair = np.isfinite(z).all(axis=1)
    paired = np.where(pair[:, None], z, np.nan)
    return (
        t,
        issues,
        paired,
        bad,
        {
            "raw": dict(usage),
            "support": quality,
            "pair": pair.sum(axis=1).tolist(),
            "receipts": {k: r for k, (_, r) in raw.items()},
        },
    )


def samples(tag, mode):
    t, launch, z, bad, raw = decode(tag, mode == "civil")
    idx = np.searchsorted(t, launch)
    assert np.array_equal(t[idx], launch)
    age = int(mode in ("civil", "embargo"))
    start = idx[:, None] - age + np.arange(-47, 1)
    assert start.min() >= 0 and (t[start] <= launch[:, None]).all()
    x = z[:, :, start].transpose(2, 0, 1, 3)
    if mode == "base":
        for i, j in enumerate(idx):
            cut = z.copy()
            cut[:, :, j + 1 :] = np.nan
            np.testing.assert_array_equal(cut[:, :, start[i]], x[i])
    valid = np.isfinite(x).all(axis=(1, 2, 3))
    clean = ~bad[:, :, start].any(axis=(0, 1, 3))
    if mode == "strict":
        valid &= clean
    future = idx[valid, None] + np.arange(1, 337)
    assert np.all(t[future] > launch[valid, None])
    target = z[:, :, future].transpose(2, 0, 1, 3)
    if mode == "strict":
        ok = ~bad[:, :, future].any(axis=1).transpose(1, 0, 2)
        good = np.isfinite(target).all(axis=2) & ok
        days = good.reshape(len(target), 2, 14, 24).all(axis=-1)
        target = np.where(np.repeat(days, 24, axis=-1)[:, :, None], target, np.nan)
    meta = raw | {
        "launches": [iso(v) for v in launch],
        "kept": np.flatnonzero(valid).tolist(),
        "n": valid.sum(),
        "history_bad": (valid & ~clean).sum(),
        "age": age,
        "cutoff": [iso(v) for v in launch[valid] - age * H],
        "clock": "civil" if mode == "civil" else "standard",
    }
    return x[valid].copy(), target, t[future], meta


if __name__ == "__main__":
    if sys.argv[1] == "registry":
        save("queries", queries())
    elif sys.argv[1] == "acquire":
        acquire()
    else:
        raise ValueError()
