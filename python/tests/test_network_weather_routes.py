"""Regressions for weather-derived freshwater and the December gate investigation."""

import json
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins import open_network
from fdmr_runner.region import load_region

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "tools/validation/network_weather_20261227"
REGION = ROOT / "regions" / "bosporus"
SITE = "eyupsultan_halic"
NOW = 1798362000


def receipt(name):
    return json.loads((STUDY / (name + ".json")).read_bytes())


def test_no_double_catchment():
    with pytest.raises(ValueError, match="stored runoff"):
        open_network.inflows(
            {"inflow": {"source": "test", "site": "a", "modelled_runoff": True, "catchment": {"area_km2": 1}}}
        )


def test_golden_horn_uses_the_same_site_and_route_as_the_fetcher():
    region = load_region(REGION)
    gauge = next(g for g in region.gauges if g.site == SITE)
    assert gauge.source == "ispra" and gauge.parameter == "discharge" and gauge.forecast["source"] == "ispra"
    assert gauge.catchment["baseflow_m3_s"] == 3.2
    junctions = open_network.load(REGION, "tidal")[0]["junctions"]
    mouth = next(j for j in junctions if j["id"] == "halic-head")
    assert open_network.inflows(mouth) == [
        {"source": gauge.source, "site": SITE, "forecast": True, "modelled_runoff": True}
    ]
    assert sum(s.get("site") == SITE for j in junctions for s in open_network.inflows(j)) == 1


def run(rows, future):
    def series(source, site, quantity, lo, hi):
        if quantity.startswith("water_level"):
            return [(NOW - 3600, 0.05), (NOW, 0.05), (NOW + 7200, 0.05)]
        assert source == "ispra" and site == SITE
        return {"discharge": rows, "discharge_forecast": future}[quantity]

    return open_network.drive(REGION, "tidal", series, NOW - 3600, 90, now=NOW)


@pytest.mark.parametrize(
    "forecast,expected",
    [
        ([], [3, 6, 6, 6]),
        ([(NOW, 33), (NOW + 3600, 9)], [3, 6, 9, 9]),
        ([(NOW, 33), (NOW + 3600, 9), (NOW + 7200, 12)], [3, 6, 9, 12]),
    ],
)
def test_weather_join_and_hold(forecast, expected):
    # Neither a forecast overlapping history nor a newer derived series may swap the join.
    driven = run([(NOW - 3600, 3.0), (NOW, 6.0), (NOW + 3600, 98.0)], forecast)
    assert len(driven.run.inflow) == 1
    node, flow = driven.run.inflow[0]
    assert driven.net.node_ids[node] == "halic-head"
    q = np.interp(np.arange(91), [0, 30, 60, 90], expected)
    np.testing.assert_allclose(flow, 0.4 * q[:-1] + 0.6 * q[1:], rtol=0, atol=1.0e-10)
    assert any("modelled" in note and SITE in note for note in driven.notes)
    assert any("held" in note and SITE in note for note in driven.notes) == (expected[2] == expected[3])


def test_missing_weather_history_must_be_visible():
    with pytest.raises(ValueError, match="no routed discharge history"):
        run([(NOW + 3600, 9.0)], [(NOW + 3600, 6.0)])


def test_archived_joint_failure_and_independent_recheck_are_retained():
    archive = receipt("inventory")
    observed = [v for r in archive["regions"].values() for v in r.get("junctions", {}).values()]
    assert len(archive["regions"]) == 9 and len(observed) == 8
    assert len([v for v in observed if v["disconnected"]]) == 6
    control = receipt("paired")
    assert archive["sha256"] == control["sha256"] and not control["engineering_pass"]
    assert control["regions"]["bosporus"]["engineering_pass"]
    venice = control["regions"]["venice-lagoon"]
    assert not venice["gate_settings_unchanged"]
    assert venice["original_files"]["closed"]["mose-chioggia"] == 3
    assert venice["routed_files"]["closed"]["mose-chioggia"] == 4
    for row in control["regions"].values():
        assert row["history"]["n"] == 420 and row["extension"]["n"] == 192
        for flow in row["routed"].values():
            assert flow["error"] < 1e-7 and flow["extension"]["low"] > 0
    gold = receipt("golden-horn")
    assert gold["paired_reproduced"] and gold["earlier_storm"]
    assert gold["earlier"]["last"] < control["start"]
    assert all(gold[f"forecast_{h}h"]["held_hours"] == 48 - h for h in (0, 12, 48))
    for label in ("original", "routed"):
        trace = receipt("barriers")[label]
        assert trace["steps_per_gate"] * 180 == control["end"] - control["start"]
        for name, events in trace["transitions"].items():
            assert [[e["t"], e["closed"]] for e in events] == venice[label + "_gate_state_changes"][name]


def test_mose_duration_uses_three_inlets_and_retains_rejected_trial():
    comparison = receipt("reopening")
    assert not comparison["pilot_pass"]
    for case in ("original", "routed"):
        result = comparison[case]
        assert result["checks"]["fewer_repeats"] and not result["checks"]["by_inlet"]
        for rule in ("before", "after"):
            trial = result[rule]
            assert set(trial["inlet_mae"]) == {"Lido", "Malamocco", "Chioggia"}
            assert trial["mae"] == pytest.approx(np.mean(list(trial["inlet_mae"].values())))
            assert [e["reference_minutes"] for e in trial["events"].values()] == [355, 245, 213]
    assert comparison["routed"]["before"]["mae"] < comparison["routed"]["after"]["mae"]
