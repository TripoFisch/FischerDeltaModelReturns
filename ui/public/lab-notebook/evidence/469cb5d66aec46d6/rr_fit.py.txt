"""Develop only on 2023. Freeze the numerical choices before the later replay."""

import numpy as np

from rr_band import calibration
from rr_data import prepare, sample
from rr_energy import exposed, store
from rr_metrics import alerts, groups, scores
from rr_model import expect, hours, train
from rr_source import check, save


def tests(x, params):
    air = np.zeros((len(x["start"]), 14))
    q = np.full((len(air), 1), 15.0)
    np.testing.assert_array_equal(store(air, q), air)
    out = store(air + 2.0, q)
    assert np.all(np.diff(out, axis=1) >= -1e-11)
    assert np.all((out > 0) & (out < 2.0))
    assert (exposed(q * 0.5) > exposed(q)).all()
    assert (exposed(2 * q) < exposed(q)).all()
    duplicate = x | {"air": np.broadcast_to(x["air"][:, :1, :], x["air"].shape)}
    p, _ = expect(duplicate, params)
    np.testing.assert_array_equal(p["mean"], p["energy"])
    # Unavailable flow retains the measured-day control for every alternative.
    missing = x["history"].copy()
    missing[:, -1, 2] = np.nan
    p, _ = expect(x | {"history": missing}, params)
    for k, v in p.items():
        if k != "hold":
            np.testing.assert_array_equal(v, p["mean"])


if __name__ == "__main__":
    check("pre")
    x, z, counts = sample(2023, prepare(2023), "main")
    parameters = train(x, z)
    tests(x, parameters)
    pred, available = expect(x, parameters)
    index = groups(len(x["start"]))["full"]
    score = scores(z, pred, index)
    trials = {
        k: v["rmse"]
        for k, v in score["all"]["scores"].items()
        if k not in ("hold", "mean")
    }
    chosen = min(trials, key=trials.get)
    save("forecast", {"parameters": parameters, "selected": chosen, "year": 2023})
    save(
        "development",
        {
            "checks": ["equilibrium", "monotone", "missing_flow", "mask_after_issue"],
            "scores": score,
            "thermal": alerts(z, hours(x, pred), index),
            "availability": available,
            "water": counts,
        },
    )
    save("residuals", calibration(z, pred))
    print(chosen, trials[chosen], available)
