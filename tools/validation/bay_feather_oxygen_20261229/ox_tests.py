"""Physical checks and a small synthetic cycle without access to any observations."""

import fdmr_py
import numpy as np

from ox_eval import sensitivity
from ox_map import read, save
from ox_models import COLUMNS, output, saturated, transfer
from ox_score import bounds, coverage


def synthetic():
    rng = np.random.default_rng(628)
    temps = np.array([0.0, 10.0, 20.0, 25.0, 30.0])
    ref = saturated(temps)
    np.testing.assert_allclose(ref, [14.62, 11.29, 9.09, 8.26, 7.56], rtol=0, atol=0.02)
    maximum = 0.0
    n = 0
    for v, d in COLUMNS.values():
        for t in temps:
            k = 3.93 * np.sqrt(v) / d**1.5 * 1.024 ** (t - 20)
            for initial in (0.0, 6.0, 9.5, 17.0):
                for sink in (0.0, 0.1):
                    limit = saturated(t) - sink / k
                    ref = max(0.0, limit + (initial - limit) * np.exp(-k / 24.0))
                    actual = fdmr_py.bio_step_dissolved_oxygen(
                        initial, t, v, d, sink, 3600.0
                    )
                    maximum = max(maximum, abs(actual - ref))
                    n += 1
    assert maximum < 1.0e-10
    hist = np.full((8, 2, 2, 48), 14.0)
    hist[:, :, 1] = saturated(14.0)
    f = {"history": hist, "air": np.full((8, 15), 20.0), "age": 0, "pressure": 1.0}
    t, z = output(f, "weather")
    for a in t.values():
        np.testing.assert_allclose(a, 14.0)
    for k, v in z.items():
        if not k.endswith("demand"):
            np.testing.assert_allclose(v, saturated(14.0))
    # A tagged upstream increment appears at exactly the prescribed future hour.
    x = np.zeros((2, 2, 48))
    x[:, 1, -1] = 1.0
    for lag in read("path")["lag_hours"].values():
        a = transfer(x, np.zeros((2, 2, 336)), lag)
        assert np.all(a[:, 0, lag - 1] == 1) and np.count_nonzero(a) == 2
    hist += rng.random(hist.shape) * 0.03
    truth = {
        "temp": np.full((8, 2, 336), 14.0),
        "oxygen": np.full((8, 2, 336), 10.0),
        "flag": np.zeros((8, 2, 336), bool),
        "time": np.arange(8 * 336).reshape(8, 336),
    }
    truth["oxygen"] += rng.normal(size=truth["oxygen"].shape) * 0.2
    truth["temp"][0, 0, 1] = truth["oxygen"][0, 0, 1] = np.nan
    sensitivity(f, truth, {"heat": "repeat", "oxygen": "capacity"}, {})
    band = bounds(truth["oxygen"], z["hold"])
    coverage(truth["oxygen"], z["hold"], band)
    save(
        "synthetic",
        {
            "column_cases": n,
            "max_abs_error": maximum,
            "oxygen_methods": len(z),
            "temperature_methods": len(t),
            "pulse_check": "all six delays",
            "missing_data": "partial paired day",
        },
    )


if __name__ == "__main__":
    synthetic()
