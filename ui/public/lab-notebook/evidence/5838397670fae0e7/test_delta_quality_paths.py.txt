"""Guard the two optional experiments in the operated Delta transport."""
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing import heat
from fdmr_plugins.transport import Network, surface_exchange as sx


def meteorology():
    names = ["air_temperature", "dew_point", "wind_speed", "cloud_cover", "air_pressure"]
    weather = {k: np.full(773, v) for k, v in zip(names, [19., 12., 2., .7, 1010.])}
    weather["air_temperature"][:673] = 12 + np.arange(673) % 96 / 8
    support = {k: dict(forecast=False, week_samples=672, age_steps=0) for k in names}
    return dict(start=0, issue=672 * 900, weather=weather, weather_support=support)


def test_week_keeps_the_clock_and_original_inputs():
    data = meteorology()
    old = data["weather"]["air_temperature"].copy()
    result = oq.weekly_weather(data, np.asarray)["air_temperature"]
    np.testing.assert_array_equal(result[:673], old[:673])
    np.testing.assert_array_equal(result[673:], old[1:101])
    np.testing.assert_array_equal(data["weather"]["air_temperature"], old)


@pytest.mark.parametrize("why", ["legacy", "partial", "forecast", "old", "gaps", "pressure",
                                "varying", "short", "nan", "timestamp"])
def test_do_not_replace_forecast_or_infer_missing_weather(why):
    data = meteorology()
    item = data["weather_support"]["wind_speed"]
    if why == "legacy":
        del data["weather_support"]
    elif why == "partial":
        del data["weather_support"]["dew_point"]
    elif why == "forecast":
        item["forecast"] = True
    elif why == "old":
        item["age_steps"] = 25
    elif why == "gaps":
        item["week_samples"] = 604
    elif why == "pressure":
        data["weather"]["air_pressure"][100] = 101325
    elif why == "varying":
        data["weather"]["air_temperature"][-1] += .1
    elif why == "short":
        data["issue"] -= 2 * 900
    elif why == "nan":
        data["weather"]["cloud_cover"][500] = np.nan
    elif why == "timestamp":
        data["issue"] += 1
    assert oq.weekly_weather(data, np.asarray) is None


def test_warmup_is_unchanged_and_calm_secondary_flux_is_radiative():
    data = meteorology()
    alt = oq.weekly_weather(data, np.asarray)
    alt["wind_speed"][:] = 0
    site = dict(lat=38., long=121.5, elev=5.)
    times = np.arange(773) * 900
    old = sx.Atmosphere(data["weather"], times, site)
    choice = sx.MissingWeather(data["weather"], alt, times, site, data["issue"])
    tw = np.array([13., 18.])
    for i in [0, 671, 672]:
        np.testing.assert_array_equal(choice.flux(i, tw), old.flux(i, tw))
    rad = heat.radiation(tw, alt["air_temperature"][673], heat.vapour_mmhg(12.), choice.other.sun[673], .7)
    np.testing.assert_allclose(choice.flux(673, tw), .5 * (rad + old.flux(673, tw)))


def test_read_only_sites_use_feet_and_skip_disconnected_channels():
    net = Network(2, [0], [1], [100.], [0.])
    grid = SimpleNamespace(net=net, channel_ids=[20])
    spec = dict(site="A", source="archive", parameter="turbidity_fnu", channel=20, distance=50 / .3048)
    points, missing = oq.sensors(grid, [spec, dict(spec, distance=-1), dict(spec, channel=22),
                                        dict(spec, distance=331)], [0, 900], 2.)
    assert len(missing) == 3
    point, = points
    assert (point.left, point.right) == (0, 1)
    assert point.weight == pytest.approx(.5)
    np.testing.assert_array_equal(point.values, [2., 2.])


@pytest.mark.parametrize("last", [None, -1, 0, 1, 24])
def test_weather_support_requires_a_sample_after_issue(last):
    """The last measurement can lag issue, making an expired forecast look current."""
    from fdmr_adapters import noaa_weather as nw
    from fdmr_runner import delta

    now = 8 * 86400
    cfg = dict(stations=[dict(nws="site")], forecast=dict(office="MTR", x=116, y=114))

    def values(src, station, key, start, end, present=False):
        if src == nw.NWS_FORECAST:
            if key != "air_temperature" or last is None:
                return []
            return [SimpleNamespace(t=now + i * 900, value=10. + i / 4) for i in range(-6, last + 1)]
        value = {"air_pressure": 1013., "wind_speed": 2., "cloud_cover": .5,
                 "dew_point": 10., "air_temperature": 16.}[key]
        return [SimpleNamespace(t=t, value=value) for t in range(0, now - 3600 + 1, 900)]

    support = {}
    wx, how = delta.weather(SimpleNamespace(values=values), cfg, 0, 961, now, True, support=support)
    valid = last is not None and last > 0
    assert support["air_temperature"]["forecast"] is valid
    assert not support["air_pressure"]["forecast"]
    assert (how["air_temperature"].startswith("forecast")) is valid
    data = dict(start=0, issue=now, weather=wx, weather_support=support)
    assert (oq.weekly_weather(data, np.asarray) is None) is valid
    if not valid:
        assert wx["air_temperature"] == [16.] * 961
