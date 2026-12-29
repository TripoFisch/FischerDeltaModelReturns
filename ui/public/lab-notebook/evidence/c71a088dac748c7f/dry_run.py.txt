"""Synthetic pre-unsealing tests of clock, dual-source and thermal score contracts."""

import numpy as np

from seasonal_inputs import A8, DAY, SITES, SL, TIME, N, trial
from seasonal_models import BASE, STRESSES
from seasonal_report import ALL
from seasonal_score import evaluate, tails, traces


def synthetic():
    lead = list(range(3, 241, 3)) + list(range(246, 337, 6))
    dates = np.arange(3 * N)
    temp = (
        17.0
        + 2 * np.cos(2 * np.pi * dates / DAY)
        + 0.3 * np.sin(2 * np.pi * dates / 49.682404)
    )
    series = np.column_stack(
        [
            dates * TIME,
            np.zeros_like(dates),
            temp,
            np.ones_like(dates),
            np.ones_like(dates),
        ]
    )
    other = series.copy()
    other[:, 2] += 1 + dates / (N * 10)
    other[50, 2] = np.nan
    other[3 * N - 3, 2] = 40.0
    data = {
        s: (v, {"clock": {"eligible": True}}) for s, v in ((SL, series), (A8, other))
    }
    raw = [
        [15.0 + 5 * np.sin(h * np.pi / 12), 15.2 + 5 * np.sin(h * np.pi / 12)]
        for h in lead
    ]
    climate = {"supported": True, "lead_hours": lead, "series": {k: raw for k in SITES}}
    return data, climate


def main():
    data, source = synthetic()
    n = 0
    for j in (1, 2):
        for stress in STRESSES:
            z, models, details = traces(data, j, source, stress)
            assert details["max_change"] == 0 and details["paired"]["eligible"]
            n += details["traces"]
            for site in SITES:
                values = models[site]
                assert set(values) == set(ALL)
                a = z[site]
                if site == SL and stress == "primary":
                    assert abs(values[BASE] - a.obs).max() < 1.0e-8
                for v in values.values():
                    stats = evaluate(a.obs, v, tails(a.obs, a.train))
                    assert len(stats["daily"]) == 14
    sample = data[SL][0].copy()
    sample[N, 0] -= 20.0
    sample[2 * N, 0] -= 60.0
    for j in (1, 2):
        test = trial.window(sample, j, "primary")
        assert test.support["test_n"] == N - 1 and np.isnan(test.obs[0])
    _, found, m = traces({SL: data[SL]}, 1, {"supported": False}, "primary")
    assert not m["paired"]["eligible"] and set(found[SL]).isdisjoint(
        ("same48", "pair", "fortnight24")
    )
    print(
        n,
        "synthetic traces. Clock, masking, linearity, common-mode and missing-source controls passed.",
    )


if __name__ == "__main__":
    main()
