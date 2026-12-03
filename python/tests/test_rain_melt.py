import gzip
import io
import tarfile
from calendar import timegm

import h5py
import numpy as np
import pytest

from fdmr_adapters import areas, http, nws_precip, snodas
from fdmr_runner import soil, virtual
from fdmr_store import Store, Value

DAY = 86_400


def test_the_grids_south_west_cell_is_where_hrap_puts_it():
    lon, lat = nws_precip.lonlat(np.array(-1902530.86073866), np.array(-7617164.94569394))
    assert float(lat) == pytest.approx(23.117, abs=0.004) and float(lon) == pytest.approx(-119.023, abs=0.002)  # a fifteenth of a cell


def test_cells_in_an_area():
    la, lo = np.meshgrid([38.2, 38.1], [-122.2, -122.1], indexing="ij")
    assert areas.members(la, lo, {"box": [-122.15, 38.05, -122.0, 38.15]}).tolist() == [[False, False], [False, True]]


def stage_iv_nc(observation, normal):
    buf = io.BytesIO()
    with h5py.File(buf, "w") as f:
        f["x"] = [-1_900_000, -1_895_000, -1_890_000]
        f["y"] = [-7_600_000, -7_595_000]
        f["time"] = 0
        f["observation"] = observation
        f["normal"] = normal
        f["normal"].attrs["_FillValue"] = 9999.0
    return buf.getvalue()


RAIN_SITE = "area:rain-test"
RAIN_AREA = [{"site": RAIN_SITE, "box": [-120.0, 22.0, -118.0, 24.0]}]
NOV_29 = timegm((2026, 11, 29, 0, 0, 0))
NOON = DAY // 2


def test_stage_iv_area_mean_keeps_zero_and_excludes_missing_cells():
    archive = stage_iv_nc(
        [[0.0, 1.0, -10000.0], [-1e31, float("inf"), float("nan")]],
        [[0.0, 2.0, 9999.0], [-10000.0, float("-inf"), float("nan")]],
    )
    store = Store()
    assert nws_precip.NwsPrecipAdapter(store, get=lambda _: archive).fetch(RAIN_AREA, NOV_29, NOV_29) == 2
    obs = store.values("nws-precip", RAIN_SITE, "precipitation_24h", NOV_29, NOV_29 + DAY)[0]
    normal = store.values("nws-precip", RAIN_SITE, "precipitation_normal_24h", NOV_29, NOV_29 + DAY)[0]
    assert obs.t == NOV_29 + NOON and obs.value == pytest.approx(12.7)
    assert normal.value == pytest.approx(25.4)
    assert obs.qualifier == normal.qualifier == "valid_cells=2/6"
    assert store.unit("nws-precip", RAIN_SITE, "precipitation_24h") == "mm"


def test_stage_iv_retries_missing_exact_date_even_with_later_day_held():
    archive = stage_iv_nc(np.zeros((2, 3)), np.ones((2, 3)))
    store = Store()
    older_available = False
    requests = []

    def get(url):
        requests.append(url)
        if "20261129" in url and not older_available:
            raise _http_error(404)
        return archive

    adapter = nws_precip.NwsPrecipAdapter(store, get=get)
    assert adapter.fetch(RAIN_AREA, NOV_29, NOV_29 + DAY) == 2
    older_available = True
    assert adapter.fetch(RAIN_AREA, NOV_29, NOV_29 + DAY) == 2
    assert [url.rsplit("_", 2)[1] for url in requests] == ["20261129", "20261130", "20261129"]
    rows = store.values("nws-precip", RAIN_SITE, "precipitation_24h", NOV_29, NOV_29 + 2 * DAY)
    assert [(v.t, v.value) for v in rows] == [(NOV_29 + NOON, 0.0), (NOV_29 + DAY + NOON, 0.0)]


def test_stage_iv_replaces_legacy_invalid_rain_and_repairs_a_missing_normal():
    archive = stage_iv_nc(np.full((2, 3), 1.0), np.full((2, 3), 2.0))
    store = Store()
    t = NOV_29 + NOON
    store.put_values("nws-precip", RAIN_SITE, "precipitation_24h", "mm", [Value(t, -254000.0), Value(t + DAY, 0.0)])
    store.put_values("nws-precip", RAIN_SITE, "precipitation_normal_24h", "mm", [Value(t, 17.0)])
    adapter = nws_precip.NwsPrecipAdapter(store, get=lambda _: archive)
    assert adapter.fetch(RAIN_AREA, NOV_29, NOV_29 + DAY) == 2
    assert adapter.fetch(RAIN_AREA, NOV_29, NOV_29 + DAY) == 0
    obs = store.values("nws-precip", RAIN_SITE, "precipitation_24h", t, t + 2 * DAY)
    normal = store.values("nws-precip", RAIN_SITE, "precipitation_normal_24h", t, t + 2 * DAY)
    assert [v.value for v in obs] == pytest.approx([25.4, 0.0])
    assert [v.value for v in normal] == pytest.approx([17.0, 50.8])


