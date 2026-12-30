"""Property checks for the two stocks, the stress limit and the class ledger."""

from pathlib import Path
import json

import numpy as np
from aging import (
    CHOICES,
    DRAG,
    FLOCS,
    MEAN,
    SLOW,
    FAST,
    SPEEDS,
    PAIRS,
    partition,
    exchange,
)
from flocs import combine
from assess import summarize, DATES


def synthetic():
    rng = np.random.default_rng(1281)
    fresh, old, scale, stress, exp = rng.random((5, 10000)) * 5.0
    for ratio in (1.0, 2.0):
        a, b, f, g, t = exchange(fresh, old, scale, stress, ratio, exp)
        for v in (a, b, f, g, t):
            assert np.isfinite(v).all() and v.min() >= 0.0
        np.testing.assert_allclose(a + b + f + g, fresh + old)
        np.testing.assert_allclose(b + g, old + t)
        assert (g[stress <= ratio] == 0).all()
        assert (g[a > 0] == 0).all()
        if ratio == 1.0:
            np.testing.assert_allclose(
                f + g, np.minimum(fresh + old, scale * np.maximum(0.0, stress - 1))
            )
    # Enough time to first erode 1 kg of fresh stock, then only half a step at depth.
    a, b, f, g, t = exchange(*map(np.asarray, ([1.0], [4.0], [1.0], [3.0])), 2.0, 1.0)
    np.testing.assert_array_equal(
        [a, b, f, g, t], [[0.0], [3.75], [1.0], [0.25], [0.0]]
    )
    total = np.ones(6)
    v = np.array([0.4, -0.4, 0.0, 8.0, 0.001, 0.001])
    h = np.array([2.0, 2.0, 1.0, 1.0, 0.0, 1.0])
    width = np.array([3.0, 3.0, 2.0, 8.0, 1.0, 0.0])
    per = total * 5
    for mode in DRAG:
        y = partition(mode, total, v, h, width, per)
        assert y.min() >= 0 and y.max() <= 1 and y[0] == y[1] and y[-1] == 1
        if mode == "width":
            np.testing.assert_allclose(y, [0.6, 0.6, 0.4, 1, 0.2, 1])
        else:
            assert y[2] == 0 and y[3] == 1 and y[4] == 1
    np.testing.assert_allclose(combine(fresh, fresh), fresh)
    np.testing.assert_allclose(combine(SLOW, FAST), MEAN)
    np.testing.assert_allclose(
        combine(SPEEDS["scaled_small"], SPEEDS["scaled_large"]), 0.00025
    )


def receipts(path):
    a, b = [
        json.loads((path / (k + ".json")).read_bytes()) for k in ("scores", "summary")
    ]
    assert tuple(a) == DATES
    assert (
        summarize(
            a, CHOICES + DRAG + FLOCS, CHOICES[2:] + DRAG + ("field", "mean", "scaled")
        )
        == b
    )
    assert b["hold"]["matched"]["periods"] == 13
    assert (
        sum(
            s["observations"]["measured"]
            for r in a.values()
            for s in r["sites"].values()
        )
        == 17745
    )
    orig = json.loads(
        (path.parent / "delta_holland_mud_20261230/results.json").read_bytes()
    )
    for date, row in a.items():
        for site, v in row["sites"].items():
            control = v["scores"]["both"]
            assert v["scores"]["equal"] == control
            assert (
                control["error"] == orig[date]["sites"][site]["scores"]["both"]["error"]
            )
        book = row["ledger"]
        for k, item in book.items():
            c = item["closure"]
            assert item["issue"] == orig[date]["ledger"]["both"]["issue"]
            assert abs(c["relative_error"]) < 1e-7
            np.testing.assert_allclose(c["bed_kg"], -c["exchange"] * 0.001, atol=0.0001)
            np.testing.assert_allclose(
                c["bed_kg"], c["deposited_kg"] - c["eroded_kg"], atol=0.0001
            )
            assert abs(item["local"]["error_kg"]) < 1e-5
            if k in PAIRS:
                p, q = PAIRS[k]
                for name in ("mass_start", "mass_end", "in", "out", "exchange"):
                    assert c[name] == combine(
                        book[p]["closure"][name], book[q]["closure"][name]
                    )
            else:
                for group in ("network", "holland"):
                    assert abs(c[group]["error_kg"]) < 0.0001
                    if k in CHOICES[2:]:
                        assert c[group]["returned_kg"] > 0
    print("Stock, stress, two-class, optical support, control and score checks passed")


if __name__ == "__main__":
    synthetic()
    receipts(Path(__file__).resolve().parent)
