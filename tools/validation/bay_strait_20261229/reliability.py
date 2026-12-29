"""Alternative atmospheric confidence weights. All coefficients fixed across sites."""

import calendar
import datetime as dt
import sys
from functools import lru_cache

import numpy as np

from atmos import ALTERNATE, DATES, H
from barometer import GRAVITY, RHO
from collect_strait import coops, get
from repeat_pressure import fields, run
from support_strait import dump, number, read, timestamp

METHODS = ("slow", "exponential", "linear", "seasonal")


def month(m):
    last = 28 if m == 12 else calendar.monthrange(2022, m)[1]
    return f"2022{m:02}01", f"2022{m:02}{last:02}", last


def retrieve():
    for m in range(1, 13):
        start, end, _ = month(m)
        get(start + "-pressure", coops("9414290", "air_pressure", start, end))


def cycle(t):
    # Calendar year fraction in the prior. Leap days alter only the fraction.
    a = dt.datetime.fromtimestamp(int(t), dt.UTC)
    start = timestamp(str(a.year) + "0101")
    stop = timestamp(str(a.year + 1) + "0101")
    phase = 2 * np.pi * (t - start) / (stop - start)
    return [1, np.sin(phase), np.cos(phase)]


@lru_cache
def fit():
    monthly = []
    design = []
    for m in range(1, 13):
        start, end, days = month(m)
        entries = read(start + "-pressure")["data"]
        times = timestamp(start), timestamp(end) + 86400
        valid = {}
        for r in entries:
            stamp = timestamp(r["t"])
            assert times[0] <= stamp < times[1]
            if r["f"] == "0,0,0" and np.isfinite(number(r["v"])):
                assert stamp not in valid
                valid[stamp] = number(r["v"]) * 100
        target = days * 240
        if len(valid) < 0.75 * target:
            raise ValueError(f"missing hourly support in {start}")
        mu = float(np.mean(list(valid.values())))
        monthly.append(
            {"month": start, "eligible": len(valid), "requested": target, "mean_pa": mu}
        )
        design.append(cycle(sum(times) / 2))
    coef = np.linalg.lstsq(design, [r["mean_pa"] for r in monthly], rcond=None)[0]
    dump("pressure-prior", {"months": monthly, "coefficient_pa": coef.tolist()})
    return coef


def uncertainty(day):
    f, audit = fields(day)
    if f is None:
        return None, audit
    import json
    from pathlib import Path

    doc = json.loads(Path(f"weather-{day}.json").read_bytes())
    prior = doc["earlier"]["mean_pa"]
    h = np.arange(1, 337)
    weight = np.exp(-h / (7 * 24))[:, None]
    linear = (1 - h / 336)[:, None]
    climatology = np.array([cycle(timestamp(day) + (9 + i) * H) for i in h]) @ fit()
    long = -(climatology[:, None] - prior) / (RHO * GRAVITY)
    slow = f["slow"]
    return {
        "slow": slow,
        "exponential": slow * weight,
        "linear": slow * linear,
        "seasonal": slow * weight + long * (1 - weight),
    }, audit


def test_weights():
    w, _ = uncertainty("20230402")
    np.testing.assert_allclose(w["exponential"][167], w["slow"][167] / np.e)
    np.testing.assert_allclose(w["linear"][-1], 0)


if __name__ == "__main__":
    if "collect" in sys.argv:
        retrieve()
    print(fit())
    for year in (2023, 2024):
        for name, group in (
            ("primary", DATES),
            ("shift", ALTERNATE),
            ("total", DATES + ALTERNATE),
        ):
            run(
                year,
                functions=uncertainty,
                names=METHODS,
                base="weight-" + name,
                group=group,
            )
