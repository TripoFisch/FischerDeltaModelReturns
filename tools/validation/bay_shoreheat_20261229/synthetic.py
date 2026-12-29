"""Checks for submerged trajectories using only generated inputs, without reading gauges."""

import numpy as np

from heat_core import ALL, diagnostics, light, predict
from stations import CREEK, PIERS
from thermal_score import TESTS, clock


def synthetic():
    diag = diagnostics()
    print(diag)
    assert light("2016111500", 37.0).mean() < light("2017031500", 37.0).mean()
    lead = np.arange(3, 337, 3)
    profile = 16.0 + np.sin(lead / 4.0)
    site_air = {
        "supported": True,
        "lead_hours": lead.tolist(),
        "series": {
            s: np.column_stack((profile, profile)).tolist() for s in CREEK + PIERS
        },
    }
    traces = 0
    for site in (CREEK[0], PIERS[0]):
        pier = site in PIERS
        record = np.ones((42 * (240 if pier else 96), 2))
        record[:, 0] = 16.0
        for j in (1, 2):
            for stress in TESTS:
                metadata, history, target = clock(record, j, pier, stress, False)
                checks, dark, unseen = clock(record, j, pier, stress, True)
                assert metadata["eligible"] and checks["eligible"]
                assert np.array_equal(history[0], dark[0], equal_nan=True)
                assert np.isfinite(target).all() and not np.isfinite(unseen).any()
                x, meta = predict(
                    "2016111500",
                    37.0,
                    *history,
                    site_air,
                    site,
                    stress,
                    metadata["day"],
                )
                assert np.allclose(x["last"], 16.0)
                assert np.allclose(x["mixed_relax"], 16.0)
                assert abs(meta["mean_rate_times_72h"] - 1.0) < 1.0e-8
                assert len(x) == len(ALL)
                traces += len(x)
    print(traces, "generated forecast traces")


if __name__ == "__main__":
    synthetic()
