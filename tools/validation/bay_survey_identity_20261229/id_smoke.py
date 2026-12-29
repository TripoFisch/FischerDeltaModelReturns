"""Toy geometry checks independent of field observations and labels."""

import numpy as np
from fdmr_store import ChannelMeasurement
from sv_measure import Visit
from sv_models import design

from id_sections import (
    EXTENSIONS,
    Storage,
    composite,
    visit_weights,
    weighted,
)
from id_sources import Feature, save


def row(j, q, visit):
    obs = ChannelMeasurement(
        1500000000 + j * 2500, q, 100.0 + q * 0.3, 25.0 + q * 0.01, None
    )
    meta = Visit(obs, str(visit), str(j), "test", "test", 10.0, "Upstream", "test")
    return Feature("synthetic", str(j), meta, "primary", float(obs.t), None, {})


def run():
    example = [row(i, q, i) for i, q in enumerate(np.geomspace(1.0, 300.0, 24))]

    def fit(d):
        x = np.log([v.m.flow for v in d])
        y = np.log([[r.m.width, r.m.area] for r in d])
        return weighted(design(x), y, visit_weights(d))

    b = fit(example)
    repeated = fit([*example, *[example[8]] * 9])
    np.testing.assert_allclose(b, repeated, atol=1.0e-12, rtol=0.0)
    # Two components at the same instant. Negative flow in a side
    # channel must never be converted into positive delivery.
    trial = row(1, -0.5, 1)
    merged = composite([example[1], trial])
    assert len(merged) == 1
    assert np.isclose(merged[0].flow, example[1].m.flow - 0.5)
    # A gate must depend on visits and their signs, not row counts.
    eligible = Storage(
        [*example, row(40, -2.0, 40), row(41, -3.0, 41), row(42, -4.0, 42)]
    )
    insufficient = Storage([*example, *[row(41, -3.0, 41)] * 5])
    assert eligible.allowed and not insufficient.allowed
    t = np.array([1500000000.0, 1600000000.0])
    for k in EXTENSIONS:
        both = eligible.predict(t, np.array([0.0, 0.0]), k)
        assert np.all(np.isfinite(both)) and np.min(np.exp(both)) > 0.0
    save(
        "synthetic",
        {
            "weight_change": np.max(abs(repeated - b)),
            "signed_composite": True,
            "threshold_by_visits": True,
            "finite_at_zero": list(EXTENSIONS),
        },
    )


if __name__ == "__main__":
    run()
