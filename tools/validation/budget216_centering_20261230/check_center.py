import numpy as np
import pytest
from inlet_mean import volumes
from tide_center import WIDTH, forward, impacts, shift_mean


def test_mean_identity_and_phase_shift():
    q = 180 + 150 * np.sin(np.arange(650) * 2 * np.pi / 49.667)
    y, label = forward(q, 49)
    delta, proof = shift_mean(q)
    assert label == proof["reason"] == "estimated"
    assert proof["measured"] + proof["added_samples"] == WIDTH
    assert np.isclose(q[-100:].mean() + delta, np.r_[q[-51:], y].mean())
    with pytest.raises(ValueError):
        forward(q, 100)


def test_missing_or_flat_stays_held():
    q = np.ones(600)
    assert shift_mean(q)[0] == 0.0
    q[-2] = np.nan
    assert shift_mean(q)[1]["reason"] == "missing_window"


def test_ledger_does_not_expand_support():
    y = np.array([np.nan, 2.0, 3.0])
    v = volumes(y, np.array([np.nan, 3.0, 4.0]), np.full(3, 2.0))
    assert v["samples"] == 2 and np.isclose(v["difference_Mm3"], 0.0027)


def test_decay_ages_before_application():
    p = impacts(4.0, 1, 4)
    assert np.all(p["project"] == 4.0) and np.all(p["quarter"] == 1.0)
    assert np.isclose(p["decay"][0], 4 * np.exp(-1.25 / 25))
