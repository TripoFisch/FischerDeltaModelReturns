import numpy as np
from excursion_check import alarm, count, near


def test_alarm_uses_no_later_information():
    assert alarm(10.0, 50.0, 8)
    assert not alarm(10.0, 50.0, 9)
    assert not alarm(10.0, 20.0, 1)


def test_missing_neighbor():
    z = np.array([10.0, np.nan, np.nan, 80.0, np.nan, 10.0, 10.0])
    v, k = count(z)
    assert v["one_sided"] == 1 and v["major_2"] == 1 and v["rapid_2"] == 0
    assert k["2"].tolist() == [3]
    assert near(z, 3)["signed_departure_m3s"] == 70.0


def test_step_and_true_single_pulse():
    major = count(np.r_[np.ones(30) * 5, np.ones(30) * 50])[0]
    assert major["one_sided"] == 1 and major["major_24"] == 0
    hydropeak = count(np.r_[np.ones(30) * 5, 50.0, np.ones(30) * 5])[0]
    assert hydropeak["major_2"] == 1


def test_ramp_and_oscillation():
    for z in (np.arange(36) * 0.5, np.sin(np.arange(96) * 2 * np.pi / 48) * 500.0):
        assert count(z)[0]["major_2"] == 0


def test_bound_one_step_over():
    z = np.r_[10.0, np.full(8, np.nan), 100.0, 10.0]
    v, _ = count(z)
    assert v["major_2"] == 0 and v["major_6"] == 1
