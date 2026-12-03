import json
from argparse import Namespace
from calendar import timegm
from urllib.parse import parse_qs, urlsplit

import pytest

from fdmr_adapters.usgs import UsgsAdapter
from fdmr_adapters import nwps
from fdmr_runner import fetch, virtual
from fdmr_runner.region import load_region
from fdmr_store import Store, Value

NOW = timegm((2026, 12, 3, 12, 0, 0))
MEASUREMENT_TIME = NOW - 900


class UsgsResponse:
    def __init__(self):
        self.continuous = []

    def get_json(self, url):
        parsed = urlsplit(url)
        if "/time-series-metadata/" in parsed.path:
            return {"features": []}
        assert "/continuous/" in parsed.path
        q = parse_qs(parsed.query)
        self.continuous.append((q["monitoring_location_id"][0], q["parameter_code"][0]))
        return {"features": [{"properties": {
            "time": "2026-12-03T11:45:00Z", "value": "2.0", "unit_of_measure": "ft^3/s",
            "approval_status": "Provisional", "time_series_id": "Dry Creek",
        }}]}


@pytest.mark.parametrize("normal_gauge", [False, True])
def test_virtual_measurement_dispatches_once_even_if_shared(tmp_path, normal_gauge):
    region = 'id = "test"\nname = "test"\ntimezone = "UTC"\n'
    if normal_gauge:
        region += """
[[gauges]]
source = "usgs"
site = "11329500"
name = "Dry Creek"
reach = "mokelumne"
role = "tributary"
"""
    (tmp_path / "region.toml").write_text(region, encoding="utf-8")
    (tmp_path / "virtual_gauges.toml").write_text("""
[[gauge]]
id = "one"
measured = { source = "usgs", site = "11329500" }

[[gauge]]
id = "two"
measured = { source = "usgs", site = "11329500", parameter = "discharge" }

[[gauge]]
id = "three"
measured = { source = "usgs", site = "11329500", parameter = "discharge_tidally_filtered" }
""", encoding="utf-8")
    (tmp_path / "catchments.json").write_text(json.dumps({"catchments": {"one": {}, "two": {}, "three": {}}}), encoding="utf-8")
    args = Namespace(region=tmp_path, store=tmp_path / "store.sqlite", fresh=30, pause=0,
                     forecast_only=False, no_measurements=True)
    store = Store()
    r = fetch.Run(args, load_region(tmp_path), store, NOW, NOW - 2 * fetch.DAY)
    client = UsgsResponse()
    r.usgs = UsgsAdapter(store, client)
    fetch.plan_gauges(r, fetch.UsgsSeries(r))
    r.run()
    assert sorted(client.continuous) == [("USGS-11329500", "00060"), ("USGS-11329500", "72137")]
    for parameter in ("discharge", "discharge_tidally_filtered"):
        assert store.values("usgs", "11329500", parameter, NOW - 3600, NOW) == [
            Value(MEASUREMENT_TIME, pytest.approx(0.056633694), "Provisional")
        ]


def test_virtual_measurement_ignores_future_and_null_gauge_rows():
    store = Store()
    gauge = {"id": "dry-creek", "name": "Dry Creek",
             "catchment": {"area_km2": 100, "cn": {"average": 75}, "lag_h": 2, "outlet_comid": 3953331,
                           "forecast": {"office": "STO", "x": 10, "y": 20}},
             "measured": {"source": "usgs", "site": "11329500"}}
    store.put_values("usgs", "11329500", "discharge", "m3/s",
                     [Value(MEASUREMENT_TIME, 2.0), Value(NOW, None), Value(NOW + 60, 50.0)])
    flow, entry = virtual.series(store, gauge, NOW - 3600, 900, 12, NOW)
    assert flow[3] == 2.0
    assert max(flow) == 2.0
    assert entry["last_reading"] == MEASUREMENT_TIME


def test_virtual_measurement_gaps_use_estimated_flow():
    store = Store()
    start = NOW - 3 * 3600
    gauge = {"id": "dry-creek", "name": "Dry Creek",
             "catchment": {"area_km2": 100, "cn": {"average": 75}, "lag_h": 2, "outlet_comid": 3953331,
                           "forecast": {"office": "STO", "x": 10, "y": 20}},
             "measured": {"source": "usgs", "site": "11329500"}}
    store.put_values(nwps.NWM, "3953331", "discharge", "m3/s", [Value(start, 1.0), Value(start + 3600, 5.0)])
    store.put_values("usgs", "11329500", "discharge", "m3/s", [Value(start, 2.0), Value(start + 7200, 3.0)])
    flow, _ = virtual.series(store, gauge, start, 3600, 6, NOW)
    assert flow[:3] == [2.0, 4.0, 3.0]
