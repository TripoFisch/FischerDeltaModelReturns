"""Known cases for six-hour sampling, clock validation and denominators."""
from types import SimpleNamespace

from sample import select, station, overview


def test_phase_bias_and_operational_alignment():
    key = SimpleNamespace(id="site", source="reference", parameter="water_temperature")
    windows = [[(0 if h % 6 == 0 else 1, 10 + int(h % 6 == 3), h) for h in range(24)]] * 5
    row = station(key, windows)
    a, b = row["spacings"]["6"][:2]
    assert a["change_pct"] == -100 and b["change_pct"] > 0 and a["high_loss"] == 1
    assert row["spacings"]["3"][0]["high_loss"] == 0
    assert overview([row])["water_temperature"]["decision"] is None
    assert overview([row, dict(row, site="other")])["water_temperature"]["decision"]


def test_missing_readings_and_late_publication():
    obs = [SimpleNamespace(t=h*3600, target=h*3600, observed=2, error=0) for h in range(12, 36)]
    o = SimpleNamespace(cycle=0, pub=3600, samples=obs)
    assert len(select(o)) == 24
    o.pub = 12*3600
    assert select(o) is None
    o.pub = 300
    obs[1].t = obs[0].t
    assert select(o) is None
    obs.pop(1)
    assert select(o) is None


def test_zero_error():
    key = SimpleNamespace(id="site", source="reference", parameter="salinity")
    row = station(key, [[(0, 1, h) for h in range(24)]]*6)
    assert row["spacings"]["6"][0]["change_pct"] is None
    assert overview([row])["salinity"]["zero"] == 1
