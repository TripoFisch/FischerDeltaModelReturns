"""Keep the issued anomaly integral or the modeled final thermal state constant."""

from unittest.mock import patch

import numpy as np
from annual_memory import (
    LEAD,
    MET,
    K,
    drive,
    eligible,
    energy,
    paired,
    partition,
    pulse,
    sc,
    trial,
)


def centered(delta, retention):
    a = delta - delta.mean()
    weeks = delta.reshape(2, 7)
    b = (weeks - weeks.mean(axis=1, keepdims=True)).ravel()
    # The last day's pulse is the exponentially weighted sum of previous doses.
    p = retention ** np.arange(13, -1, -1)
    c = delta - (p @ delta) / p.sum()
    assert (
        abs(a.sum()) < 1e-9
        and np.max(abs(b.reshape(2, 7).sum(axis=1))) < 1e-9
        and abs(p @ c) < 1e-9
    )
    return {"center": a, "weeks": b, "endpoint": c}


def run():
    x, rho = eligible()
    old, counts, weights = trial(x, rho, False)
    proposals = {
        "entry": old["entry"],
        **{k: x["direct"].copy() for k in ("center", "weeks", "endpoint")},
    }
    for i in range(6, len(x["times"])):
        delta = drive(x["sky"][i - 6 : i + 1, 0, :], x["sky"][i])[0]["carry"]
        baseline = energy(x, x["times"], i)
        for j, s in enumerate(sc.NAMES):
            if not x["active"][i, j]:
                continue
            fixed, dose, _ = partition(x, rho, i, j, baseline)
            gain = MET["sites"][s]["gain"]
            half = 0.5 * rho[j] ** (LEAD / 24)
            np.testing.assert_allclose(
                fixed + half * pulse(dose + gain * delta, rho[j]),
                old["carry"][i, j],
                rtol=0,
                atol=1e-9,
            )
            for k, v in centered(delta, rho[j]).items():
                value = fixed + half * pulse(dose + gain * v, rho[j])
                assert np.isfinite(value).all() and -2 <= min(value) <= max(value) <= 45
                proposals[k][i, j] = value
            assert abs(proposals["endpoint"][i, j, -1] - x["direct"][i, j, -1]) < 1e-9
    evidence = {
        "adjustments": counts,
        "memory": weights,
        "checks": paired(x, proposals),
    }
    with patch.object(sc, "U", K):
        sc.grade(x, proposals, evidence, "changenormal")


if __name__ == "__main__":
    run()
