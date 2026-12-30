import numpy as np
from frontier import STEP, Panel
from packet_cases import first_packet, packet


def sample():
    return Panel(
        "toy", "gauge", "source", 0, 0, np.full(200, 20.0), np.arange(200) * STEP
    )


def test_utc_interval_end():
    assert packet(3 * STEP, 60) == 4 * STEP
    assert packet(4 * STEP, 60) == 8 * STEP
    assert packet(1, 15) == 2 * STEP


def test_older_spike_is_not_current():
    x = sample()
    z = first_packet(x, 96, 60)
    assert z["tenfold"]["audit_new"] == 1
    assert z["tenfold"]["single"]["detected"] == 0
    assert z["latest"] == 0 and z["delay_seconds"] == 3600


def test_later_missing_and_truncated():
    x = sample()
    x.x[97:100] = np.nan
    q = first_packet(x, 96, 60)
    assert q["latest"] == 1 and q["zero"]["single"]["detected"] == 1
    assert first_packet(x, 198, 180)["skipped"] == 1


def test_later_packet_cannot_change_review():
    x = sample()
    a = first_packet(x, 96, 60)
    x.x[100:] += 2.0e3
    assert a == first_packet(x, 96, 60)
