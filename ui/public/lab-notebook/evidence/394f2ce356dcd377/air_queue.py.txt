"""Daily lagged heating and decay toward the locked seasonal forecast."""

from itertools import combinations
from unittest.mock import patch
import numpy as np

import air_response as air
from air_exchange import (
    background,
    daily,
    DAY,
    read,
    PERIODS,
    early,
    proxy,
    sun,
    HERE,
    bounded,
    put,
    factory,
)
from alternate_cycles import DATES
from weather_transfer import lock

METHODS = ("solar", "seasonal", "half5", "paired", "queue", "pulse", "decay", "fade")


def simplex(x, y):
    # Enumerate the nonnegative faces and the sum-to-one boundary.
    choices = [np.zeros(3)]
    for n in range(1, 4):
        for sel in combinations(range(3), n):
            a = x[:, sel]
            unit = np.eye(3)[list(sel)]
            inside = np.linalg.lstsq(a, y, rcond=None)[0]
            if min(inside) >= 0.0 and sum(inside) <= 1.0:
                choices.append(inside @ unit)
            c = np.linalg.lstsq(a[:, :-1] - a[:, [-1]], y - a[:, -1], rcond=None)[0]
            edge = np.r_[c, 1.0 - sum(c)]
            if min(edge) >= 0.0:
                choices.append(edge @ unit)
    best = min(choices, key=lambda p: np.sum((y - x @ p) ** 2))
    assert best.sum() <= 1.0 + 1e-12 and min(best) >= 0.0
    return best


def fit():
    climate = read("climate-coefficients.json")
    normal = read("air-weights.json")["air"]
    raw = read("air-history.json")
    archive = {site: [] for site, coeff in climate.items() if "wave" in coeff}
    for year in PERIODS:
        t = np.array(early(year))
        basis = background(t - DAY / 2)
        weather = np.array([proxy(o, raw) for o in t]) - basis @ normal
        prior = np.convolve(weather, np.ones(3) / 3.0, "valid")[:-1]
        with np.load(HERE / f"climate-{year}.npz") as z:
            for site in archive:
                v = daily(z[site], t) - basis @ climate[site]["wave"]
                series = np.column_stack([v[2:-1], weather[3:], prior, v[3:]])
                archive[site].append(series[np.isfinite(series).all(1)])
    model = {}
    for s, p in archive.items():
        a = np.vstack(p)
        if len(a) < 150:
            continue
        x, y = a[:, :3], a[:, 3]
        simple = np.r_[bounded(x[:, :2], y), 0.0]
        full = simplex(x, y)
        assert np.linalg.norm(y - x @ full) <= np.linalg.norm(y - x @ simple) + 1.0e-10
        model[s] = dict(n=len(y), paired=simple.tolist(), queue=full.tolist())
    put("queue-weights.json", model)
    return model


def forced(weather, p):
    # Index 2 is day zero. A distant warm day can contribute for three
    # more days even after fresh weather input has stopped.
    memory, direct, delay = p
    response = np.zeros(15)
    for d in range(1, 15):
        j = d + 2
        response[d] = (
            memory * response[d - 1]
            + direct * weather[j]
            + delay * np.mean(weather[j - 3 : j])
        )
    return response


def predict(weights, raw):
    base_model = read("air-weights.json")
    original = factory(base_model, raw, {})
    col = original.__globals__["ARMS"].index("half5")

    def run(t, h, base, coeff, met, site):
        values = original(t, h, base, coeff, met, site).reshape(336, -1)
        old, control = values[:, 1], values[:, col]
        out = np.repeat(old[:, None], len(METHODS), axis=1)
        out[:, 0] = values[:, 0]
        out[:, 2] = control
        prior = h[h[:, 0] > t - DAY]
        if (
            "wave" not in coeff
            or len(prior) < 18
            or not np.array_equal(base[:, 5], base[:, 4])
        ):
            assert np.array_equal(old, control)
            return out.reshape(14, 24, -1)
        past = [proxy(t - d * DAY, raw) for d in (2, 1)]
        stamp = t + np.arange(-2, 6) * DAY - DAY / 2
        anomaly = np.r_[past, met[:6]] - background(stamp) @ base_model["air"]
        assert np.isfinite(anomaly).all()
        weather = np.r_[anomaly, np.zeros(9)]
        anchor = prior[-1, 0]
        future = t + sun.HOURS * 3600
        drift = (background(future) - background(np.array([anchor]))) @ coeff["wave"]
        excess = (
            prior[:, 1].mean() - background(np.array([t - DAY / 2]))[0] @ coeff["wave"]
        )

        def delta(p):
            return np.interp(sun.HOURS, np.arange(15) * 24, forced(weather, p))

        if site in weights:
            for j, key in enumerate(("paired", "queue"), 3):
                p = weights[site][key]
                temp = (
                    base[:, 2]
                    + drift
                    + excess * (p[0] ** ((future - anchor) / DAY) - 1.0)
                    + delta(p)
                )
                out[:, j] = 0.5 * (old + temp)
        a = base_model["sites"][site]
        r = a["memory"]
        out[:, 5] = old + 0.5 * delta([r, a["gain"], 0.0])
        out[:, 6] = old + (control - old) * r ** (sun.HOURS / 24.0)
        out[:, 7] = old + (control - old) * r ** np.maximum(0.0, sun.HOURS / 24.0 - 5.0)
        assert np.isfinite(out).all()
        return out.reshape(14, 24, -1)

    return run


def check():
    x = np.eye(17)[3]
    a = forced(x, [0.0, 0.0, 1.0])
    assert np.array_equal(np.flatnonzero(a), [2, 3, 4]) and np.isclose(a.sum(), 1.0)
    assert np.allclose(forced(x, [0.7, 0.3, 0.0])[1:], 0.3 * 0.7 ** np.arange(14))
    m = np.eye(3)
    for target, fit in [
        ([2.0, -1.0, 0.0], [1.0, 0.0, 0.0]),
        ([0.3, 0.1, 0.4], [0.3, 0.1, 0.4]),
        ([1.0, 1.0, 0.0], [0.5, 0.5, 0.0]),
    ]:
        assert np.allclose(simplex(m, target), fit)


def grade_all():
    check()
    assert read("air-choice.json") == lock()
    weights = fit()
    for label, origin, days, history in [
        ("starts", "air-vintages", air.STARTS, "air-history"),
        ("other", "air-alternate", DATES, "air-recent"),
    ]:
        initial = label == "starts"
        ref = (
            read("air-exchange.json")
            if initial
            else read("air-transfer.json")["groups"]
        )
        weather = read(origin + ".json")
        fn = predict(weights, read(history + ".json"))
        out = {}
        with (
            patch.object(air, "predict", fn),
            patch.object(air, "MODES", METHODS),
            patch.object(air, "STARTS", days),
        ):
            for k, old in ref.items():
                y, g = k.split("-")
                r = out[k] = air.grade(
                    int(y) if y != "event" else 2024, weather, g, event=y == "event"
                )
                for b, v in r["stats"].items():
                    for p in ("solar", "seasonal", "half5"):
                        for met, value in v[p].items():
                            ref_metric = old["stats"][b][p][met]
                            assert abs(value - ref_metric) < 1.0e-12, (
                                k,
                                b,
                                p,
                                met,
                                value,
                                ref_metric,
                            )
                print(label, k, [a for a, v in r["checks"].items() if v["safe"]])
        put("queue-" + label + ".json", out)


if __name__ == "__main__":
    grade_all()
