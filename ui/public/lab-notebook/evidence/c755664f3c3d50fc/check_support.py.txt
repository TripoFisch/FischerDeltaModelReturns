import numpy as np
import pytest
from actual_hold import ORIGIN
from ledger_cases import receipt
from source_case import issues
from support_gate import FIXED, NOMINAL, SITES, Missing, direct, sources


def trial(last=12):
    name = "freeport"
    route = receipt()["network"]["routes"][name]
    t = issues()["11-19"]
    history = {
        k: np.full(ORIGIN - 4 * last + 1, 100.0)
        for k in (route["target"], *route["dist_m"])
    }
    return name, route, t, last, history, sources()[SITES[name]]


def test_constant_flow_closed():
    for w in (FIXED, NOMINAL):
        q, b = direct(*trial(), w)
        assert np.allclose(q[np.isfinite(q)], 100.0) and b["closure"] < 1.0e-9


def test_no_tail_access():
    args = trial()
    args[4]["11425500"] = np.r_[args[4]["11425500"], 1100.0]
    with pytest.raises(ValueError):
        direct(*args, FIXED)


def test_ineligible_intake():
    args = trial()
    args[4]["11425500"][-20:] = np.nan
    with pytest.raises(Missing):
        direct(*args, FIXED)


def test_negative_fraction_fails():
    with pytest.raises(ValueError):
        direct(*trial(), np.array([1.1, -0.1, 0.0]))
