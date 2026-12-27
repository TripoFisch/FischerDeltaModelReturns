"""Offline checks for coverage, independent clocks and nested Passaic stations."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/pompton_20261227"


@pytest.fixture
def archive(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import tributaries
    import basin_order

    return tributaries, basin_order


def test_strict_issue_and_endpoints(archive):
    src, _ = archive
    h = src.H
    good = dict(issued=11*h, valid=True, kcfs=[[i*h, 10.0] for i in range(12, 73, 6)])
    newer = dict(issued=18*h, valid=False, kcfs=[])
    assert src.select([good], 24*h)["qualified"]
    assert src.select([good], 24*h + 1)["reason"] == "short"
    assert src.select([good, newer], 24*h)["reason"] == "invalid hydrograph"
    assert src.select([good, newer], 24*h - 1)["qualified"]
    assert not src.select([good], 49*h)["qualified"]


def test_clock_and_geography(archive):
    src, order = archive
    raw = src.read(HERE / "upstream.json")
    out = src.analyze(raw)
    assert out == src.read(HERE / "support.json")
    assert out["autumn"]["counts"]["PPPN4"] == 6
    assert out["december"]["counts"]["PPPN4"] == 3
    assert not any(g["supported"] for g in out.values())
    basin = order.verify(src.read(HERE / "gauges.json"), raw, out)
    assert basin["unrepresented_square_miles"] == 58
