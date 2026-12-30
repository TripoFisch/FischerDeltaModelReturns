import numpy as np
import pytest
from ledger_cases import close_budget, hourly, lengths, measure, receipt, tally, transit


@pytest.mark.parametrize("lag", [0.0, 0.25, 2.0, 3.75])
def test_pulse(lag):
    q = np.r_[np.zeros(4), 3.0, -2.0, np.ones(10)]
    y, s = transit(q, lag)
    finite = np.isfinite(np.diff(s))
    np.testing.assert_allclose(np.diff(s)[finite], (q - y)[finite], atol=1.0e-12)
    assert s[-1] == lag
    assert np.nanmin(y) >= -2.0


def test_gap():
    x = np.arange(8.0)
    x[3] = np.nan
    y, s = transit(x, 2)
    assert np.isnan(y[5]) and np.isnan(s[4]) and np.isnan(s[5])
    assert s[6] == 9.0 and y[4] == 2.0
    assert np.isnan(hourly(x)[2]) and np.isnan(hourly(x)[3])


def test_sign_and_clip():
    z = measure(np.array([1.0, -1.0]), np.array([[2.0, 4.0]]), np.array([True, True]))
    assert z["gap_m3_s"] == -3.0 and z["negative_out_hours"] == 1
    assert z["stress_fraction"] == -0.75
    with pytest.raises(ValueError, match="Unaccounted"):
        close_budget(
            np.array([[1.0, 2.0]]),
            np.array([[1.0, 2.0]]),
            np.array([0.0, 0.0, 1.0]),
            np.array([True, True]),
        )


def test_lengths():
    routes = receipt()["network"]["routes"]
    lengths_by_reach = lengths(routes)
    assert lengths_by_reach["vernalis"] == 110.6739
    assert lengths_by_reach["crows"] == 17.4017
    assert tally([{"modes": {"same": {"hours": 251}}}], 0.5) == {"starts": 0}
