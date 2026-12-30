"""Synthetic verification of one-direction flow and tidal reversal."""

import numpy as np
import pytest
from excess import MODES, Mixed, Parcels, route
from return_flow import combined


def test_reverse_partial_parcel_then_full_ebb():
    p = Parcels(100.0, 0.0)
    assert p.exchange(40.0, 10.0) == 0.0
    assert p.exchange(40.0, 20.0) == 0.0
    assert p.exchange(-60.0, 0.0) == 1.0
    assert p.inventory() == pytest.approx(0.2)
    assert p.exchange(-150.0, 0.0) == pytest.approx(0.2)
    assert p.inventory() == 0.0
    assert p.exchange(250.0, 10.0) == pytest.approx(1.5)
    assert p.inventory() == pytest.approx(1.0)


def test_exact_mixed_solution():
    p = Mixed(100.0, 10.0)
    out = p.exchange(-100.0, 0.0)
    assert out == pytest.approx(1.0 - np.exp(-1.0))
    assert p.inventory() == pytest.approx(np.exp(-1.0))
    assert p.exchange(0.0, 0.0) == 0.0


def test_half_tide_retains_excess_and_returns_it():
    flow = np.array([1.0, 0.0, -1.0])
    profile = np.tile([10.0, 30.0], (len(flow), 1))
    x, detail = route("parcels", 200.0, 0.0, flow, profile)
    assert x[0] == pytest.approx(10.0)
    totals = detail["full"]
    assert totals["gross_sea_in_kg"] == 6.0
    assert totals["returned_kg"] == 3.0
    assert totals["delivered_kg"] == 3.0
    assert totals["final_kg"] == 0.0


def test_no_filter_of_common_signal_and_nonnegative_remainders():
    rng = np.random.default_rng(999)
    q = rng.normal(size=251) * 80
    simple = np.tile([10.0, 10.0], (len(q), 1))
    complex_ = rng.uniform(0, 70, (len(q), 2))
    for m in MODES:
        plain, x = route(m, 111.0, 0.0, q, simple)
        np.testing.assert_allclose(plain, 10.0)
        assert x["full"]["returned_kg"] == 0.0
        v, result = route(m, 111.0, 10.0, q, complex_)
        z = result["full"]
        assert v.min() >= 0
        assert z["gross_sea_in_kg"] + z["initial_kg"] == pytest.approx(
            z["delivered_kg"] + z["returned_kg"] + z["final_kg"]
        )
    with pytest.raises(ValueError):
        route("mixed", 10.0, 0.0, q, -simple)


def test_full_budget_includes_ebb_and_storage_once():
    a = {
        "gross_in": 50.0,
        "gross_out": 22.0,
        "model_sea_export": 1.0,
        "suspended": 6.0,
        "bed": 4.0,
    }
    z = {
        "gross_in": 55.0,
        "gross_out": 26.0,
        "model_sea_export": 4.0,
        "suspended": 8.0,
        "bed": 3.0,
    }
    storage = {
        "initial_kg": 1.0,
        "final_kg": 2.0,
        "gross_sea_in_kg": 7.0,
        "returned_kg": 2.0,
        "delivered_kg": 4.0,
    }
    ledger = combined(a, z, storage)
    assert ledger["relative"] == 0.0 and ledger["combined_sea_export_kg"] == 5.0
    with pytest.raises(ValueError):
        combined(a, z, storage | {"returned_kg": 0.0})


@pytest.mark.parametrize("mode", ("mixed", "parcels", "occupied", "longer", "shorter"))
def test_identical_steady_half_steps(mode):
    # Halve flux and duplicate steps to carry identical volumes at the
    # same inlet concentration. Test exit integrals, not step-end samples.
    flow = np.array([1.0, 2.0, 0.1, -0.5, -0.2, -1.8, 2.0, -0.6])
    profile = np.array(
        [
            [8.0, 30.0],
            [7.0, 9.0],
            [8.0, 2.0],
            [10.0, 40.0],
            [8.0, 22.0],
            [9.0, 19.0],
            [12.0, 18.0],
            [4.0, 5.0],
        ]
    )
    _, a = route(mode, 265.0, 2.0, flow, profile)
    _, b = route(
        mode, 265.0, 2.0, np.repeat(flow / 2, 2), np.repeat(profile, 2, axis=0)
    )
    for key, amount in a["full"].items():
        assert b["full"][key] == pytest.approx(amount, abs=1e-11, rel=1e-11)
