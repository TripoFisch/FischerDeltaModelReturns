"""Collect daily diagnostic traces after a run, without supplying scores to the solver."""

import sys
from unittest.mock import patch

import bay_data
import numpy as np
import rhine
from support import save, utc


def traces(key):
    channels = {}

    def capture(label, obs, model, per_day):
        observations, predictions = (
            np.asarray(q).reshape(-1, per_day) for q in (obs, model)
        )
        assert np.isfinite(observations + predictions).all()
        channels[label] = {
            "mean": [observations.mean(1), predictions.mean(1)],
            "peak": [observations.max(1), predictions.max(1)],
            "rmse": np.sqrt(np.mean((observations - predictions) ** 2, axis=1)),
        }

    if key in ("mixed", "column"):
        from flushing import trial

        score = bay_data.score

        def observe(period, data):
            result = score(period, data)
            obs = bay_data.observations(period)
            for i, label in enumerate(("upper", "lower")):
                capture(label, obs[bay_data.SPIN :, i], data[bay_data.SPIN :, i], 96)
            return result

        with patch.object(bay_data, "score", observe):
            summary = (
                trial("flood", key)
                if key == "column"
                else bay_data.control("flood", key)
            )
        scores = summary["all"]
        first = utc(bay_data.clock("flood")[bay_data.SPIN])
    elif key in ("prior", "local"):
        stats = rhine.stats

        def measure(y, m):
            if len(channels) < 3:
                capture(("upper", "middle", "lower")[len(channels)], y, m, 144)
            return stats(y, m)

        with patch.object(rhine, "stats", measure):
            result = rhine.simulate("jan25", key)
        scores = result["scores"]
        first = result["start"]
    else:
        raise ValueError(key)
    for name, row in channels.items():
        assert np.isclose(np.sqrt(np.mean(row["rmse"] ** 2)), scores[name]["rmse"])
    save("daily_" + key, {"first": first, "channels": channels})


if __name__ == "__main__":
    for key in sys.argv[1:]:
        traces(key)