def test_stage_iv_does_not_store_an_area_day_with_no_valid_cells():
    archive = stage_iv_nc(np.full((2, 3), -10000.0), np.zeros((2, 3)))
    store = Store()
    assert nws_precip.NwsPrecipAdapter(store, get=lambda _: archive).fetch(RAIN_AREA, NOV_29, NOV_29) == 1
    assert not store.values("nws-precip", RAIN_SITE, "precipitation_24h", NOV_29, NOV_29 + DAY)
    assert store.values("nws-precip", RAIN_SITE, "precipitation_normal_24h", NOV_29, NOV_29 + DAY)[0].value == 0.0


def test_virtual_gauge_forecast_fills_a_missing_day_without_overwriting_measured_zero():
    store = Store()
    start = NOV_29 + NOON
    now = start + 3 * DAY
    hour = 3600
    gauge = {"id": "rain-test", "catchment": {"forecast": {"office": "STO", "x": 10, "y": 20}}}
    store.put_values("nws-precip", virtual.site(gauge), "precipitation_24h", "mm",
                     [Value(start + DAY, -254000.0), Value(start + 2 * DAY, 0.0), Value(now, float("inf"))])
    store.put_values("nws-forecast", "STO/10,20", "precipitation", "mm",
                     [Value(start + 6 * hour, 4.0), Value(start + DAY, 3.0), Value(start + 2 * DAY, 2.0)])
    rain, measured_to, forecast_to = virtual.hourly_rain(store, gauge, start, 72, now)
    assert (rain[6], rain[24], rain[48]) == (4.0, 0.0, 2.0)
    assert (measured_to, forecast_to) == (start + 2 * DAY, start + 2 * DAY + hour)


def test_runoff_reports_unobserved_hours_separately_from_measured_zero():
    store = Store()
    start = NOV_29 + NOON
    gauge = {"id": "rain-test", "catchment": {"cn": {"average": 75}, "area_km2": 100, "lag_h": 2}}
    store.put_values("nws-precip", virtual.site(gauge), "precipitation_24h", "mm",
                     [Value(start - 3 * DAY, 0.0), Value(start + DAY, 0.0), Value(start + 2 * DAY, -254000.0)])
    _, basis = virtual.estimate(store, gauge, start, 48, start + 2 * DAY, use_forecast=False)
    assert basis["rain_missing_hours"] == 24
    assert basis["rain_spin_up_missing_hours"] == 216


def test_water_in_uses_latest_valid_rain_and_normals_for_the_same_dates():
    store = Store()
    t = NOV_29 + NOON
    store.put_values("nws-precip", RAIN_SITE, "precipitation_24h", "mm",
                     [Value(t - 2 * DAY, 3.0), Value(t - DAY, -254000.0), Value(t, 0.0),
                      Value(t + DAY, float("inf")), Value(t + 3 * DAY, 100.0)])
    store.put_values("nws-precip", RAIN_SITE, "precipitation_normal_24h", "mm",
                     [Value(t - 2 * DAY, 1.0), Value(t - DAY, 100.0), Value(t, 2.0)])
    assert soil.water_in(store, RAIN_SITE, t + DAY) == {
        "rain_day_end": t, "rain_24h_mm": 0.0, "rain_7d_mm": 3.0, "rain_7d_days": 2,
        "rain_7d_percent_normal": 100,
    }


def test_water_in_omits_normal_percent_when_only_the_counts_match():
    store = Store()
    t = NOV_29 + NOON
    store.put_values("nws-precip", RAIN_SITE, "precipitation_24h", "mm", [Value(t - DAY, 1.0), Value(t, 2.0)])
    store.put_values("nws-precip", RAIN_SITE, "precipitation_normal_24h", "mm", [Value(t - 2 * DAY, 2.0), Value(t, 2.0)])
    assert "rain_7d_percent_normal" not in soil.water_in(store, RAIN_SITE, t)


