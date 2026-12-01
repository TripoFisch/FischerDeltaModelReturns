"""Virtual gauges (#116): the runoff maths, the inflow in a reach's flow, and their inputs."""

from calendar import timegm

import numpy as np
import pytest

from fdmr_adapters import noaa_weather as nw
from fdmr_adapters.areas import members
from fdmr_plugins.river_routing import model, runoff
from fdmr_plugins.river_routing.channel import ChannelShape

SHAPE = ChannelShape(area_a=4.0, area_b=0.7, width_a=20.0, width_b=0.2, area_r2=1, width_r2=1, n=20)


def test_runoff_equation_as_the_handbook_gives_it():
    # NEH 630.10: CN 80 is S = 2.5 in; 5 in of rain gives (5 - 0.5)^2 / (5 + 2) = 2.893 in.
    s = runoff.retention_mm(80.0)
    assert s == pytest.approx(2.5 * 25.4)
    assert runoff.curve_number(s) == pytest.approx(80.0)
    q = runoff.storm_runoff([127.0], lambda i: s)
    assert q[0] == pytest.approx(2.893 * 25.4, rel=1e-3)


def test_no_runoff_below_the_initial_abstraction_and_a_storm_accumulates():
    s = runoff.retention_mm(80.0)
    assert runoff.storm_runoff([0.2 * s * 0.99], lambda i: s) == [0.0]
    # The same rain in five hours makes the same runoff as in one.
    one = runoff.storm_runoff([127.0], lambda i: s)
    five = runoff.storm_runoff([25.4] * 5, lambda i: s)
    assert sum(five) == pytest.approx(one[0])


def test_a_dry_day_ends_the_storm():
    s = runoff.retention_mm(80.0)
    rain = [60.0] + [0.0] * runoff.DRY_GAP_H + [60.0]
    q = runoff.storm_runoff(rain, lambda i: s)
    assert q[0] == pytest.approx(q[-1])  # the second storm starts again from nothing


def test_wetness_moves_the_curve_number_between_the_conditions():
    dry, avg, wet = 60.0, 78.0, 90.0
    assert runoff.cn_for_wetness(dry, avg, wet, None) == avg
    assert runoff.cn_for_wetness(dry, avg, wet, 50.0) == pytest.approx(avg)
    assert runoff.cn_for_wetness(dry, avg, wet, 10.0) == pytest.approx(dry)
    assert runoff.cn_for_wetness(dry, avg, wet, 90.0) == pytest.approx(wet)
    cns = [runoff.cn_for_wetness(dry, avg, wet, p) for p in (5, 25, 50, 75, 95)]
    assert cns == sorted(cns)


def test_the_unit_hydrograph_keeps_the_water_and_peaks_at_its_time_to_peak():
    uh = runoff.unit_hydrograph(5.0)
    assert sum(uh) == pytest.approx(1.0)
    assert int(np.argmax(uh)) in (5, 6)  # Tp = 0.5 + 5 h
    q = runoff.flow_m3s([10.0] + [0.0] * 40, 100.0, 5.0)
    assert sum(q) * 3600 == pytest.approx(10.0 / 1000 * 100e6)


def test_lag_grows_with_length_and_falls_with_slope():
    a = runoff.lag_hours(10_000.0, 5.0, 75.0)
    assert runoff.lag_hours(20_000.0, 5.0, 75.0) > a > runoff.lag_hours(10_000.0, 20.0, 75.0)
    # CN is held to 50-95 in the lag equation
    assert runoff.lag_hours(10_000.0, 5.0, 99.0) == pytest.approx(runoff.lag_hours(10_000.0, 5.0, 95.0))


def test_an_inflow_joins_below_the_last_gauge():
    g = [model.GaugeRecord(0.0, SHAPE, [100.0] * 30)]
    f = model.build(20_000.0, g, 0, 900, inflows=[(10_000.0, [20.0] * 30)])
    above = [e for e, el in enumerate(f.elements) if el.mid < 10_000.0]
    below = [e for e, el in enumerate(f.elements) if el.mid >= 10_000.0]
    assert all(f.flow[-1][e] == pytest.approx(100.0) for e in above)
    assert all(f.flow[-1][e] == pytest.approx(120.0) for e in below)


def test_an_inflow_above_the_last_gauge_is_refused():
    g = [model.GaugeRecord(0.0, SHAPE, [100.0] * 5), model.GaugeRecord(20_000.0, SHAPE, [100.0] * 5)]
    with pytest.raises(ValueError):
        model.build(30_000.0, g, 0, 900, inflows=[(10_000.0, [20.0] * 5)])


def test_an_area_smaller_than_the_cells_takes_the_nearest():
    lon, lat = np.meshgrid(np.arange(-122.0, -121.0, 0.1), np.arange(38.0, 39.0, 0.1))
    a = {"points": [[-121.52, 38.53]], "radius_m": 500.0}
    assert not members(lat, lon, a).any()
    m = members(lat, lon, {**a, "nearest": True})
    assert m.sum() == 1 and lon[m][0] == pytest.approx(-121.5) and lat[m][0] == pytest.approx(38.5)


def test_forecast_rain_is_spread_over_its_period():
    props = {"updateTime": "2026-11-29T10:00:00+00:00", "windSpeed": {"uom": "wmoUnit:km_h-1", "values": []},
             "quantitativePrecipitation": {"uom": "wmoUnit:mm", "values": [{"validTime": "2026-11-29T12:00:00+00:00/PT6H", "value": 6.0}]}}
    _, d = nw.parse_nws_forecast(props)
    t = timegm((2026, 11, 29, 12, 0, 0))
    assert d["precipitation"] == {t + k * 3600: pytest.approx(1.0) for k in range(6)}


