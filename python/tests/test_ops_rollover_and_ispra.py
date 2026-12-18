"""Unit tests for the DSM2 year-end rollover fix and live ISPRA/IOC adapter."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from fdmr_adapters.ispra import DAY, HOUR, SOURCE, IspraAdapter
from fdmr_plugins.dsm2 import dss, study
from fdmr_runner import fetch as fetch_mod
from fdmr_runner.region import load_region
from fdmr_store import Store


class _FakeDss:
    def __init__(self, year_values: dict[int, list[float]]) -> None:
        self.year_values = year_values

    def read(self, src: str, path: str, start: int, n: int):
        d = datetime.fromtimestamp(start - dss.PST, timezone.utc)
        vals = self.year_values[d.year]
        return list(vals[:n]), "UMHOS/CM", "INST-VAL"


def test_dsm2_reference_year_dec31_rollover() -> None:
    for ref_year, n_days in ((2024, 366), (2023, 365)):
        for step in (86_400, 3_600, 900):
            n_vals = (n_days * DAY) // step
            vals = [float(k + 1) for k in range(n_vals)]
            ry = study.ReferenceYear(_FakeDss({ref_year: vals}), ref_year)
            s = ry.regular("fake.dss", "/DELTACD/1/DRAIN-EC//1DAY/DWR-BDO/", step)

            # Check 2026-12-29 .. 2027-01-03 (includes 31DEC2026 2400 == 2027-01-01 00:00 PST).
            t_start = int(datetime(2026, 12, 29, tzinfo=timezone.utc).timestamp()) + dss.PST + step
            n_out = (5 * DAY) // step
            got = ry.same_days(s, t_start, n_out)
            assert len(got) == n_out
            assert all(v is not None for v in got), f"gap found for ref_year={ref_year}, step={step}"

            # Check exact interval-start day matching across year boundary.
            idx_dec31_end = (DAY * 3) // step - 1
            t_dec31_start = t_start + idx_dec31_end * step - step
            ref_dec31_start = study.same_day_in(ref_year, t_dec31_start)
            d_ref = datetime.fromtimestamp(ref_dec31_start - dss.PST, timezone.utc)
            assert (d_ref.month, d_ref.day) == (12, 31)
            expected_idx = (ref_dec31_start + step - s.t0) // step
            assert got[idx_dec31_end] == vals[expected_idx]

            # Check 2028 leap-year rollover (2028-02-27 .. 2028-03-02).
            t_leap = int(datetime(2028, 2, 27, tzinfo=timezone.utc).timestamp()) + dss.PST + step
            got_leap = ry.same_days(s, t_leap, (4 * DAY) // step)
            assert all(v is not None for v in got_leap), f"leap gap found for ref_year={ref_year}, step={step}"


def test_ispra_adapter_ioc_dedup_forecast_and_catchment(tmp_path: Path) -> None:
    store = Store(tmp_path / "fdmr.sqlite")
    now = int(datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc).timestamp())
    t_obs0 = now - 10 * DAY

    calls: list[str] = []

    def fake_get_json(url: str, timeout: float = 30.0):
        calls.append(url)
        if "ioc-sealevelmonitoring.org" in url:
            # Return synthetic deterministic 10-min tidal wave for unit test.
            q = dict(part.split("=", 1) for part in url.split("?", 1)[1].split("&"))
            cur = datetime.strptime(q["timestart"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            end = datetime.strptime(q["timestop"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            rows = []
            while cur < end:
                ts = int(cur.timestamp())
                val = 0.25 + 0.40 * np.sin(2.0 * np.pi * (ts - t_obs0) / (12.4206 * 3600.0))
                rows.append({"slevel": round(float(val), 4), "stime": cur.strftime("%Y-%m-%d %H:%M:%S"), "sensor": "rad"})
                cur += timedelta(minutes=10)
            return rows
        if "marine-api.open-meteo.com" in url:
            ts = [now - 72 * HOUR + i * HOUR for i in range(192)]
            hs = [0.20 + 0.05 * np.sin(2.0 * np.pi * i / 12.42) + (0.15 if i >= 80 else 0.0) for i in range(192)]
            return {"hourly": {"time": ts, "sea_level_height_msl": hs}}
        if "api.open-meteo.com" in url:
            ts = [now - 16 * DAY + i * HOUR for i in range(23 * 24)]
            precip = [12.0 if (15 * 24 <= i < 15 * 24 + 6) else 0.0 for i in range(len(ts))]
            ws = [6.5 for _ in ts]
            wd = [135.0 for _ in ts]
            return {"hourly": {"time": ts, "precipitation": precip, "wind_speed_10m": ws, "wind_direction_10m": wd}}
        raise AssertionError(f"unexpected url: {url}")

    adapter = IspraAdapter(store, get_json=fake_get_json)
    start = now - 8 * DAY
    n1 = adapter.fetch_water_level("LIDO_DIGA_SUD", "ve19", start, now, lag_s=0.0)
    ioc_calls_first = sum(1 for u in calls if "ioc-sealevelmonitoring.org" in u)
    # Using exact same window without lag delta hits cache; small lag uses padded range.
    n2 = adapter.fetch_water_level("MALAMOCCO_DIGA_NORD", "ve19", start, now, lag_s=0.0)
    ioc_calls_second = sum(1 for u in calls if "ioc-sealevelmonitoring.org" in u)
    assert n1 > 1000 and n2 == n1
    assert ioc_calls_second == ioc_calls_first

    # Distinct lag_s shifts timestamps properly.
    n3 = adapter.fetch_water_level("CHIOGGIA_DIGA_SUD", "ve19", start, now, lag_s=600.0)
    assert n3 > 1000
    lido_last = store.values(SOURCE, "LIDO_DIGA_SUD", "water_level", now - 2 * HOUR, now + 1, present=True)[-1]
    chio_last = store.values(SOURCE, "CHIOGGIA_DIGA_SUD", "water_level", now - 2 * HOUR, now + 1, present=True)[-1]
    assert lido_last.value != chio_last.value

    # Forecast covers +48h and joins the latest observation continuously.
    nfc = adapter.fetch_water_level_forecast("LIDO_DIGA_SUD", 12.4265, 45.4182, now, ahead_s=4 * DAY)
    assert nfc > 500
    fc_vals = store.values(SOURCE, "LIDO_DIGA_SUD", "water_level_forecast", lido_last.t, now + 4 * DAY + 1, present=True)
    assert fc_vals[0].t == lido_last.t
    assert abs(fc_vals[0].value - lido_last.value) < 0.01
    assert fc_vals[-1].t >= now + 2 * DAY

    # Wind storage.
    nw = adapter.fetch_wind("PTF_ACQUA_ALTA", 12.5083, 45.3142, start, now)
    assert nw > 200

    # Discharge routing respects max_flow_m3_s cap and also_sites mirroring.
    nd = adapter.fetch_discharge(
        "NAVIGLIO_FUSINA", 12.2557, 45.4222,
        {"area_km2": 145.0, "cn_avg": 77.0, "lag_h": 8.0, "baseflow_m3_s": 6.5, "max_flow_m3_s": 22.0},
        start, now, forecast=True, also_sites=("NAVIGLIO_ALIAS",),
    )
    assert nd > 200
    q_obs = store.values(SOURCE, "NAVIGLIO_FUSINA", "discharge", start, now + 1, present=True)
    q_fc = store.values(SOURCE, "NAVIGLIO_FUSINA", "discharge_forecast", now, now + 7 * DAY + 1, present=True)
    assert q_obs and max(v.value for v in q_obs) <= 22.0001
    assert q_fc and max(v.value for v in q_fc) > 6.5
    assert store.values(SOURCE, "NAVIGLIO_ALIAS", "discharge", start, now + 1, present=True)

    # plan_ispra on real venice-lagoon region.toml must NEVER plan fetches for interior stations.
    region_dir = Path(__file__).resolve().parents[2] / "regions" / "venice-lagoon"
    region = load_region(region_dir)
    args = argparse.Namespace(region=str(region_dir), store=str(tmp_path / "fdmr.sqlite"), forecast_only=False, pause=0.0)
    run = fetch_mod.Run(args, region, store, float(now), float(start))
    fetch_mod.plan_ispra(run)
    assert "ioc-sealevelmonitoring.org" in run.queues
    assert len(run.queues["ioc-sealevelmonitoring.org"]) > 0
    # Verify interior stations have no configured ioc_code or catchment and zero rows in store.
    for interior in ("PUNTA_SALUTE", "BURANO", "CHIOGGIA_VIGO", "MARGHERA"):
        st = next(s for s in region.stations if s["site"] == interior)
        assert not st.get("ioc_code") and not st.get("catchment")
        assert store.values(SOURCE, interior, "water_level", 0, now + 10 * DAY, present=True) == []
    # Also ensure Gauge fields are parsed for dese_mogliano / dese_altino.
    dese = next(g for g in region.gauges if g.site == "dese_mogliano")
    assert dese.catchment and dese.also_sites == ["DESE_MOGLIANO"]
    store.close()
