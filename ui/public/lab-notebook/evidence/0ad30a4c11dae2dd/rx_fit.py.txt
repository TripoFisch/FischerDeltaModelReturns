"""Check the operating calendar and lock equal-weight selection before transfer."""

import numpy as np
from rr_band import calibration
from rr_data import prepare, sample
from rr_metrics import groups, scores

from rx_model import forecast
from rx_schedule import BAND, DAY, aim, marks, move, project
from rx_source import check, save


def dates():
    summary = {}
    for y in (2023, 2024, 2026):
        t = marks(y)
        target = aim(y, t)
        np.testing.assert_allclose(
            target[:, :2] * 9 / 5 + 32,
            [[60, 58], [58, 52], [52, 51]],
            rtol=0,
            atol=1e-10,
        )
        prior = aim(y, t - DAY)
        np.testing.assert_array_equal(prior[:, 0], prior[:, 1])
        np.testing.assert_allclose(
            move(target)[:, 0] * 9 / 5, [-2.0, -6.0, -1.0], rtol=0, atol=1e-10
        )
        for n in (1, 3, 7):
            for k in ("early", "centered", "on"):
                x = aim(y, t, n, k)
                assert (move(x) <= 1e-10).all()
                v = project(x[:, 0], x, width=BAND) + x[:, :1]
                assert (abs(v - x[:, 1:]) <= BAND + 1e-10).all()
                a = project(x[:, 0], x, bounded=True)
                np.testing.assert_allclose(a, move(x), rtol=0, atol=1e-10)
        summary[str(y)] = {
            "water_day_start_utc_seconds": t,
            "before_and_after_c": target[:, :2],
        }
    save("dates", summary)


if __name__ == "__main__":
    check("pre")
    dates()
    inputs, z, _ = sample(2023, prepare(2023), "main")
    choices, _, n = forecast(2023, inputs)
    # Retain the prior estimate whenever the source has no measured support.
    absent = inputs["history"].copy()
    absent[:, -1, 1] = np.nan
    frozen = forecast(2023, inputs | {"history": absent})[0]
    for name, v in frozen.items():
        if name not in ("hold", "mean"):
            np.testing.assert_array_equal(v, frozen["clear"])
    stats = scores(z, choices, groups(len(inputs["start"]))["full"])

    def value(k):
        return np.mean(
            [
                stats[l]["scores"][k]["rmse"] / stats[l]["scores"]["clear"]["rmse"]
                for l in ("all", "day14")
            ]
        )

    ranking = {k: value(k) for k in choices if k not in ("mean", "hold")}
    best = min((k for k in ranking if k != "clear"), key=ranking.get)
    selected = best if ranking[best] < 1 - 1e-10 else "clear"
    save(
        "choice",
        {
            "training": 2023,
            "selected": selected,
            "alternative": best,
            "ranking": ranking,
            "counts": n,
            "scores": stats,
        },
    )
    save("residuals", calibration(z, choices))
    print(n, selected, best, ranking[best])
