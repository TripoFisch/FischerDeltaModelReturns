"""Causal, hourly views of archived measurements. Keep issue and verification separate."""

import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache

import numpy as np

from gridley_data import KEYS, readings
from gridley_issued import groups
from gridley_sources import DATES, H, save, time0

HISTORY = 10 * 24
TARGET = np.arange(1, 337)
START = 1
STRESS = 2
NOMINAL = 21
TRANSITION = int(datetime(2024, 7, 1, 8, tzinfo=UTC).timestamp())
CAP_BEFORE = 3537577 * 1233.48183754752
CAP_AFTER = 3424753 * 1233.48183754752


def change(previous, next_, factor=1.0):
    delta = next_ - previous
    yes = (abs(delta) >= factor * 10.0) & (
        abs(delta) >= factor * 0.08 * np.maximum(previous, next_)
    )
    return np.where(yes, np.sign(delta), 0.0)


def known(t, u, end):
    return (t <= end) & (u <= end) & (u > 0)


@dataclass
class Past:
    start: int
    omitted: int
    t: np.ndarray
    q: dict
    civil: bool

    def last(self, k):
        use = np.where(np.isfinite(self.q[k]))[0]
        if not len(use):
            return np.nan, None
        j = use[-1]
        return float(self.q[k][j]), int((self.start - self.t[j]) // H)

    def value(self, k, age):
        i = len(self.t) - 1 + self.omitted - age
        if not 0 <= i < len(self.t):
            return np.nan
        return self.q[k][i]

    def stats(self):
        out = {}
        for key in KEYS:
            val, age = self.last(key)
            out[key] = {
                "age_h": age,
                "last": val if age is not None else None,
                "valid": int(np.isfinite(self.q[key]).sum()),
            }
        return out


@lru_cache
def hourly(group, civil=False):
    t, values, flags, times, _ = readings(group, civil)
    return (
        t[::4],
        {k: v[::4] for k, v in values.items()},
        {k: v[::4] for k, v in flags.items()},
        {k: v[::4] for k, v in times.items()},
    )


def crop(data, start, omitted=START, civil=False, scale=1.0, screen=False):
    t, q, flag, receipt = data
    end = start - H * omitted
    assert omitted >= 1
    take = (t <= end) & (t > end - H * HISTORY)
    times = t[take].copy()
    assert len(times) > 0 and times[-1] <= end
    out = {}
    for k in KEYS:
        values = q[k][take].copy()
        stamps = receipt[k][take]
        visible = known(times, stamps, end)
        values[~visible] = np.nan
        if screen:
            values[flag[k][take]] = np.nan
            if k == "GRL20":
                # Only completed recoveries by the cutoff are actionable.
                for i in range(1, len(values) - 1):
                    prior = values[i - 1]
                    low = values[i]
                    if (
                        low < 0.75 * prior
                        and prior > low + 10
                        and np.any(values[i + 1 : i + 4] > 0.9 * prior)
                    ):
                        values[i] = np.nan
        if k == "GRL20":
            values *= scale
        assert np.all(stamps[np.isfinite(values)] <= end)
        values.setflags(write=False)
        out[k] = values
    return Past(start, omitted, times, out, civil)


def past(group, start, omitted=START, civil=False, scale=1.0, screen=False):
    return crop(hourly(group, civil), start, omitted, civil, scale, screen)


def observed(group, start, civil=False, scale=1.0, screen=False):
    t, q, _, _ = hourly(group, civil)
    target = start + H * TARGET
    ix = np.searchsorted(t, target)
    assert np.array_equal(t[ix], target)
    flow = q["GRL20"].copy()
    if screen:
        view = readings(group, civil)
        flow[view[2]["GRL20"][::4]] = np.nan
        for i in range(1, len(flow) - 1):
            a, b = flow[i - 1 : i + 1]
            if b < 0.75 * a and b + 10 < a and np.any(flow[i + 1 : i + 4] > 0.9 * a):
                flow[i] = np.nan
    return flow[ix] * scale


def changes(group):
    t, q, _, _ = hourly(group)
    v = q["ORO15"]
    d = np.diff(v) / H
    a = np.isfinite(d)
    i = np.searchsorted(t, TRANSITION)
    edge = []
    if 0 < i < len(t):
        for j in range(i - 24, i + 25):
            if j < 0 or j >= len(t):
                continue
            edge.append(
                {
                    "time": int(t[j]),
                    "volume_m3": float(v[j]) if np.isfinite(v[j]) else None,
                    "change_m3_s": float(d[j - 1])
                    if j > 0 and np.isfinite(d[j - 1])
                    else None,
                }
            )
    return {
        "maximum_hour_change_m3_s": float(np.max(abs(d[a]))) if a.any() else None,
        "p99_hour_change_m3_s": float(np.quantile(abs(d[a]), 0.99))
        if a.any()
        else None,
        "edge": edge,
    }


def guard(group):
    starts = {}
    for civil in (False, True):
        for tag in DATES[group]:
            launch = time0(tag)
            t, q, f, u = hourly(group, civil)
            for age in (START, STRESS, NOMINAL):
                hist = past(group, launch, age, civil)
                cutoff = launch - age * H
                masked = {
                    k: np.where(known(t, u[k], cutoff), x, -8.0e8) for k, x in q.items()
                }
                for quality in (False, True):
                    second = crop((t, masked, f, u), launch, age, civil, screen=quality)
                    first = crop((t, q, f, u), launch, age, civil, screen=quality)
                    for k in KEYS:
                        np.testing.assert_array_equal(first.q[k], second.q[k])
                detail = hist.stats()
                test = observed(group, launch, civil)
                detail.update(
                    first=int(hist.t[0]),
                    last=int(hist.t[-1]),
                    targets=int(np.isfinite(test).sum()),
                )
                starts[f"{tag}-civil{int(civil)}-age{age}"] = detail
    save("history-" + group, {"checks": starts, "storage": changes(group)})
    print(group, len(starts), "launch variants, mutation passed")


if __name__ == "__main__":
    for group in groups(sys.argv[1]):
        guard(group)
