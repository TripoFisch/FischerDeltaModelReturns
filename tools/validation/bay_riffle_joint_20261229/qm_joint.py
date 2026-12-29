"""Use existing algorithms as-is and verify their common issue and date support."""

import numpy as np
from qh_history import median
from qj_restore import project
from qk_data import inputs
from qk_delay import model
from rr_data import sample

from qm_source import QH, QK, read


def assemble(y, mode, archive):
    physical, z = inputs(y, mode)
    mean, s = model(physical, read("choice", QK))
    x, ref, _ = sample(y, archive, mode)
    for k in ("hours", "daily", "dates", "clean"):
        np.testing.assert_array_equal(z[k], ref[k])
    np.testing.assert_array_equal(x["start"], physical["start"])
    np.testing.assert_array_equal(x["cycle"][:, -1], physical["cycle"])
    prior, _, partial, _ = project(x, mean["now"])
    available = x["cycle"][:, -7:]
    typical, n = median(available, np.zeros_like(physical["cycle"]))
    delta = mean["incoming"] - mean["now"]
    bounded = prior["flat"]
    held = mean["mean"][..., None] + (bounded - mean["now"][..., None])
    base_median = mean["now"][..., None] + typical[:, None, :]
    p = {
        "hold": held,
        "bounded": bounded,
        "median": base_median,
        "measured": bounded + delta[..., None],
        "joint": base_median + delta[..., None],
        "full_lag": mean["volume"][..., None] + typical[:, None, :],
        "gaps": prior["median"] + delta[..., None],
        "harmonics": prior["harmonic"] + delta[..., None],
    }
    for k, v in p.items():
        key = (
            "mean"
            if k == "hold"
            else "now"
            if k in ("bounded", "median")
            else "volume"
            if k == "full_lag"
            else "incoming"
        )
        np.testing.assert_allclose(v.mean(-1), mean[key], atol=1e-10, rtol=0)
    return (
        z,
        p,
        {
            "travel": s["volume"]["valid"],
            "partial": partial.sum(),
            "weekly_support": (n > 0).sum(),
        },
    )


def align(y, main, daily):
    earlier = read(f"hourly-{y}", QH)
    volume = read(f"errors-{y}", QK)["full"]
    for lead in ("all", "day14"):
        for k, v in (("cycle", "bounded"), ("mean", "hold"), ("median", "median")):
            a = earlier[lead]["scores"][k]
            b = main[lead]["scores"][v]
            for metric in ("hourly", "sixth"):
                np.testing.assert_allclose(
                    a[metric]["rmse"], b[metric]["rmse"], rtol=0, atol=1e-10
                )
            assert a["event"] == b["event"]
        for k, v in (
            ("now", "bounded"),
            ("incoming", "joint"),
            ("volume", "full_lag"),
            ("mean", "hold"),
        ):
            a = volume[lead]["scores"][k]["rmse"]
            b = daily[lead]["scores"][v]["rmse"]
            np.testing.assert_allclose(a, b, rtol=0, atol=1e-10)
