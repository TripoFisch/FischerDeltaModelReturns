"""Change the mixed-water increment only. Never add extra water to THA."""

import sys

import numpy as np

from evaluate_spawn import predict_all
from hour_spawn import compare
from predict_spawn import CONTROLS, coefficients, downstream
from prepare_spawn import CASES, sample
from score_spawn import pick, score
from spawn_inputs import read, save

NAMES = ("toward", "midway", "away")
SITES = (6, 7)
REF = (*CONTROLS, "branch_blend")


def lateral(x, t, f, case):
    fit = coefficients(case)[0]
    base = t["branch_blend"]
    q0 = x["history"][:, 10, -1:]
    q = f["prior"][:, 2]
    delta0 = x["history"][:, 5, -1:] - x["riffle"][:, -1:]
    delta = base[:, 5] - base[:, 8]
    proxy = 600 * 0.028316846592
    low0 = np.clip(proxy / np.maximum(1e-3, q0), 0, 1)
    low = np.clip(proxy / np.maximum(1e-3, q), 0, 1)
    change = -(low * delta - low0 * delta0)
    extra = {}
    for name, magnitude in zip(NAMES, (1.0, 0.5, -1.0), strict=True):
        revised = downstream(x, fit, base, 5, change * magnitude)
        revised[:, 5] = base[:, 5]
        np.testing.assert_array_equal(revised[:, :6], base[:, :6])
        np.testing.assert_array_equal(np.isfinite(revised), np.isfinite(base))
        extra[name] = np.clip(revised, 0.5, 35)
    return extra


def run(y, choice):
    assert choice["blend"] == "branch_blend"
    cases = {}
    for case in CASES:
        x, z = sample(y, case)
        t, f, h = predict_all(x, case, choice, False)
        t.update(lateral(x, t, f, case))
        daily = score(t, z["temp"], SITES, (*REF, *NAMES), REF)
        offset = h[choice["profile"]] - h["flat"]
        hourly = {
            k: h[k]
            for k in ("raw", "daily", "flat", choice["profile"], "cycle_branch_blend")
        }
        hourly.update({k: t[k][..., None] + offset for k in NAMES})
        cases[case] = {"daily": daily, "hours": compare(hourly, z["hourly"], SITES)}
        if case == "main" and y == 2023:
            selected, rmse = pick(t, z["temp"], SITES, NAMES)
            save("bank-choice", {"method": selected, "rmse": rmse})
    save("bank-" + str(y), cases)
    print(
        y,
        {
            k: round(cases["main"]["daily"][k]["point"]["all"]["rmse"], 4)
            for k in (*REF, *NAMES)
        },
    )


if __name__ == "__main__":
    choice = read("choice")["selected"]
    if sys.argv[1:] == ["development"]:
        run(2023, choice)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_spawn import verify

        verify()
        for y in (2024, 2026):
            run(y, choice)
    else:
        raise ValueError("Specify development or challenge")
