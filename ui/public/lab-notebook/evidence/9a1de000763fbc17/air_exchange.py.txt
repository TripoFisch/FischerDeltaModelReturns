"""Estimate regional air anomalies and fit a constrained daily heat balance."""

from collections import Counter
import json
from unittest.mock import patch

import numpy as np
from air_history import CYCS, early
from heat_climate import DAY, background, daily
import air_response as trial
from air_response import HERE, archive, put, make, sun

PERIODS = (2021, 2022)
ARMS = ("solar", "seasonal") + tuple(
    k + str(d) for k in ("three", "seven", "pulser", "coupled", "half") for d in (5, 14)
)


def read(name):
    return json.loads((HERE / name).read_text())


def bounded(x, y):
    # Exact minimizer in the triangle 0<=memory, gain, memory+gain<=1.
    candidates = []

    def scalar(a, b):
        return float(np.clip(a @ b / (a @ a), 0.0, 1.0)) if a @ a else 0.0

    v = np.linalg.lstsq(x, y, rcond=None)[0]
    if min(v) >= 0 and v.sum() <= 1:
        candidates.append(v)
    a, b = x.T
    m = scalar(a - b, y - b)
    candidates.extend([(m, 1.0 - m), (scalar(a, y), 0.0), (0.0, scalar(b, y))])
    return np.array(min(candidates, key=lambda z: np.sum((y - x @ z) ** 2)))


def proxy(t, records):
    r = records[archive.date(t)]
    if not r["complete"]:
        return np.nan
    assert r["start"] == t
    return np.mean([r["checks"][str(h)]["air"] for h in CYCS])


def fit():
    climate = read("climate-coefficients.json")
    air = read("air-history.json")
    dates = np.concatenate([early(y) for y in PERIODS])
    samples = np.array([proxy(t, air) for t in dates])
    good = np.isfinite(samples)
    normal = np.linalg.lstsq(
        background(dates[good] - DAY / 2), samples[good], rcond=None
    )[0]
    paired = {k: [] for k, r in climate.items() if "wave" in r}
    for y in PERIODS:
        t = np.array(early(y))
        basis = background(t - DAY / 2)
        weather = np.array([proxy(o, air) for o in t]) - basis @ normal
        with np.load(HERE / f"climate-{y}.npz") as z:
            for s in paired:
                residual = daily(z[s], t) - basis @ np.array(climate[s]["wave"])
                rows = np.column_stack((residual[:-1], weather[1:], residual[1:]))
                paired[s].append(rows[np.isfinite(rows).all(1)])
    out = {}
    for site, items in paired.items():
        a = np.vstack(items)
        x = a[:, :2]
        y = a[:, 2]
        if len(a) < 150:
            continue
        memory, gain = bounded(x, y)
        out[site] = dict(
            n=len(y),
            memory=memory,
            gain=gain,
            rmse=np.mean((y - x @ [memory, gain]) ** 2) ** 0.5,
        )
        print(site, len(y), round(memory, 3), round(gain, 3))
    put("air-weights.json", dict(years=PERIODS, air=normal.tolist(), sites=out))


def factory(params, raw, counts):
    locked = make()

    def propose(t, h, base, coeff, met, site):
        model = locked(h, t, coeff, base)[:, 1]
        solar = base[:, 5]
        cycles = base[:, 2]
        out = dict.fromkeys(ARMS, model)
        out["solar"] = solar

        def array():
            a = np.stack([out[k] for k in ARMS], axis=-1)
            assert np.isfinite(a).all()
            return a.reshape(14, 24, -1)

        wave = coeff.get("wave")
        observed = h[h[:, 0] > t - DAY]
        entry = str(t) + "-" + site
        counts[entry] = "eligible"
        if not wave or len(observed) < 18 or not np.array_equal(base[:, 4], solar):
            counts[entry] = "unchanged"
            return array()
        current = observed[:, 1].mean() - background(np.array([t - DAY / 2]))[0] @ wave
        clock = t + np.arange(-6, 15) * DAY - DAY / 2
        normal = background(clock) @ params["air"]
        past = np.array([proxy(t - i * DAY, raw) for i in range(6, 0, -1)])
        anomaly = np.r_[past, met] - normal

        def distribute(response):
            return np.interp(sun.HOURS, np.arange(15) * 24.0, response)

        for horizon in (5, 14):
            for label, n in (("three", 3), ("seven", 7)):
                recent = anomaly[7 - n : 7]
                if np.isfinite(recent).all():
                    reference = recent.mean()
                    carry = coeff["memory"]["1"][0]
                    pulse = np.zeros(15)
                    for d in range(1, 15):
                        excess = anomaly[6 + d] - reference if d <= horizon else 0.0
                        pulse[d] = carry * pulse[d - 1] + (1.0 - carry) * excess
                    out[label + str(horizon)] = model + distribute(pulse)
                else:
                    counts[entry] = "incomplete-" + label
            if site not in params["sites"]:
                continue
            opt = params["sites"][site]
            memory = opt["memory"]
            effect = np.zeros(15)
            for d in range(1, 15):
                addition = opt["gain"] * anomaly[6 + d] if d <= horizon else 0.0
                effect[d] = memory * effect[d - 1] + addition
            target = distribute(effect)
            out["pulser" + str(horizon)] = model + target
            anchor = observed[-1, 0]
            delta = t + sun.HOURS * 3600 - anchor
            drift = (
                background(t + sun.HOURS * 3600) @ wave
                - background(np.array([anchor]))[0] @ wave
            )
            coupled = (
                cycles
                + drift
                + current * (np.power(memory, delta / DAY) - 1.0)
                + target
            )
            out["coupled" + str(horizon)] = coupled
            out["half" + str(horizon)] = 0.5 * (model + coupled)
        return array()

    return propose


def evaluate():
    fit()
    params = read("air-weights.json")
    counts = {}
    method = factory(params, read("air-history.json"), counts)
    with patch.object(trial, "predict", method), patch.object(trial, "MODES", ARMS):
        trial.run("air-exchange")
    put(
        "air-participation.json",
        dict(totals=dict(Counter(counts.values())), series=counts),
    )


if __name__ == "__main__":
    evaluate()