def test_a_virtual_gauge_from_the_store_rain_then_forecast_then_none():
    from pathlib import Path

    from fdmr_runner import virtual
    from fdmr_store import Store, Value

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    g = next(x for x in virtual.load(region) if x["id"] == "badger-creek")
    st = Store()
    day0 = timegm((2026, 1, 10, 12, 0, 0))
    st.put_values("nws-precip", virtual.site(g), "precipitation_24h", "mm", [Value(day0, 60.0), Value(day0 + 86_400, 40.0)])
    st.put_values("smap", virtual.site(g), "soil_moisture_rootzone_percentile", "%", [Value(day0 - 86_400 * 2, 80.0)])
    f = g["catchment"]["forecast"]
    st.put_values("nws-forecast", f"{f['office']}/{f['x']},{f['y']}", "precipitation", "mm",
                  [Value(day0 + 86_400 + k * 3600, 2.0) for k in range(6)])
    now = day0 + 86_400 + 3600
    q, entry = virtual.series(st, g, day0 - 2 * 86_400, 900, 6 * 96, now)
    assert len(q) == 6 * 96 and max(q) > 1.0 and min(q) >= 0.0
    assert q[0] == 0.0  # before the rain, nothing: storm runoff only
    assert entry["estimate"] and "forecast rain" in entry["how"]
    # A hindcast reads no forecast rain.
    _, h = virtual.series(st, g, day0 - 2 * 86_400, 900, 6 * 96, now, hindcast=True)
    assert "no rain forecast" in h["how"]


def test_the_storm_part_leaves_out_a_steady_base():
    q = [5.0] * 10 + [5.0, 20.0, 40.0, 20.0, 10.0] + [5.0] * 5
    part = runoff.storm_part(q, 72)
    assert part[:10] == [0.0] * 10
    assert part[12] == pytest.approx(35.0)
    assert runoff.storm_part([None, 3.0, None], 72) == [None, 0.0, None]


def test_the_water_models_reach_flow_is_read_in_si():
    from fdmr_adapters import nwps

    page = {"analysisAssimilation": {"series": {"referenceTime": "2026-11-29T17:00:00Z", "units": "ft³/s",
                                                "data": [{"validTime": "2026-11-29T16:00:00Z", "flow": 100.0}]}}}
    issue, vals = nwps.reach_flow(3953331, "analysis_assimilation", get=lambda url: page)
    assert issue.startswith("2026-11-29T17") and vals == [(timegm((2026, 11, 29, 16, 0, 0)), pytest.approx(100.0 * nwps.CFS))]
    with pytest.raises(ValueError):
        nwps.reach_flow(1, "analysis_assimilation", get=lambda url: {"analysisAssimilation": {"series": {"units": "m3/s", "data": [{"validTime": "2026-11-29T16:00:00Z", "flow": 1.0}]}}})


def test_a_virtual_gauge_takes_the_water_models_storm_part_first():
    from pathlib import Path

    from fdmr_adapters import nwps
    from fdmr_runner import virtual
    from fdmr_store import Store, Value

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    g = next(x for x in virtual.load(region) if x["id"] == "laguna-creek")
    st = Store()
    t0 = timegm((2026, 1, 10, 0, 0, 0))
    now = t0 + 2 * 86_400
    site = str(g["catchment"]["outlet_comid"])
    # Its own base of 0.5 m3/s, a storm of 10 on top on the second day, a forecast falling back.
    analysis = [Value(t0 - 3 * 86_400 + h * 3600, 0.5 + (10.0 if 24 <= h - 72 < 36 else 0.0)) for h in range(72 + 48 + 1)]
    st.put_values(nwps.NWM, site, "discharge", "m3/s", analysis)
    st.put_values(nwps.NWM, site, "discharge_forecast", "m3/s", [Value(now + h * 3600, 0.5) for h in range(1, 19)])
    q, entry = virtual.series(st, g, t0, 900, 4 * 96, now)
    assert max(q) == pytest.approx(10.0) and q[0] == 0.0
    assert all(v == pytest.approx(0.0) for v in q[3 * 96:])  # no rain in the store: the curve number after it adds nothing
    assert "National Water Model" in entry["how"]


def test_the_forecast_is_matched_to_the_analysis_where_they_join():
    # #166: the analysis ends at 10, the forecast's first hour reads 16.
    vals, leads = [16.0, 20.0, 12.0], [1.0, 9.5, 18.0]
    assert runoff.join_forecast(10.0, 16.0, vals, leads, "none") == vals
    assert runoff.join_forecast(10.0, 16.0, vals, leads, "shift") == pytest.approx([10.0, 14.0, 6.0])
    assert runoff.join_forecast(10.0, 16.0, vals, leads, "scale") == pytest.approx([10.0, 12.5, 7.5])
    # Faded over 18 hours: whole at lead 1, half at 9.5, none at 18.
    assert runoff.join_forecast(10.0, 16.0, vals, leads, "shift", 18.0) == pytest.approx([10.0, 17.0, 12.0])
    assert runoff.join_forecast(10.0, 16.0, vals, leads, "scale", 18.0) == pytest.approx([10.0, 16.25, 12.0])
    # Never below zero; nothing to match against leaves the forecast as it is.
    assert runoff.join_forecast(0.0, 16.0, [16.0, 4.0], [1.0, 2.0], "shift") == [0.0, 0.0]
    assert runoff.join_forecast(None, 16.0, vals, leads, "shift") == vals
    assert runoff.join_forecast(10.0, 0.0, vals, leads, "scale") == vals
    with pytest.raises(ValueError):
        runoff.join_forecast(10.0, 16.0, vals, leads, "stretch")
