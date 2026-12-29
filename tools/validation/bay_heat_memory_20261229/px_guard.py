"""Cut off later launches and check that every predictor stays unchanged."""

from collections import defaultdict

import numpy as np
from ri_methods import DAY

from px_methods import estimate, unit
from px_source import read


def guarded(inputs, weather, delay):
    index, history, base, last = inputs
    fit = read("calibration")["both"]
    unit(fit)

    def trial(idx, h, pred, met, n):
        return estimate(idx[: n + 1], h[n], pred[: n + 1], met[n], fit, delay)

    runs = defaultdict(list)
    support = []
    for n in range(len(index)):
        values, eligible = trial(index, history, base, weather, n)
        truncated = history[: n + 1].copy()
        if delay:
            truncated[-1, :, -delay:] = np.nan
        masked, count = trial(
            index[: n + 1], truncated, base[: n + 1], weather[: n + 1], n
        )
        assert count == eligible
        for k, v in values.items():
            np.testing.assert_array_equal(v, masked[k])
            runs[k].append(v + base[n])
        support.append(
            {"start": index[n], "eligible_lag_pairs": eligible, "verified": True}
        )
    forecasts = {k: np.stack(v) for k, v in runs.items()}
    forecasts["last"] = np.broadcast_to(last[..., None], base.shape)
    forecasts["mean"] = np.broadcast_to(history[:, :, -1:], base.shape)
    np.testing.assert_array_equal(base, forecasts["base"])
    return index[:, None] + DAY, forecasts, support
