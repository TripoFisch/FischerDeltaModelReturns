"""Replay forecasts and condition the new release inputs on the same issue clock."""

from unittest.mock import patch

import collect_spawn
import numpy as np
import prepare_spawn
from hour_spawn import profiles
from predict_spawn import predict
from prepare_spawn import average, sample, times

from of_sources import hp, unpack

CASES = ("main", "embargo", "civil", "cold", "warm")
UPSTREAM = ("ORF25", "WQ425", "WQ525")
VARS = ("TFB20", "ORF20", "TAB272", "TAB15", "FTA", "FRA", *UPSTREAM)


def history(y, case):
    assert case in CASES
    dates, water, _meta = unpack(y, case == "civil")
    with patch.object(collect_spawn, "CACHE", hp.OBS):
        d, obs, flags = prepare_spawn.records(y, "civil" if case == "civil" else "main")
    np.testing.assert_array_equal(d, dates)
    for k, i in (("FTA", 5), ("FRA", 12)):
        np.testing.assert_array_equal(water[k], obs[:, i])
    return dates, {k: water[k] for k in VARS}, obs, flags


def extract(y, case, history, truncate=None):
    dates, water, values, flags = history
    t = times(y)
    now = np.searchsorted(dates, t)
    n = truncate or len(t)
    assert n <= len(t) and np.array_equal(dates[now], t)
    mode = case if case in ("embargo", "civil") else "main"
    shift = {"cold": -0.3, "warm": 0.3}.get(case, 0.0)
    v = values.copy()
    v[:, prepare_spawn.TIDX] += shift
    if truncate is not None:
        v[now[n - 1] + 1 :] = np.nan
    with patch.object(prepare_spawn, "records", return_value=(dates, v, flags)):
        x, target = sample(y, mode, truncate=truncate)
    z = {}
    for k in VARS:
        h = water[k].copy()
        if truncate is not None:
            h[now[n - 1] + 1 :] = np.nan
        a = h[now[:n]]
        if mode in ("embargo", "civil"):
            a[:, -1] = np.nan
        z[k] = average(a) + (shift if k in ("FTA", "FRA", *UPSTREAM) else 0)
    for a, b in ((z["FTA"], x["history"][:, 5, -1]), (z["FRA"], x["riffle"][:, -1])):
        np.testing.assert_allclose(a, b, atol=1e-12, rtol=0)
    return x, z, target


def baseline(x, z, case):
    mode = case if case in ("embargo", "civil") else "main"
    choice = hp.read("choice", hp.BIO)["selected"]
    t, q = predict(x, mode, choice, False)
    h = profiles(x, t, q)
    b = t["branch_blend"]
    offset = h[choice["profile"]] - h["flat"]
    out = {
        "branch": b[:, 5:8],
        "mean": t["mean"][:, 5:8],
        "hold": t["hold"][:, 5:8],
        "cycle": offset[:, 5:8],
        "riffle": b[:, 8],
        "total": q["prior"][:, 2],
        "flow": q["prior"][:, 3],
        "air": x["met"].mean(axis=-1),
    }
    return out | z


def issue(y, case="main"):
    data = history(y, case)
    x, z, target = extract(y, case, data)
    f = baseline(x, z, case)
    if case == "main":
        paths, _, truth, _ = hp.source(y)
        for k, v in target.items():
            if k in truth:
                np.testing.assert_allclose(v, truth[k], rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            f["branch"][:, :, :, None] + f["cycle"],
            paths["hour_cycle_branch_blend"][:, 5:8],
            rtol=0,
            atol=1e-12,
        )
        np.testing.assert_allclose(
            f["flow"], paths["flow_prior"][:, 3], rtol=0, atol=1e-12
        )
        for n in range(1, len(x["time"]) + 1):
            a, b, _ = extract(y, case, data, n)
            for prior, short in ((x, a), (z, b)):
                assert set(prior) == set(short)
                for k, v in prior.items():
                    np.testing.assert_array_equal(v[:n], short[k])
    return f, target
