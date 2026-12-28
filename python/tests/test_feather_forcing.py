"""Paired issue and flood-storage invariants at the regulated Feather boundary."""

import math

import pytest
from fdmr_adapters import cnrfc
from fdmr_runner import forecast, releases
from fdmr_store import Store, Value

H = 3600
NOW = cnrfc.issue_time("2026120512")
SPEC = {"source": "cnrfc", "group": "FeatherYuba", "point": "GRIC1"}
RULE = {
    "reservoir_source": "cdec",
    "flood_pool_source": "usace-spk",
    "reservoir": "ORO",
    "report": "Oroville",
    "inflow": {"group": "FeatherYuba", "point": "ORDC1"},
}


def test_shorter_issue_never_inherits_an_old_tail_or_a_newer_issue():
    store = Store()
    for p in ("ORDC1", "GRIC1"):
        for cycle, values in [
            ("2026120506", {i: 12.0 for i in range(8)}),
            ("2026120512", {0: 20.0, 1: 21.0, 3: 23.0}),
            ("2026120518", {7: 91.0}),
        ]:
            store.put_values(
                "cnrfc",
                p,
                "discharge",
                "m3/s",
                [Value(NOW + h * H, v, cycle) for h, v in values.items()],
            )
    river, _ = forecast.river_forecast(
        store, SPEC, "GRL", NOW, H, 8, NOW, NOW + 7 * H, False
    )
    delta = forecast.cnrfc_forecast(store, SPEC, NOW, H, 8, NOW, NOW + 7 * H, False)
    reservoir = releases._forecast_grid(store, "ORDC1", NOW, H, 8, NOW)
    for q in (river, delta, [None if math.isnan(x) else x for x in reservoir]):
        assert q == [20.0, 21.0, None, 23.0, None, None, None, None]
    assert (
        forecast.forecast_issued(store, SPEC, "GRL", "discharge", now=NOW)[0]
        == NOW + 3 * H
    )
    assert forecast.extend([20], river, 0, 8, 24)[0] == [
        20.0,
        21.0,
        21.0,
        23.0,
        23.0,
        23.0,
        23.0,
        23.0,
    ]
    assert (
        cnrfc.river_forecast(store, SPEC, "GRL", NOW - 7 * H, NOW + 7 * H, False)
        is None
    )


def pool(room, series):
    store = Store()
    for source, site, key, value, unit in (
        ("cdec", "ORO", "reservoir_storage", 10000000 - room, "m3"),
        ("cdec", "ORO", "reservoir_outflow", 20.0, "m3/s"),
        ("usace-spk", "ORO", "top_of_conservation", 10000000.0, "m3"),
    ):
        store.put_values(source, site, key, unit, [Value(NOW, value)])
    store.put_values(
        "cnrfc",
        "ORDC1",
        "discharge",
        "m3/s",
        [
            Value(NOW + i * H, q, "2026120512")
            for i, q in enumerate(series)
            if q is not None
        ],
    )
    return releases.rule_forecast(store, RULE, 25.0, NOW, H, len(series), 0, NOW)


@pytest.mark.parametrize(
    "room,expected",
    [
        (90000, [25.0, 80.0, 105.0, 25.0, 95.0]),
        (0, [25.0, 105.0, 105.0, 25.0, 95.0]),
        (-90000, [25.0, 105.0, 105.0, 25.0, 105.0]),
        (2000000, [25.0] * 5),
    ],
)
def test_crossing_volume_reaches_the_river(room, expected):
    inflow = [100.0, 100.0, 100.0, 10.0, 100.0]
    q, details = pool(room, inflow)
    routed, _ = forecast.extend([25.0], q, 0, len(q), 24)
    assert routed == pytest.approx(expected)
    assert details["least_flood_space_m3"] == min(room, max(0, room - 230 * H))
    volume = sum((a - b + 5) * H for a, b in zip(inflow[1:], routed[1:], strict=True))
    assert volume == pytest.approx(-10 * H if room < 0 else min(room, 230 * H))
    if room == 90000:
        assert details["reaches_top_at"] == NOW + 1125


