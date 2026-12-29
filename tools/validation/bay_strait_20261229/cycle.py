"""Actual 09 UTC NOAA station forecasts. No nowcast and no later substitution."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

from collect_strait import LEVELS, RAW, forecast, sha
from forecast_strait import HOUR, MATRIX_NAMES, STORE
from score_strait import evaluate
from shore import forecast_names
from support_strait import civil, dump, timestamp


def available():
    return [r for r in json.loads(Path("cycles.json").read_bytes()) if r["eligible"]]


def fetch():
    for r in available():
        forecast(r["day"])


def read_cycle(day, support):
    filename = "forecast-" + day + ".nc"
    p = RAW / filename
    if not p.exists():
        return None
    stamp = json.loads((RAW / (filename + ".stamp")).read_text())
    assert stamp["sha256"] == sha(p.read_bytes())
    issue = timestamp(day) + 9 * HOUR
    with h5py.File(p) as f:
        assert f["time"].attrs["units"] == b"seconds since 2013-01-01 00:00:00"
        t = f["time"][:] + timestamp("20130101")
        assert np.array_equal(t, issue + np.arange(481) * 360)
        z = f["zeta"]
        assert (
            z.attrs["units"] == b"meters"
            and z.attrs["standard_name"] == b"sea_surface_height_above_geoid"
        )
        names = forecast_names(f)
        x = np.full((49, len(LEVELS)), np.nan)
        for j, s in enumerate(LEVELS):
            if s in names and support[s]["within_500m"]:
                k = names[s]
                assert (
                    abs((float(f["lon"][k]) + 180) % 360 - 180 - support[s]["cell_lon"])
                    < 1e-5
                )
                assert abs(float(f["lat"][k]) - support[s]["cell_lat"]) < 1e-5
                values = z[::10, k]
                x[:, j] = np.where(np.abs(values) < 20, values, np.nan)
    return issue, x


def shape(y, models, minimum):
    # Unavailable geoid offset. Return no absolute score for the native model.
    result = evaluate(y, models, minimum, LEVELS)
    valid = np.isfinite(y)
    for q in models.values():
        valid &= np.isfinite(q)
    n = valid.sum(axis=1)
    valid &= (n >= minimum)[:, None, :]
    n = valid.sum(axis=1)
    eligible = (n > 0).all(1)
    local = {}
    for k, v in models.items():
        err = np.where(valid, v - y, 0)
        shift = err.sum(1) / np.maximum(n, 1)
        local[k] = np.sqrt(
            (np.where(valid, err - shift[:, None, :], 0) ** 2).sum(1) / np.maximum(1, n)
        )
    support = json.loads(Path("shore.json").read_bytes())
    wet = np.array([support[s]["fully_wet"] for s in LEVELS])
    for k, row in list(result["models"].items()):
        delta = local[k][eligible] - local["sfbofs"][eligible]
        current = np.array(row["shape"])
        rival = np.array(result["models"]["sfbofs"]["shape"])
        result["models"][k] = {
            "shape": row["shape"],
            "equal_shape": row["equal_shape"],
            "wet_shape": float(current[wet].mean()),
            "range_error": row["range_error"],
            "station_wins": int(sum(current < rival)),
            "wet_wins": int(sum(current[wet] < rival[wet])),
            "cycle_wins": int(sum(delta.mean(1) < 0)),
            "eligible": len(delta),
        }
    return result


def separated(t, hours):
    chosen = []
    for i, m in enumerate(t):
        if not chosen or m - t[chosen[-1]] >= hours * HOUR:
            chosen.append(i)
    return np.asarray(chosen, dtype=int)


def handoff(harmonic, native):
    """Only forward changes at the issue cycle. No measured target supplied."""
    assert harmonic.shape[1] == 49 and native.shape == harmonic.shape
    delta = native - native[:, :1] - (harmonic - harmonic[:, :1])
    mean = delta[:, -25:].mean(1, keepdims=True)
    slope = delta[:, -12:].mean(1, keepdims=True) - delta[:, 1:13].mean(
        1, keepdims=True
    )
    fade = np.exp(-np.arange(1, 289)[None, :, None] / 36)
    return {"carry": mean, "fade": mean * fade, "first_last": slope * fade}


def run():
    support = json.loads(Path("shore.json").read_bytes())
    c = np.load(STORE / "water-transfer-1.npz")
    alt = np.load(STORE / "orbit-transfer-1.npz")
    obs = np.load("transfer-inputs.npz")
    issues = []
    postings = []
    values = []
    for record in available():
        pair = read_cycle(record["day"], support)
        if pair is not None and pair[0] in c["t"]:
            issues.append(pair[0])
            values.append(pair[1])
            postings.append(timestamp(record["last_modified"]))
    if len(issues) < 10:
        dump("cycles-matched", {"status": "too sparse", "n": len(issues)})
        return
    t = np.array(issues)
    post = np.array(postings)
    ix = np.searchsorted(c["t"], t)
    raw = np.stack(values)
    np.savez_compressed("forecasts.npz", issues=t, published=post, stage=raw)
    target = np.searchsorted(obs["t"], t)
    assert np.array_equal(obs["t"][target], t)
    y = obs["obs"][target[:, None] + np.arange(1, 337)]
    p = obs["external"][target[:, None] + np.arange(1, 337)]
    models = {k: c[k][ix, :48] for k in MATRIX_NAMES}
    models.update({k: alt[k][ix, :48] for k in alt.files if k != "t"})
    models.update(sfbofs=raw[:, 1:], published=p[:, :48])
    detail = {}
    for what, i in [("every", np.arange(len(t))), ("separate", separated(t, 48))]:
        group = {}
        for name, a, b, minimum in (
            ("full", 1, 48, 40),
            ("first", 1, 24, 20),
            ("after_posting", 1, 48, 40),
        ):
            z = y[i, a - 1 : b].copy()
            if name == "after_posting":
                unposted = (
                    t[i, None] + np.arange(1, 49)[None, :] * HOUR <= post[i, None]
                )
                z[unposted] = np.nan
            group[name] = shape(
                z, {k: v[i, a - 1 : b] for k, v in models.items()}, minimum
            )
        detail[what] = group
    detail["issues"] = [civil(v) for v in t]
    detail["posting_delay_s"] = (post - t).tolist()
    detail["separated"] = [civil(v) for v in t[separated(t, 48)]]
    dump("cycles-matched", detail)
    selected = detail["every"]["full"]["models"]
    for k in ["control", "long", "long_both", "published", "sfbofs"]:
        print(
            k,
            round(100 * selected[k]["equal_shape"], 3),
            round(100 * selected[k]["wet_shape"], 3),
            selected[k]["station_wins"],
        )
    # The constant stage offset cancels when differencing. Evaluate hour zero
    # on the same independent tide, without the archived forecast feeding it.
    from orbit import fields

    line, _ = fields("transfer")
    curve = line["long"][target[:, None] + np.arange(49)]
    adjustment = handoff(curve, raw)
    future = alt["long"][ix, 48:]
    hand = dict(
        control=c["control"][ix, 48:],
        long=future,
        **{k: future + v for k, v in adjustment.items()},
    )
    wet = np.array([support[s]["fully_wet"] for s in LEVELS])
    out = {}
    for panel, mask in [("named", np.ones(len(LEVELS), dtype=bool)), ("wet", wet)]:
        for subset, ind in [("all", np.arange(len(t))), ("spaced", separated(t, 360))]:
            results = {}
            for name, a, b in [
                ("extension", 49, 336),
                ("first", 49, 168),
                ("week2", 169, 336),
                ("day14", 313, 336),
            ]:
                truth = y[ind, a - 1 : b][:, :, mask]
                samples = {
                    k: v[ind, a - 49 : b - 48][:, :, mask] for k, v in hand.items()
                }
                results[name] = evaluate(
                    truth, samples, 0.9 * (b - a + 1), np.array(LEVELS)[mask].tolist()
                )
            out[panel + "_" + subset] = results
    out["timestamps"] = [civil(v) for v in t[separated(t, 360)]]
    dump("handoff", out)


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch()
    else:
        run()
