import numpy as np
import pytest
from arrival_cases import Missing
from timing_ledger import perturb


def test_displaced_inventory_closes():
    rates = np.full(1348, 100.0)
    initial = np.full(1349, 10000.0)
    for step in (10.0, -10.0):
        new, store, z = perturb(rates, initial, step, 0.0, 4)
        assert store[4] == initial[4] and store[-1] == initial[-1]
        assert np.allclose(np.diff(store), rates - new)
        assert abs(z["raw_net_m3"]) < 1e-4
        assert (new[4] - rates[4]) * step > 0 and (new[-1] - rates[-1]) * step < 0
        assert np.all(rates == 100.0) and np.all(initial == 10000.0)


def test_no_inventory_no_release():
    with pytest.raises(Missing):
        perturb(np.ones(100), np.zeros(101), 1.0, 0.0, 0)


def test_negative_rate_or_lateral_not_allowed():
    with pytest.raises(Missing):
        perturb(np.ones(100), np.full(101, 10000.0), -4.0, 0.0, 0)
    with pytest.raises(Missing):
        perturb(np.ones(100), np.full(101, 10000.0), 0.2, -1.5, 0)
