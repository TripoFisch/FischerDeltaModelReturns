"""Dated inputs and section selection for open networks."""

from datetime import datetime
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins import open_network as op
from fdmr_plugins.open_network import diversion


def test_volume_and_travel_time_are_independent_of_run_start_and_step():
    times = np.array([0.0, 100.0, 300.0, 500.0, 700.0, 1000.0])
    at = np.array([100.0, 400.0, 600.0])
    q = np.array([3.0, 2.0, 0.0])
    start, steps = diversion.route(at, q, times, 60 / 3600)
    assert start == 0.0
    assert steps == pytest.approx([0.0, 2.1, 2.8, 1.6, 0.0])
    assert steps @ np.diff(times) == pytest.approx(1300.0)
    mid, part = diversion.route(at, q, times[2:], 60 / 3600)
    assert mid == 3.0 and np.array_equal(part, steps[2:])
    assert not np.any(diversion.route(at, q, times + 2000, 0)[1])
    with pytest.raises(ValueError, match="travel"):
        diversion.route(at, q, times, -1)


@pytest.mark.parametrize(
    "data",
    [
        "2011-05-01T00:00Z,500",
        "2011-05-01T00:00Z,500\n2011-05-01T00:00Z,0",
        "2011-05-01T00:00Z,-1\n2011-05-01T00:01Z,0",
        "2011-05-01T00:00Z,nan\n2011-05-01T00:01Z,0",
        "2011-05-01T00:00,1\n2011-05-01T00:01Z,0",
    ],
)
def test_invalid_event_rejected(tmp_path, data):
    p = tmp_path / "event.csv"
    p.write_text("time_utc,discharge_cfs\n" + data + "\n", encoding="utf8")
    with pytest.raises(ValueError):
        diversion.series(p)


def test_vintage_selection_cannot_change_the_grid_or_mutate_the_defaults():
    start = "2024-01-01T00:00Z"
    t = datetime.fromisoformat(start).timestamp()
    c = {
        "sections": [{"at_m": 0, "w": [40]}],
        "section_vintage": {"from_utc": start, "earlier": [{"at_m": 0, "w": [30]}]},
    }
    net = {"channels": [c]}
    assert op.sections_at(net, t - 1)["channels"][0]["sections"][0]["w"] == [30]
    assert op.sections_at(net, t)["channels"][0]["sections"][0]["w"] == [40]
    assert c["sections"][0]["w"] == [40]
    c["section_vintage"]["earlier"][0]["at_m"] = 100
    with pytest.raises(ValueError, match="grid"):
        op.sections_at(net, t - 1)


def test_basin_record_does_not_persist_into_forecasts():
    region = Path(__file__).resolve().parents[2] / "regions" / "mississippi-atchafalaya"
    cfg, built = op.load(region, "tidal")
    dated = [j for j in cfg["junctions"] if "diversion" in j]
    assert len(dated) == 1
    event = dated[0]["diversion"]
    at, q = diversion.series(region / event["file"])
    assert max(q) == pytest.approx(169873 * diversion.CFS)
    t = datetime.fromisoformat("2011-05-15T21:00Z").timestamp()
    _, rate = diversion.route(at, q, np.array([t - 300, t, t + 300]), event["lag_h"])
    assert rate == pytest.approx([0.0, 9745 * diversion.CFS])
    first, added = diversion.route(
        at, q, np.array([t, t + 300]) + 15 * 365 * 86400, event["lag_h"]
    )
    assert first == 0.0 and added[0] == 0.0
    vintage = [c for c in built["channels"] if "section_vintage" in c]
    assert len(vintage) == 3
    for c in vintage:
        for sec in c["sections"]:
            assert all(np.all(np.diff(sec[k]) > 0) for k in ("z", "w", "p"))
