import numpy as np
from arrival_cases import END, PREFIX
from challenge import bound, instability, perturb


def test_adversarial_errors():
    y = np.array([5.0, 10.0, np.nan])
    h = np.array([0.0, 13.0, 1.0])
    p = np.array([4.0, 9.0, 1.0])
    report = bound(instability(y, h, p))
    assert report["n"] == 2
    e = np.array([-0.10, 0.10, 0.0])
    z = instability(y * (1 + e), h, p)
    initial = instability(y, h, p)
    assert np.isclose(z[1], initial[1] - 0.1 * initial[2])
    assert np.isclose(instability(y * 0.95, h, p)[1], initial[1] - 0.05 * initial[3])


def test_tie_zero():
    y = np.ones(5)
    result = bound(instability(y, y, y))
    assert result["independent"]["threshold"] is None
    assert not result["coherent"]["wins_at_5"]


def test_gap_clock():
    r = {"target": "out", "dist_m": {"u": 1500}}
    q = {k: np.arange(END, dtype=float) for k in ("u", "out")}
    t = perturb(q, r, 1, "hole_input")
    assert np.isnan(t["u"][PREFIX - 2 : PREFIX]).all()
    assert q["u"][PREFIX - 1] == PREFIX - 1
    assert np.array_equal(q["out"], t["out"])
    t = perturb(q, r, 1, "slow_outlet")
    assert t["out"][PREFIX - 1] == PREFIX - 2
    assert np.array_equal(q["out"][PREFIX:], t["out"][PREFIX:])
    u = perturb(q, r, 1, "high_input")
    assert np.allclose(u["out"], q["out"] * 0.95)
    assert np.allclose(u["u"], q["u"] * 1.05)
