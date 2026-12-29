"""Pair audits and standalone oxygen support without target imputation."""

import json
from collections import Counter
from datetime import datetime

import numpy as np

from pw_source import SITES, H, clock, decode, files, iso

STEP = H // 4


def intervals(mask):
    active = np.flatnonzero(mask)
    return [
        block
        for block in np.split(active, np.flatnonzero(np.diff(active) > 1) + 1)
        if len(block)
    ]


def telemetry(tag, civil=False):
    t, issues, paired, _, meta = decode(tag, civil)
    sub = np.arange(t[0] - 3 * STEP, t[-1] + STEP, STEP)
    reads = np.full((2, 2, len(sub)), np.nan)
    flags = np.zeros_like(reads, bool)
    fields = Counter()
    seen = {}
    for p, _ in files(tag).values():
        for v in json.loads(p.read_bytes()):
            site = v["stationId"]
            if site not in SITES:
                continue
            raw = v["date"]
            stamp = clock(
                datetime.strptime(raw, "%Y-%m-%d %H:%M").isoformat()
            ) - H * int(civil)
            if not sub[0] <= stamp <= sub[-1]:
                continue
            if stamp % STEP:
                fields["off_grid"] += 1
                continue
            sensor = v["SENSOR_NUM"]
            assert sensor in (25, 61) and raw == v["obsDate"]
            assert v["units"].strip() == ("DEG F" if sensor == 25 else "MG/L")
            key = SITES.index(site), int(sensor == 61), int((stamp - sub[0]) // STEP)
            value = v["value"]
            fields["raw"] += 1
            if value is None or value in (-9997, -9998, -9999):
                fields["missing"] += 1
                continue
            flag = (v["dataFlag"] or "").strip()
            flags[key] |= bool(flag)
            if key in seen:
                fields["duplicates"] += 1
                if seen[key][0] != value:
                    fields["conflicts"] += 1
                    value = np.nan
            seen[key] = (value, raw, flag)
            reads[key] = value
    hourly = reads[:, :, 3::4].copy()
    np.testing.assert_array_equal(sub[3::4], t)
    hourly[:, 0] = (hourly[:, 0] - 32.0) * 5 / 9
    for j, (lo, hi) in enumerate(((0.5, 35.0), (0.0, 30.0))):
        vec = hourly[:, j]
        vec[(vec < lo) | (vec > hi)] = np.nan
    both = np.isfinite(hourly).all(axis=1)
    np.testing.assert_array_equal(np.where(both[:, None], hourly, np.nan), paired)
    report = {
        "count": dict(fields),
        "clock": "civil" if civil else "fixed PST",
        "sites": {},
    }
    for i, site in enumerate(SITES):
        b = 1 - i
        temp, oxygen = reads[i]
        zero = oxygen == 0.0
        low = oxygen < 6.0
        segments = []
        for block in intervals(low):
            for k in block:
                assert (i, 1, int(k)) in seen

            def record(k, i=i):
                if k < 0 or k >= len(sub):
                    return {}
                return {
                    n: float(x[k]) if np.isfinite(x[k]) else None
                    for n, x in zip(("F", "mg_L"), reads[i])
                }

            def raw(k, i=i):
                return seen[(i, 1, int(k))][1:]

            v = reads[b, 1, block]
            good = np.isfinite(v)
            segments.append(
                {
                    "start_utc": iso(sub[block[0]]),
                    "last_utc": iso(sub[block[-1]]),
                    "source_date_flag": [raw(block[0]), raw(block[-1])],
                    "n": len(block),
                    "whole_hour": (sub[block] % H == 0).sum(),
                    "oxygen_flags": flags[i, 1, block].sum(),
                    "temperature_flags": flags[i, 0, block].sum(),
                    "zero": zero[block].sum(),
                    "joint_zero_C_mg_L": (zero[block] & (temp[block] == 32.0)).sum(),
                    "other_site_count": good.sum(),
                    "other_site_min_max": [v[good].min(), v[good].max()]
                    if good.any()
                    else None,
                    "preceding": record(block[0] - 1),
                    "following": record(block[-1] + 1),
                }
            )

        def count_max(data):
            z = np.flatnonzero(np.diff(data) != 0) + 1
            parts = np.split(data, z)
            return max((len(a) for a in parts if np.isfinite(a[0])), default=0)

        report["sites"][site] = {
            "n_quarters": len(sub),
            "temperature_F": np.isfinite(temp).sum(),
            "oxygen": np.isfinite(oxygen).sum(),
            "zero": zero.sum(),
            "low": low.sum(),
            "flat_quarters": [count_max(u) for u in reads[i]],
            "low_intervals": segments,
            "flags": flags[i].sum(axis=1).tolist(),
            "paired_hours": both[i].sum(),
            "eligible_oxygen_hours": np.isfinite(hourly[i, 1]).sum(),
            "unpaired_oxygen_hours": ((~both[i]) & np.isfinite(hourly[i, 1])).sum(),
        }
        assert both[i].sum() == meta["pair"][i]
    return t, issues, paired, hourly, report
