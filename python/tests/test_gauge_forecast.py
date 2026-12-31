import json
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest
from fdmr_runner.gauge_forecast import build, predict
from fdmr_store import Value


def test_short_lead_inputs_refresh_while_regular_gauges_stay_cached():
    from fdmr_runner.fetch import plan_stations

    base = {"source": "noaa-tides", "name": "Test", "quantities": ["water_level"]}
    stations = [dict(base, site="rapid", max_hold_s=1800), dict(base, site="regular")]
    region = SimpleNamespace(stations=stations, gauges=[])
    run = SimpleNamespace(
        region=region,
        store=Mock(),
        gauges_too=True,
        attempt=Mock(),
        start=0,
        now=ISSUE,
        fresh_s=3600,
    )
    run.store.time_bounds.return_value = (0, ISSUE - 3600)
    plan_stations(run)
    assert [c.args[0] for c in run.attempt.call_args_list] == ["noaa rapid water_level"]
    run.attempt.reset_mock()
    run.store.time_bounds.return_value = (0, ISSUE - 600)
    plan_stations(run)
    run.attempt.assert_not_called()


CFG = {"inlet": "entrance", "sites": ["harbor", "bay"], "datum": "NAVD"}
ISSUE = 1800000000
CUT = ISSUE - 1800


class Readings:
    def __init__(self, omit=None):
        self.omit = omit or (lambda s, p, t: False)

    def values(self, src, site, parameter, start, end, present):
        assert src == "noaa-tides" and present
        observed = parameter == "water_level"
        if observed:
            assert end <= CUT + 1
        step = 360 if observed else 900
        for t in range(-(-start // step) * step, end, step):
            if self.omit(site, parameter, t):
                continue
            base = 1.3 if site == "entrance" else 0.7
            residual = 0.1 + (0.05 if site == "entrance" else 0.2) * np.sin(
                2 * np.pi * (t - CUT) / 86400
            )
            yield Value(t, base + residual if observed else base, "NAVD")


def test_local_harmonics_and_independent_datum():
    forecast = build(Readings(), CFG, ISSUE)
    assert len(forecast["stations"]) == 2
    for row in forecast["stations"]:
        assert row["level_m"] == pytest.approx(
            0.8 + 0.2 * np.sin(np.pi * np.array([1.5, 2.5, 3.5]) / 12), abs=0.00006
        )
        assert row["table_m"] == [0.7] * 3
    json.dumps(forecast, allow_nan=False)


def test_drops_unsupported_points_and_inlet():
    assert build(Readings(), dict(CFG, datum="MLLW"), ISSUE) is None
    assert (
        build(Readings(lambda s, p, t: s == "entrance" and t > CUT - 1000), CFG, ISSUE)
        is None
    )
    assert build(Readings(lambda s, p, t: t < CUT - 36000), CFG, ISSUE) is None
    missing = Readings(
        lambda s, p, t: s == "bay" and p == "tide_prediction" and t >= ISSUE + 7200
    )
    assert [r["site"] for r in build(missing, CFG, ISSUE)["stations"]] == ["harbor"]


def test_missing_tide_and_no_extrapolation():
    t = np.array([0, 900, 2700])
    v = predict(t, t * 2, np.array([-60, 0, 450, 900, 1800, 2700, 3000]))
    np.testing.assert_allclose(v, [np.nan, 0, 900, 1800, np.nan, 5400, np.nan])
