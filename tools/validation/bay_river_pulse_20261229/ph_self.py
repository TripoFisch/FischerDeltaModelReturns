"""Closed-system invariants and chronology counterexamples, no target scores."""

import numpy as np

from ph_issues import HISTORY, issue
from ph_model import formulas, options, translate
from ph_sources import GEOM, save


def run():
    x = np.full((5, 400), 150.0)
    x[1, 180:196] = 2100
    x[2, :] = 0
    x[3, 180:300] = 800
    x[4] = np.linspace(100.0, 1700.0, 400)
    a = np.repeat(x[0, :, None], 3, axis=1)
    issued = np.full((236, 3), 275.0)
    j = 200
    prior, age = issue(a, j, issued)
    a[j - 1 :] = 1234
    assert np.array_equal(prior, issue(a, j, issued)[0])
    assert age == [2] * 3
    assert np.all(prior[HISTORY] == 150) and np.all(prior[HISTORY + 1 :] == 275)
    controls = {
        k: [
            {a: v for a, v in formulas(i, k).items() if np.isscalar(v)}
            for i in range(2)
        ]
        for k in GEOM
    }
    output = {}
    for k in options():
        outcomes = []
        for reach in (0, 1):
            p, b = translate(x, reach, k)
            diff = np.abs(p[1] - p[0])
            assert 0 <= p.min() and np.ptp(p[0]) < 1e-7
            assert np.all(diff[:180] < 1e-7) and diff.max() > 1
            assert np.ptp(p[2]) < 1e-7
            outcomes.append(
                {
                    "max_abs_residual_m3": max(abs(v) for v in b["residual"]),
                    "constant_max_spread": np.ptp(p[0]),
                    "dry_input_downstream_after_lateral": p[2, 0],
                    "pulse_first_change": int(np.argmax(diff > 1e-7)),
                    "pulse_peak": int(np.argmax(diff)),
                }
            )
        output[k] = outcomes
    save(
        "synthetic",
        {
            "cutoff_counterexample": "passed",
            "static_clock_hours_and_lengths": controls,
            "cases": output,
        },
    )
    print("checked", len(output), "variants")


if __name__ == "__main__":
    run()
