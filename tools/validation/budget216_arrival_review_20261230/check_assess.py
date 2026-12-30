import math

import pytest
from assess import close_volume, gate, pooled


def test_gaps_weighted_once():
    assert pooled(
        [{"n": 0}, {"n": 1, "error": 3.0}, {"n": 3, "error": 1.0}], "error"
    ) == math.sqrt(3.0)


def test_no_water_created():
    v = {
        "input": 2.0,
        "gain": 1.0,
        "loss": 0.5,
        "delivered": 2.3,
        "storage_change": 0.2,
        "error": 0.0,
    }
    assert close_volume(v) < 1.0e-14
    with pytest.raises(ArithmeticError):
        close_volume({**v, "delivered": 3.0})


def test_original_guards_joint():
    valid = {
        "primary_gain_pct": 1.0,
        "transfer_gain_pct": 0.0,
        "primary_improved": 3,
        "worst_primary_relative": 1.05,
    }
    assert gate({"first": valid, "full": valid})
    for key, value in (
        ("primary_gain_pct", 0.99),
        ("transfer_gain_pct", -0.01),
        ("primary_improved", 2),
        ("worst_primary_relative", 1.051),
    ):
        assert not gate({"first": valid, "full": {**valid, key: value}})
