import numpy as np
from ambient import compare, difference, summarize


def test_gaps():
    x = np.arange(1010, dtype=float)
    x[461] = np.nan
    dy = difference(x)
    assert np.isnan(dy[461:466]).all() and dy[466] == 4
    assert not compare(x, 463, 100)["observed"]
    assert not compare(x, 459, 100)["next_complete"]
    assert not compare(x, 600, 100)["strong"]
    x[600] += 8
    z = compare(x, 600, 100)
    assert z["strong"] and z["delta_C"] == 12 and z["controls"] == 6
    assert "strong" not in compare(x[:150], 45, 100)


def test_both_references():
    strong = {"strong": True, "next_complete": True}
    unit = {"station": {"solar": strong, "tidal": strong}}
    weak = {"station": {"solar": strong, "tidal": {"strong": False}}}
    assert summarize([unit, unit, weak], "station")["passes"]
    assert not summarize([unit, weak, weak], "station")["passes"]
    assert not summarize([unit, unit], "station")["passes"]
