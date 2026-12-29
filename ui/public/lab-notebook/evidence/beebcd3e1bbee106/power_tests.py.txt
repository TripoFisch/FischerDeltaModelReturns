"""Check mass, orientation, uniform forcing and freshwater before any replay."""

import json
import numpy as np
from powered import Powered as Circulation


def check(law, field, flowing, flipped):
    length = np.array([200., 350., 300., 450., 260.])
    a = np.array([0, 1, 1, 2, 3])
    b = np.array([1, 2, 3, 4, 4])
    weight = np.array([1., .6, .4, .6, .4])
    if flipped:
        a, b = b, a
    calc = Circulation(a, b, weight, length, 300., law)
    c = field.copy()
    v = length * np.array([120., 95., 82., 27., 128.])
    start = c @ v
    for i in range(300):
        u = np.full_like(c, .65*np.sin(i*.05) if flowing else 0.)
        c = calc.step(c, v, -u if flipped else u)
        assert abs((c@v)-start) <= max(1, start)*1.e-12
        assert c.min() >= 0 and c.max() <= field.max() + 1.e-8
    if field.min() == field.max():
        np.testing.assert_allclose(c, field, atol=1.e-9, rtol=0)
    else:
        assert c[-1] > 0 and c[0] < field[0]
    return c, calc.stats


if __name__ == "__main__":
    rows = []
    fields = [np.zeros(5), np.full(5, 1500.), np.array([23000., 19000., 0., 0., 0.])]
    for mode in ("ordinary", "paid", "reverse", "buoyancy"):
        for i, x in enumerate(fields):
            for tide in (False, True):
                normal, stats = check(mode, x, tide, False)
                reversed_result, _ = check(mode, x, tide, True)
                np.testing.assert_allclose(normal, reversed_result, atol=1.e-9, rtol=0)
                rows.append(dict(law=mode, field=i, tide=tide, **stats))
    with open("power-checks.json", "w") as f:
        json.dump(rows, f, indent=2)
        f.write("\n")