def test_incomplete_reservoir_input_does_not_skip_unknown_storage():
    q, rec = pool(90000, [100.0, 100.0, None, 200.0])
    assert q == [25.0, 80.0, None, None]
    assert rec["forecast_ends"] == NOW + H
    assert pool(90000, [None, None, None, None])[0] is None


def test_discharge_join_distinguishes_missing_and_held_and_short_horizons():
    measured = [40.0, None]
    for supplied in ([None, None, 32.0, None, 30.0, None], [None, 38.0, 36.0]):
        routed, _ = forecast.extend(measured, supplied, 1, len(supplied), 4)
        join = forecast.river_join(measured, supplied, routed, 1, H, 4 * H)
        assert join["measured_m3_s"] == 40.0
        assert join["forecast_anchor_m3_s"] == (supplied[1] or supplied[2])
        assert join["anchor_lead_s"] == (H if supplied[1] is None else 0)
        assert join["check_lead_s"] == (len(supplied) - 2) * H
        assert join["forecast_at_check_m3_s"] == supplied[-1]
        assert join["joined_at_check_m3_s"] == routed[-1]
    assert not forecast.river_join(measured, [None, None], [40, 40], 1, H, 4 * H)


def test_use_hourly_bracket_even_for_the_last_quarter_hour():
    store = Store()
    store.put_values(
        "cnrfc",
        "ORDC1",
        "discharge",
        "m3/s",
        [
            Value(NOW, 30.0, "2026120512"),
            Value(NOW + H, 50.0, "2026120512"),
            Value(NOW + 2 * H, 1.0, "2026113112"),
        ],
    )
    grid = releases._forecast_grid(store, "ORDC1", NOW, 900, 2, NOW)
    assert grid.tolist() == [30.0, 35.0]
    assert [x.value for x in cnrfc.live_series(store, "ORDC1", NOW, NOW + 3 * H)] == [
        30.0,
        50.0,
    ]


def test_feather_join_records_only_observations_available_at_issue(tmp_path):
    from pathlib import Path

    from fdmr_runner import publish
    from fdmr_store import ChannelMeasurement

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    store = Store()
    start = NOW - 12 * H
    # A deliberately absurd report one minute after the cut must never
    # enter either the routed discharge or the record of its offset.
    for site, variable in [
        ("THA", "regulated_release"),
        ("GRL", "discharge"),
        ("FSB", "discharge"),
    ]:
        values = [Value(t, 40.0) for t in range(start, NOW, 900)]
        values.extend([Value(NOW - 60, 40.0), Value(NOW + 60, 4000.0)])
        store.put_values("cdec", site, variable, "m3/s", values)
    store.put_channel_measurements(
        "usgs",
        "11407150",
        [
            ChannelMeasurement(
                start - 86400 * i, q, 20 * q**0.6, 8 * q**0.3, q**0.4 / 20
            )
            for i, q in enumerate(range(20, 300, 20))
        ],
    )
    store.put_values(
        "cnrfc",
        "GRIC1",
        "discharge",
        "m3/s",
        [Value(NOW + h * H, 32.0, "2026120512") for h in range(25)],
    )
    (tmp_path / "geometry").mkdir()
    entry, _, _ = publish.publish_river(
        region,
        publish.load_region(region),
        store,
        tmp_path,
        "feather",
        start,
        NOW,
        NOW + 24 * H,
        1,
        {},
        None,
        done={site: ([0.0] * (36 * 4 + 1), None) for site in ("bear", "yuba")},
    )
    record = next(
        row for row in entry["assumptions"] if " GRL " in row.get("input", "")
    )
    assert record["last_reading"] == NOW - 60
    assert record["discharge_join"] == {
        "measured_m3_s": 40.0,
        "forecast_anchor_m3_s": 32.0,
        "anchor_lead_s": 0,
        "check_lead_s": 86400,
        "forecast_at_check_m3_s": 32.0,
        "joined_at_check_m3_s": 32.0,
    }
