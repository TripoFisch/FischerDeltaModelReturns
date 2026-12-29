"""Seasonal anomaly calibration and a common-date comparison to the prior archive."""

import numpy as np
from dynamic_source import forecast
from forcing_source import RANGE, normal, observed, stamp
from mt_data import prepare
from predict_spawn import policy
from prepare_spawn import SITES
from px_fit import fit, pulse

from cp_source import BIO, FIT, PX, TS, YEARS, check, read, save


def ref(clock):
    return read("source-fits", TS)["civil" if clock == "civil" else "main"]


def departures(stamps, hist, params):
    basis = normal(stamps)
    correction = basis @ np.asarray(params["annual"])[:8].T
    return hist - correction.transpose(0, 2, 1)


def calibration(year, clock):
    t, daily, _, _, _ = observed(year, clock)
    indices = np.searchsorted(t, stamp(f"{year}-08-01")) + np.arange(111)
    assert t[indices[-1]] == stamp(f"{year}-11-19")
    # Pulse uses a full day of additional delay. The fitted response spans
    # the lead from the observation itself, as in the earlier annual fit.
    now = indices - 1
    old = now[:, None] + np.arange(-7, 1)
    target = now[:, None] + RANGE
    f = ref(clock)
    history = departures(t[old], daily[old, :8].transpose(0, 2, 1), f)
    future = departures(t[target], daily[target, :8].transpose(0, 2, 1), f)
    z, _ = pulse(history)
    return z, history[:, :, -1:] - future


def overlap(year):
    # Do not extrapolate the spring control objective. This test merely
    # reproduces the earlier comparison on its original 39 launch dates.
    assert read("choice", BIO)["selected"]["policy"] == "weekly"
    x, _, pred = prepare(year)
    f = ref("main")
    base = forecast(x, f, "main")["fortnight"][:, :8]
    tr = dict(policy(x, f, base))["weekly"]
    value = 0.5 * (tr[:, :5] + base[:, :5])
    old = pred["t_branch_blend"][:, :5]
    np.testing.assert_allclose(value, old, rtol=0, atol=1e-10)
    return {
        "launches": len(x["time"]),
        "n": np.isfinite(old).sum(),
        "max_difference": np.nanmax(abs(value - old)),
        "distinct_starts": len(np.unique(x["time"])),
    }


def training():
    check("pre")
    earlier = read("calibration", PX)
    assert earlier["sites"][:8] == SITES[:8]
    assert earlier["years"] == list(FIT)
    source = earlier["both"]["models"]["pulse"]
    a = np.asarray(source["bounded"])[:8]
    assert np.asarray(source["support"])[:8].all()
    out = {"earlier": a, "sites": SITES[:8]}
    for mode in ("main", "civil"):
        individual = [calibration(y, mode) for y in FIT]
        one, two = individual
        out[mode] = {str(y): fit(*v) for y, v in zip(FIT, individual, strict=True)}
        out[mode]["both"] = fit(
            np.concatenate([one[0], two[0]]), np.concatenate([one[1], two[1]])
        )
        b = out[mode]["both"]
        print(
            mode,
            b["counts"].min(),
            b["counts"].max(),
            b["bounded"][:, -1].round(3).tolist(),
        )
    save("response", out)
    checks = {str(y): overlap(y) for y in YEARS}
    save("overlap", checks)
    print(checks)


if __name__ == "__main__":
    training()