def snodas_tar(melt_raw: int, swe_raw: int) -> bytes:
    hdr = ("Number of columns: 3\nNumber of rows: 2\nBenchmark x-axis coordinate: -122.0\nBenchmark y-axis coordinate: 38.0\n"
           "X-axis resolution: 0.01\nY-axis resolution: 0.01\n")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for code, raw in (("1044", melt_raw), ("1034", swe_raw)):
            grid = np.full((2, 3), raw, dtype=">i2")
            grid[0, 0] = -9999
            for name, data in ((f"us_ssmv1{code}x.dat.gz", gzip.compress(grid.tobytes())), (f"us_ssmv1{code}x.txt.gz", gzip.compress(hdr.encode()))):
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def test_snodas_units_and_no_data():
    got = snodas.read(snodas_tar(melt_raw=250, swe_raw=40))
    melt, h = got["snowmelt_24h"]
    assert np.isnan(melt[0, 0]) and melt[1, 2] == pytest.approx(2.5)  # 250 / 100000 m = 2.5 mm
    assert got["snow_water_equivalent"][0][1, 1] == pytest.approx(40.0)  # 40 / 1000 m = 40 mm
    lat, lon = snodas.axes(h)
    assert lat.tolist() == pytest.approx([38.0, 37.99]) and lon.tolist() == pytest.approx([-122.0, -121.99, -121.98])


def test_no_melt_where_there_is_no_snow():
    got = snodas.read(snodas_tar(melt_raw=-9999, swe_raw=0))
    melt = got["snowmelt_24h"][0]
    assert np.isnan(melt[0, 0]) and melt[1, 1] == 0.0  # the no-data corner stays unknown


def test_snodas_fetch_stores_an_area_mean_once():
    store = Store()
    a = snodas.SnodasAdapter(store, get=lambda url: snodas_tar(100, 20))
    day = 20_000 * DAY
    assert a.fetch([{"site": "area:x", "box": [-122.1, 37.9, -121.9, 38.1]}], day, day) == 2
    assert store.values("snodas", "area:x", "snowmelt_24h", day, day + DAY)[0].value == pytest.approx(1.0)
    assert a.fetch([{"site": "area:x", "box": [-122.1, 37.9, -121.9, 38.1]}], day, day) == 0


def test_water_in_sums_the_week_against_normal():
    store = Store()
    now = 100 * DAY
    t = now - DAY + 12 * 3600
    store.put_values("nws-precip", "area:x", "precipitation_24h", "mm", [Value(t - k * DAY, 2.0, None) for k in range(7)])
    store.put_values("nws-precip", "area:x", "precipitation_normal_24h", "mm", [Value(t - k * DAY, 1.0, None) for k in range(7)])
    got = soil.water_in(store, "area:x", now)
    assert got["rain_24h_mm"] == 2.0 and got["rain_7d_mm"] == 14.0 and got["rain_7d_percent_normal"] == 200


def _http_error(code):
    import urllib.error

    return urllib.error.HTTPError("u", code, "x", {}, None)


def test_a_missing_old_day_is_skipped_and_named_not_a_stall():
    """#91: a day that will never come no longer holds back the days after it,
    and the failure reaches the fetch status."""
    store = Store()
    first = 20_000 * DAY

    calls = []

    def get(url):
        calls.append(url)
        if len(calls) == 1:
            raise _http_error(404)
        return snodas_tar(100, 20)

    a = snodas.SnodasAdapter(store, get=get)
    area = [{"site": "area:x", "box": [-122.1, 37.9, -121.9, 38.1]}]
    with pytest.raises(http.PartialFetch) as e:
        a.fetch(area, first, first + 4 * DAY + 1)  # a 404 for an old day, not one just due
    assert e.value.kept == 8 and len(e.value.errors) == 1  # days 2-5 kept, 2 values each
    assert store.values("snodas", "area:x", "snowmelt_24h", first + DAY, first + 5 * DAY)


def test_the_newest_day_not_posted_yet_is_no_failure():
    store = Store()
    a = snodas.SnodasAdapter(store, get=lambda url: (_ for _ in ()).throw(_http_error(404)))
    day = 20_000 * DAY
    assert a.fetch([{"site": "area:x", "box": [-122.1, 37.9, -121.9, 38.1]}], day, day) == 0


def test_a_new_area_is_filled_in_beside_one_already_done():
    store = Store()
    a = snodas.SnodasAdapter(store, get=lambda url: snodas_tar(100, 20))
    day = 20_000 * DAY
    old = {"site": "area:old", "box": [-122.1, 37.9, -121.9, 38.1]}
    a.fetch([old], day, day)
    new = {"site": "area:new", "box": [-122.1, 37.9, -121.9, 38.1]}
    assert a.fetch([old, new], day, day) > 0  # before #91 the first area being done skipped the day
    assert store.values("snodas", "area:new", "snowmelt_24h", day, day + DAY)
