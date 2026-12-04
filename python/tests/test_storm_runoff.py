"""Scientific-support checks for the prespecified runoff diagnosis."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import pytest

from fdmr_plugins.river_routing import runoff

ROOT = Path(__file__).resolve().parents[2]
SPEC = spec_from_file_location("storm_diagnostic", ROOT / "tools/validation/storm_runoff/run.py")
diagnostic = module_from_spec(SPEC)
SPEC.loader.exec_module(diagnostic)


def test_quality_flags_and_missing_native_quarter_hour_cannot_enter_hourly_truth():
    rows = [{"t": i * 900, "value": 1.0, "qualifier": None, "approval_status": "Approved"}
            for i in range(12)]
    rows[1]["qualifier"] = "Estimated"
    del rows[6]
    hourly, flags = diagnostic.hourly_gauge(rows)
    assert set(hourly) == {7200}
    assert hourly[7200] == pytest.approx(diagnostic.CFS)
    assert flags == {"Estimated": 1}


def test_daily_smearing_changes_cn_event_partition_at_equal_rain_depth():
    native = [20.0] + [0.0] * 46 + [20.0]
    daily = [40.0 / 48] * 48
    s = runoff.retention_mm(77)
    q_native, native_events = diagnostic.trace(native, s)
    q_daily, daily_events = diagnostic.trace(daily, s)
    q_control, _ = diagnostic.trace(native, s, diagnostic.event_labels(daily))
    assert len(native_events) == 2 and len(daily_events) == 1
    assert sum(q_native) < sum(q_daily)
    assert sum(q_control) == pytest.approx(sum(q_daily), abs=1e-10)
    assert q_native == pytest.approx(runoff.storm_runoff(native, lambda _: s))


def test_generated_water_is_retained_when_the_hydrograph_tail_is_included():
    excess = [0.0] * 47 + [1.0]
    truncated = runoff.flow_m3s(excess, 1.0, 7.9)
    complete = runoff.flow_m3s(excess + [0.0] * 40, 1.0, 7.9)
    assert sum(truncated) * 3600 < 1000
    assert sum(complete) * 3600 == pytest.approx(1000)


def test_all_models_use_same_cohort_and_gaps_censor_full_event_timing():
    actual = {i * 3600: v for i, v in enumerate([1, 4, 2, 1])}
    predictions = {"a": [1, 3, None, 1], "b": [1, 5, 2, 1]}
    result = diagnostic.score_cohort(actual, predictions, 0, 4, 1)
    assert result["matched_hours"] == 3
    assert result["matched_hour_starts"] == [0, 3600, 10800]
    assert all(v["peak_error_hours"] is None for v in result["models"].values())
    assert result["observed_covered_total_volume_m3"] == 6 * 3600


def test_no_common_support_is_missing_not_a_zero_error_forecast():
    result = diagnostic.score_cohort({0: 1.0}, {"nwm": [None]}, 0, 1, 1)
    assert result["matched_hours"] == 0 and result["models"] == {}
    assert result["status"] == "no_common_support"


def test_missing_rain_cannot_reset_a_storm_as_if_it_were_dry():
    with pytest.raises(ValueError, match="missing rain"):
        diagnostic.event_labels([20, float("nan"), 30])


def test_end_of_window_peak_and_unobserved_recession_are_censored():
    assert diagnostic.timing([1, 2, 3], 1, True)["status"] == "edge_peak"
    result = diagnostic.timing([1, 4, 3], 1, True)
    assert result["peak_hour"] == 1 and result["half_recession_hour"] is None
    assert result["status"] == "tail_censored"


def test_future_verification_cannot_change_predictions(tmp_path):
    plan = ROOT / "tools/validation/storm_runoff/plan.toml"
    start, hours, lead = 1_794_960_000, 96, 240
    rain = [{"mm": 0.0} for _ in range(10)] + [{"mm": 30.0}, {"mm": 0.0}, {"mm": 0.0}, {"mm": 0.0}]
    data = {"plan_sha256": diagnostic.sha(plan),
            "catchment": {"area_km2": 842.9, "cn": {"average": 77.0}, "lag_h": 7.9,
                          "outlet_comid": 3953331, "flow_length_km": 86.4, "slope_pct": 16.3},
            "gauge_rows_cfs": [{"t": t, "value": 1.0, "qualifier": None}
                for t in range(start - 24 * 3600, start + hours * 3600, 900)],
            "nwm_rows_m3s": [], "nwm_source_vintage": "synthetic test",
            "windows": [{"name": "fixture", "start": start, "end": start + hours * 3600,
                         "spin_start": start - lead * 3600, "stage_iv": rain,
                         "mrms": [{"millimetres": 30.0 if i == 12 else 0.0} for i in range(hours)]}]}
    source = tmp_path / "data.json"
    source.write_text(json.dumps(data))
    diagnostic.run(source, plan, tmp_path / "first")
    for row in data["gauge_rows_cfs"]:
        if row["t"] >= start:
            row["value"] = 500.0
    source.write_text(json.dumps(data))
    diagnostic.run(source, plan, tmp_path / "changed")
    first = json.loads((tmp_path / "first/trajectories.json").read_text())["fixture"]
    changed = json.loads((tmp_path / "changed/trajectories.json").read_text())["fixture"]
    assert first["models"] == changed["models"]
    assert first["observed"] != changed["observed"]
