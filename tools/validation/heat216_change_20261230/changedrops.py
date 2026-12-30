"""Orthogonal time partition and exact allocation of an error difference."""

import numpy as np
from history_lock import run
from liberty import pairs
from thermal_point import PAST


def diagnostics(y, e, terms, day):
    if not len(day):
        return None
    assert terms.shape == (3, len(day)) and e.shape == (2, len(day))
    np.testing.assert_allclose(terms.sum(axis=0), e[1] - e[0], atol=1e-9, rtol=0)
    products = terms * (e[1] + e[0])
    allocated = products.mean(axis=1)
    between = []
    for x in e:
        counts = np.bincount(day)
        means = np.bincount(day, weights=x)
        perday = means[day] / counts[day]
        between.append(np.mean(perday**2))
    loss = np.mean(e**2, axis=1)
    assert abs(loss[1] - loss[0] - sum(allocated)) < 1e-8
    return [
        len(day),
        *np.sqrt(loss).tolist(),
        *allocated.tolist(),
        *between,
        float(np.sqrt(np.mean(y**2))),
    ]


class Study:
    name = "changedrops"

    def compute(self, z, controls, idx, y, lead):
        a, b = pairs(lead)
        assert len(b) and np.all(idx[b] - idx[a] == 96)
        observed = y[b] - y[a]
        first = idx[a]
        last = idx[b]
        predictions = np.array([controls["physical"], controls["pair"]])
        e = predictions[:, last] - predictions[:, first] - observed
        terms = (z.regional.parts + z.difference.parts) / 2 - z.original.parts
        delta = terms[:, last] - terms[:, first]
        day = last // 96
        sun = z.original.state.reach.solar_w_m2[PAST:][last] > 0
        out = {}
        for label, mask in (
            ("all", day >= 0),
            ("week1", day < 7),
            ("week2", day >= 7),
            ("sun", sun),
            ("dark", ~sun),
        ):
            out[label] = diagnostics(
                observed[mask], e[:, mask], delta[:, mask], day[mask]
            )
        return out


if __name__ == "__main__":
    run([Study()])
