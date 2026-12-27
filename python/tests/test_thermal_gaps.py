"""The December repair is simulated with no network or production database."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/thermal_gaps_20261227"


@pytest.fixture
def screen(monkeypatch):
    for name in ("columbia_thermal_20261227", "auburn_temperature_20261227", HERE.name):
        monkeypatch.syspath_prepend(str(HERE.parent/name))
    import gap_screen
    return gap_screen


def test_missing_times_are_internal_and_aged(screen):
    assert screen.gaps({1, 3, 5, 20}, 24, 2) == []
    known = set(range(240)) - {1, 71, 72, 100, 216, 217}
    assert screen.gaps(known, 240, 6) == [72, 100, 216]
    assert screen.gaps(set(), 240, 2) == []


def test_qualifiers_and_late_revisions(screen):
    end = 20*screen.H
    assert screen.accept(0, 0., "Approved", None, end-2*screen.H, end, 2)
    assert not screen.accept(0, 0., "Approved", None, end-2*screen.H, end, 6)
    for bad in [None, float("nan"), -3, 41]:
        assert not screen.accept(0, bad, "Provisional", None, 1, end, 2)
    assert not screen.accept(0, 10, "Provisional", "ice", 1, end, 2)
    assert not screen.accept(0, 10, "Unknown", None, 1, end, 2)
    assert not screen.accept(1, 10, "Approved", None, 1, end, 2)


def test_memory_only_snapshots_and_replay(screen):
    receipt = screen.read(HERE/"gaps.json")
    assert screen.check_store() == receipt["exercise"]
    assert receipt["exercise"]["insert_only"]["preserved"]
    assert not receipt["exercise"]["overlap"]["preserved"]
    for lag in (2, 6):
        result = screen.simulate(receipt["versions"], lag)
        assert result == receipt["delays"][str(lag)]
        assert result["passed"] and result["new"] == (34 if lag == 2 else 33)
        assert result["requests"] == 17 and result["longest"] == 62
        assert result["sites"]["14211720"]["new"] == 33
        assert len(result["sites"]) + len(result["excluded"]) == 17
