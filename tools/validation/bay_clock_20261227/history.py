"""Release replay and fork budgets using frozen historical telemetry only."""

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from tides import PERIOD, mismatch

HERE = Path(__file__).resolve().parent
H = 3600


def load():
    raw = HERE / "history.csv"
    assert (
        hashlib.sha256(raw.read_bytes()).hexdigest()
        == "4b22d3bdae34c3d0d4f232fb99fb2d90461d2354b164bf3609cfe93db6ac8bfc"
    )
    observations = defaultdict(dict)
    with raw.open() as f:
        for r in csv.DictReader(f):
            assert r["unit"] == "m3/s"
            t = int(r["time"])
            data = observations[r["period"], r["site"]]
            assert t not in data and t % 900 == 0 and np.isfinite(float(r["value"]))
            data[t] = float(r["value"])
    return observations


def release(flows, period):
    station, up, down = (flows[period, k] for k in ("GRL", "THA", "FSB"))
    out = {
        "grl_n": len(station),
        "up_n": len(up),
        "fsb_n": len(down),
        "release_lags": {},
        "leads": {},
    }
    delays = [1, 2, 3, 4, 6]
    times = sorted(t for t in station if all(t - h * H in up for h in delays))
    measured = np.array([station[t] for t in times])
    out["lag_n"] = len(times)
    for h in delays:
        values = np.array([up[t - h * H] for t in times])
        out["release_lags"][h] = dict(
            **mismatch(measured, values),
            residual_quantiles=np.percentile(values - measured, [10, 50, 90]).tolist(),
        )
    for lead in (1, 2, 3, 6, 24, 48):
        rows = []
        for t in sorted(up):
            if t not in station or t + H * lead not in station or t - 3 * H not in up:
                continue
            source = t + H * min(0, lead - 3)
            if source not in up:
                continue
            # No reported release after the observation-time origin t.
            assert source <= t
            now = station[t]
            rows.append(
                [
                    station[t + H * lead],
                    now,
                    now + up[source] - up[t - 3 * H],
                    up[source],
                ]
            )
        truth, hold, change, raw = np.array(rows).T
        out["leads"][lead] = {
            "n": len(truth),
            "hold": mismatch(truth, hold),
            "change": mismatch(truth, change),
            "absolute": mismatch(truth, raw),
            "better": int((abs(change - truth) < abs(hold - truth)).sum()),
            "worse": int((abs(change - truth) > abs(hold - truth)).sum()),
        }
    return out


def mean_day(t, values):
    # Require at least 90% of the integration weights. Use one common mask
    # across all branches, the three lags and the upstream gauge check.
    m = int(np.ceil(PERIOD * 2))
    p = PERIOD * 2 - m + 1
    w = np.ones(2 * m + 1)
    w[[0, -1]] = p * p / 2
    w[[1, -2]] = 0.5 + p - p * p / 2
    assert np.isclose(w.sum(), PERIOD * 4)
    grid = np.arange(t.min(), t.max() + 900, 900)
    idx = np.searchsorted(grid, t)
    ok = np.zeros(len(grid))
    ok[idx] = 1
    wt = np.convolve(ok, w, "valid")
    good = wt >= 0.9 * w.sum()
    v = np.zeros((len(grid), values.shape[1]))
    v[idx] = values
    return np.array([np.convolve(col, w, "valid")[good] / wt[good] for col in v.T]).T


def common(flows):
    sites = ["SUT", "SSS", "SDC", "FPT", "11447650"]
    a, b, c, u, v = (flows["november", s] for s in sites)
    hours = [0, 3, 6]
    ids = sorted(
        t
        for t in a
        if t in b and t in c and all(t - h * H in u and t - h * H in v for h in hours)
    )
    t = np.array(ids)
    assert len(ids) >= 192
    raw = np.array(
        [
            [a[x], b[x], c[x], *[g[x - h * H] for g in (u, v) for h in hours]]
            for x in ids
        ]
    )
    result = {
        "first": int(t[0]),
        "last": int(t[-1]),
        "fraction": len(t) / ((t[-1] - t[0]) / 900 + 1),
    }
    for kind, m in [("raw", raw), ("daily", mean_day(t, raw))]:
        if len(m) < 192:
            result[kind] = {"n": len(m), "sufficient": False}
            continue
        downstream = m[:, :3].sum(axis=1)
        result[kind] = {
            "n": len(m),
            "sufficient": True,
            "mean_branches": m[:, :3].mean(axis=0).tolist(),
            "sum_mean": float(downstream.mean()),
            "upstream_difference": mismatch(m[:, 3], m[:, 6]),
            "comparisons": {
                s: {
                    h: mismatch(m[:, 3 + i * 3 + j], downstream)
                    for j, h in enumerate(hours)
                }
                for i, s in enumerate(sites[3:])
            },
        }
    return result


def evaluate():
    flows = load()
    return {
        "gridley": {key: release(flows, key) for key in ("april", "november")},
        "fork": common(flows),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
