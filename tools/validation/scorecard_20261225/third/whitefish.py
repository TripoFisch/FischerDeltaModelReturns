"""Fixed-length cohorts. Compare forward errors, with a common feed and no future fish."""

import json

import numpy as np
from support import experiment, save, stats


def cohorts(prey, k, loss):
    # Exactly the C132 growth, feeding and temperature equations, vectorized
    # over ages. Unit uptake suffices because total burden is linear in intake.
    days = np.arange(365)
    t = 1.045 ** (7.2 - 3.2 * np.cos(2 * np.pi * (days - 45) / 365) - 10)
    age = days[:, None] / 365 + np.arange(26)
    length = 558 * (1 - np.exp(-0.145 * np.maximum(0.25, age + 0.60)))
    mass = np.maximum(8, 9.4e-6 * length**3.08)
    consume = 0.8 * mass * (mass / 300) ** (-0.25) * t[:, None]
    retention = np.exp(-k * t)
    export = np.where(length[305] >= 470, 1 - loss, 1.0)
    burden = np.zeros(26)
    pred = []
    for annual in prey.reshape(-1, 365):
        for i, c in enumerate(annual):
            burden = burden * retention[i] + consume[i] * c
            if i == 235:
                assert length[i, 0] <= 535 <= length[i, -1]
                pred.append(np.interp(535.0, length[i], burden / mass[i]))
            if i == 305:
                burden *= export
        burden[1:] = burden[:-1]
        burden[0] = 0
    return np.asarray(pred)


def score(unit, y):
    def scale(train):
        return (unit[train] @ y[train]) / (unit[train] @ unit[train])

    # Use addition years 2002-04, then advance one year at a time.
    forward = [scale(slice(1, i)) * unit[i] for i in range(4, 7)]
    model = unit * scale(slice(1, 7))
    errors = [
        stats(y[7:][np.arange(8) != i], model[7:][np.arange(8) != i])["rmse"]
        for i in range(8)
    ]
    return {
        "pre_recovery": stats(y[4:7], forward),
        "holdout": stats(y[7:], model[7:]),
        "drop_one_rmse": errors,
        "trajectory": model[1:],
        "decline_pct": 100 * (1 - model[-1] / model[6]),
    }


def main():
    b = experiment(132)
    rows = json.loads(
        (
            b.SOURCE_DIR / "blanchfield2022_lake658_nature_moesm3_to_7_verbatim.json"
        ).read_bytes()
    )["workbooks"]["41586_2021_4222_MOESM3_ESM.xlsx"]["sheets"]["Figure 1b"][1:]
    annual = [r for r in rows if isinstance(r[0], int) and 2001 <= r[0] <= 2015]
    assert [x[0] for x in annual] == list(range(2001, 2016))
    exposure = np.array([x[3] for x in annual], float)
    y = np.array([x[10] for x in annual], float)
    # Missing pre-exposure fish remain missing. Never use them to fit uptake.
    assert np.isfinite(y[1:]).all()
    valid = np.isfinite(exposure)
    prey = np.interp(
        np.arange(15 * 365), (365 * np.arange(15) + 235)[valid], exposure[valid], left=0
    )
    results = {}
    for name, k, s in [
        ("baseline", 0.00022, 0),
        ("spawn", 0.00022, 0.065),
        ("clearance", 0.00042, 0),
        ("joint", 0.00042, 0.065),
    ]:
        results[name] = score(cohorts(prey, k, s), y)
    choice = min(results, key=lambda n: results[n]["pre_recovery"]["rmse"])
    diff = (
        np.array(results["clearance"]["drop_one_rmse"])
        - results["spawn"]["drop_one_rmse"]
    )
    print(
        choice,
        [
            (k, round(v["pre_recovery"]["rmse"], 2), round(v["holdout"]["rmse"], 2))
            for k, v in results.items()
        ],
        diff.round(3),
    )
    save(
        "fish",
        {
            "by_model": results,
            "choice": choice,
            "observed": y[1:],
            "matched_differences": diff,
        },
    )


if __name__ == "__main__":
    main()
