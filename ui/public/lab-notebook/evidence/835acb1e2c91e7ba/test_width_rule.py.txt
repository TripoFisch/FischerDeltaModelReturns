"""Geometry and clock checks on artificial channels and issued values."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

# Run in isolation with only this study and tools/validation on PYTHONPATH.
sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "delta_tidal_shape_20261231")
)
from stress_width import alternatives
from width_clock import START, select
from width_rule import CASES, MODES, choose, identify, inventory


def maps():
    return [
        {"case": c, "channel": i, "width": w, "depth": 5, "nsec": 2, "covered": 1}
        for c in CASES
        for i, w in enumerate([30, 40, 500], 1)
    ]


def test_network_rank_and_labels():
    shapes = inventory(maps())
    assert shapes[0].channel == 1 and shapes[0].width_arm == "delay"
    assert shapes[2].channel == 3 and shapes[2].aspect_arm == "paths"
    assert shapes[1].rank == 0.5
    values = dict(zip(MODES, choose((10, 12, 9, 13, 20, 31), shapes[1]), strict=True))
    assert values["rank"] == 16 and values["aspect"] == values["paths"]
    fallback = dict(zip(MODES, choose((10, 12, 9, 13, 20, 31), None), strict=True))
    assert fallback["width"] == fallback["aspect"] == fallback["rank"] == 10


def test_no_transfer_on_wrong_index_or_area():
    raw = maps()
    raw[0]["covered"] = 0.5
    shapes = inventory(raw)
    assert identify({0}, shapes, {}, "a", "b")[1] is None
    assert identify({1, 2}, shapes, {}, "a", "b")[1] is None
    assert identify({1}, shapes, {("a", "b"): {1}}, "a", "b")[1] is None
    assert identify({2}, shapes, {("a", "b"): {3}}, "a", "b")[1].channel == 3
    raw[-1]["channel"] = 300
    with pytest.raises(ValueError, match="order changed"):
        inventory(raw)


def comparison():
    pairs = {"live": {}, "live:ours": {}}
    station = ("delta", "source", "GLC", "specific_conductance", "ec", None, "us")
    for delta, days in [(10, (1,)), (1500, (1, 2)), (50000, (1, 2))]:
        pub = START + delta
        for d in days:
            t = pub + (d - 1) * 86400 + 3600
            for key, v in (("live", "dsm2"), ("live:ours", "ours")):
                reach = {"id": "delta", "now": "clock", "flow_source": "reference abc"}
                meta = {"version": v, "reaches": [reach]}
                cyc = SimpleNamespace(
                    issue=pub - 10, recorded=pub - 1, published=pub, made=meta
                )
                pairs[key][pub - 10, t, station, t] = SimpleNamespace(
                    cycle=cyc, observation=7
                )
    return pairs


def test_incomplete_first_offer_stays_incomplete():
    first, audit = select(comparison())
    assert len(first) == 1 and first[0][1] == START + 50000
    assert audit["missing_day"] == 1 and audit["later_launches_not_used"] == 1


def test_mismatch_cannot_enter_paired_result():
    pairs = comparison()
    for value in pairs["live"].values():
        value.cycle.made["reaches"][0]["flow_source"] = "different version"
    rows, audit = select(pairs)
    assert rows == [] and audit["missing_peer_or_reference"] == 5


def test_stress_masks_preserve_the_common_subset():
    values = choose((10, 12, 9, 13, 20, 31), inventory(maps())[1])
    sample = SimpleNamespace(errors=values, status="hourly")
    y = alternatives(sample, {"channel": 2, "rank": 0.5})
    assert y["rank"] == y["reverse"] == y["equal"] == 16
    sample.errors = choose((10, 12, 9, 13, 20, 31), None)
    y = alternatives(sample, {"channel": "", "rank": ""})
    assert set(y.values()) == {10}
