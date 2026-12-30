from datetime import UTC, datetime, timedelta

import numpy as np
from bottle_bands import Visit
from optical_cases import calibration, scores


def test_exact_date_cutoff():
    issue = datetime(2026, 11, 19, 14, tzinfo=UTC)
    cutoff = issue.date() - timedelta(days=90)
    prior = [
        Visit(
            "x",
            cutoff - timedelta(days=100 + j),
            cutoff - timedelta(days=1),
            "a",
            "FNU",
            4.0,
            4.0,
        )
        for j in range(10)
    ]
    observations = {("x", v.day): 8.0 for v in prior}
    assert (
        calibration(prior, observations, "x", (1.0, 0.0), issue.timestamp(), 90)[
            "factor"
        ]
        == 2
    )
    prior.append(Visit("x", cutoff - timedelta(days=999), cutoff, "a", "FNU", 4.0, 4.0))
    assert (
        calibration(prior, observations, "x", (1.0, 0.0), issue.timestamp(), 90)["n"]
        == 10
    )
    assert (
        calibration(prior, observations, "x", (1.0, 0.0), issue.timestamp(), 180)["n"]
        == 0
    )


def test_missing_prior_and_zero():
    t = np.array([0.0, 1.0])
    assert scores(t, t, None)["winner"] == "unpaired"
    assert scores(t, t, 0.0)["winner"] == "channel"
    assert scores(t[:0], t[:0], 1.0)["n"] == 0


def test_no_reading_history():
    from optical_cases import audience

    x = np.full(101, np.nan)
    result = audience(np.ones(1), x, x, "OH4", 0, ([], []), {})
    assert result == {"n": 0, "valid_history": 0, "unit": "FNU", "optical_zeros": 0}
