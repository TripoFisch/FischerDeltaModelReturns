from dataclasses import replace
from datetime import date, timedelta

import numpy as np
from bottle_bands import Visit, band, error, invert, outcome, panel, prior


def test_split():
    train, test = panel()
    assert len(train) == 91 and len(test) == 93
    assert not set(train).intersection(test)
    for site in {r.site for r in test}:
        assert max(r.day for r in train if r.site == site) < min(
            r.day for r in test if r.site == site
        )


def test_training_rules():
    d = date(2021, 1, 15)
    old = d - timedelta(days=100)
    a = Visit("a", d, None, "one", "FNU", 3.0, 4.0)
    b = replace(a, site="b", day=old, analyzed=old)
    mixed = [
        a,
        b,
        replace(b, analyzed=d),
        replace(b, unit="NTU"),
        replace(b, analyzed=None),
    ]
    assert prior(mixed, a, "elsewhere", "analysis90") == ([b], 2)
    assert not prior(mixed, a, "home", "analysis90")[0]
    assert not prior(mixed, a, "together", "analysis180")[0]
    assert len(prior(mixed, a, "elsewhere", "collection90")[0]) == 3
    assert not prior(mixed, replace(a, method="different"), "method", "analysis90")[0]


def test_quantile():
    v = Visit("a", date(2021, 1, 15), None, "one", "FNU", 10.0, 4.0)
    rows = [replace(v, y=float(k + 10)) for k in range(10)]
    assert band(rows[:9], 2.0, "absolute") is None
    assert band(rows, 2.0, "absolute") == (0.0, 10.0)
    for name in ("absolute", "root", "log"):
        assert np.isclose(invert(7.0, error(7.0, 17.0, name), name)[1], 17.0)
    assert outcome((1, 5), 8) == (0, 1, 4, 34)
    assert outcome((2, 5), 2) == (0, 0, 3, 3)
