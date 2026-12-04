"""Readiness must fail for unsupported hours even when a later row exists."""

import json

import pytest
from fdmr_runner import ensemble
from fdmr_store import Value

ISSUE = 1_795_089_600
HOUR = 3600
END = ISSUE + 336 * HOUR


def series(hours=336, *, start=0, available=ISSUE + 4 * HOUR, members=(0, 1)):
    return ensemble.Series(ISSUE, available, members,
                           {ISSUE + h * HOUR: (10, 20) for h in range(start, hours + 1)})


def joint_weather():
    return {"mode": "joint", "reference": "archived provider weather",
            "linkage_method": "provider_member_mapping", "linkage_reference": "provider mapping receipt",
            "linkage_sha256": "a" * 64, "member_links": {0: "trace-a", 1: "trace-b"}}


def readiness(native=None, routed=None, observations=None, weather=None, weather_forcing=None, operations=None):
    return ensemble.forecast_readiness(
        native or {"upper": series(), "lower": series(264)},
        routed or {"handoff": series(252, start=1)}, observations or {},
        weather=weather, weather_forcing=weather_forcing, operations=operations)


def test_short_archives_fixed_weather_and_missing_operations_cannot_claim_fourteen_days():
    got = readiness(weather={"mode": "deterministic", "reference": "shared weather"},
                    operations={"american_release": None})
    assert got["status"] == "incomplete"
    assert not got["joint_forecast_ready"]
    assert got["requested_horizon_hours"] == 336
    assert got["issue"] == ISSUE and got["available_at"] == ISSUE + 4 * HOUR
    assert got["nominal_window_remaining_hours"] == 332
    assert got["native_forcing"]["upper"]["native_end"] == END
    assert got["native_forcing"]["lower"]["contiguous_end"] == ISSUE + 264 * HOUR
    assert got["routed_forecast"]["handoff"]["contiguous_end"] == ISSUE + 252 * HOUR
    reasons = {(r["code"], r.get("input")) for r in got["reasons"]}
    assert ("native_forcing_incomplete", "lower") in reasons
    assert ("routed_forecast_incomplete", "handoff") in reasons
    assert ("weather_not_joint", None) in reasons
    assert ("operation_forcing_missing", "american_release") in reasons


def test_missing_member_inside_weather_window_is_not_hidden_by_full_tail():
    weather = series()
    weather.values[ISSUE + 300 * HOUR] = (10, None)
    got = readiness(native={"upper": series()}, routed={"handoff": series(start=1)},
                    weather=joint_weather(), weather_forcing={"air_temperature": weather},
                    operations={"american_release": series()})
    assert not got["joint_forecast_ready"]
    support = got["weather_forcing"]["air_temperature"]
    assert support["native_end"] == END
    assert support["contiguous_end"] == ISSUE + 299 * HOUR
    assert support["first_missing"] == ISSUE + 300 * HOUR
    assert support["incomplete_member_rows"] == 1


def test_complete_forecast_and_partial_day_fourteen_outcomes_remain_separate():
    obs = [Value(ISSUE + h * HOUR, 15) for h in range(337) if h != 336]
    src = series(available=ISSUE)
    got = readiness(native={"upper": src}, routed={"handoff": src},
                    observations={"handoff": obs}, weather=joint_weather(),
                    weather_forcing={"air_temperature": src}, operations={"american_release": src})
    assert got["joint_forecast_ready"]
    assert not got["verification_ready"]
    assert got["outcomes"]["handoff"]["day14_pairs"] == 23
    assert got["outcomes"]["handoff"]["day14_expected"] == 24
    assert got["outcomes"]["handoff"]["missing_targets"] == [END]


def test_declared_complete_inputs_and_future_outcomes_can_pass_support_audit():
    obs = [Value(ISSUE + h * HOUR, 15) for h in range(337)]
    src = series(available=ISSUE)
    got = readiness(native={"upper": src}, routed={"handoff": src},
                    observations={"upper": obs, "handoff": obs}, weather=joint_weather(),
                    weather_forcing={"air_temperature": src}, operations={"american_release": src})
    assert got["joint_forecast_ready"] and got["verification_ready"]
    assert got["outcomes"]["handoff"]["pairs"] == 336
    assert got["reasons"] == got["verification_reasons"] == []


def test_short_weather_tail_and_unspecified_operations_are_reported():
    got = readiness(native={"upper": series()}, routed={"handoff": series(start=1)},
                    weather=joint_weather(), weather_forcing={"air_temperature": series(335)})
    assert got["weather_forcing"]["air_temperature"]["missing_rows"] == 1
    assert not got["joint_forecast_ready"]
    assert {r["code"] for r in got["nominal_reasons"]} == {"weather_forcing_incomplete", "operation_forcing_missing"}


def test_outcomes_do_not_count_as_forecast_pairs_beyond_the_native_or_routed_tail():
    obs = [Value(ISSUE + h * HOUR, 15) for h in range(337)]
    got = readiness(observations={"upper": obs, "lower": obs, "handoff": obs})
    assert got["outcomes"]["lower"]["pairs"] == 260
    assert got["outcomes"]["lower"]["day14_pairs"] == 0
    assert got["outcomes"]["lower"]["day14_observed_targets"] == 24
    assert got["outcomes"]["handoff"]["pairs"] == 248
    assert len(got["outcomes"]["handoff"]["missing_forecast_targets"]) == 84
    assert not got["outcomes"]["lower"]["complete"]


def test_late_receipt_does_not_turn_historical_outcomes_into_forecast_validation():
    late = series(available=END + HOUR)
    got = readiness(native={"upper": late}, routed={"handoff": late},
                    observations={"handoff": [Value(END, 15)]})
    assert not got["joint_forecast_ready"] and not got["verification_ready"]
    assert got["outcomes"]["handoff"]["pairs"] == 0
    assert any(r["code"] == "available_after_horizon" for r in got["nominal_reasons"])


def test_weather_linkage_cannot_be_inferred_from_ordinal_or_historical_year_labels():
    weather = joint_weather() | {"linkage_method": "historical_year_to_gefs_ordinal"}
    with pytest.raises(ValueError, match="linkage"):
        ensemble.weather_manifest((0, 1), weather)
    with pytest.raises(ValueError, match="linkage"):
        ensemble.weather_manifest((0, 1), joint_weather() | {"linkage_sha256": ""})
    got = readiness(weather=weather)
    assert any(r["code"] == "weather_linkage_unverified" for r in got["reasons"])


def test_readiness_rejects_mixed_issue_or_reordered_roster():
    with pytest.raises(ValueError, match="member"):
        readiness(native={"upper": series(), "lower": series(members=(1, 0))})
    wrong = ensemble.Series(ISSUE + HOUR, ISSUE + 4 * HOUR, (0, 1), {})
    with pytest.raises(ValueError, match="issue"):
        readiness(native={"upper": series(), "lower": wrong})


def test_joint_weather_without_actual_weather_rows_is_not_ready():
    got = readiness(native={"upper": series()}, routed={"handoff": series(start=1)},
                    weather=joint_weather(), operations={"american_release": series()})
    assert not got["joint_forecast_ready"]
    assert any(r["code"] == "weather_forcing_missing" for r in got["reasons"])


def test_one_remaining_hour_cannot_certify_fourteen_days_or_shrink_day14_denominator():
    late = series(available=ISSUE + 335 * HOUR)
    obs = [Value(END, 15)]
    got = readiness(native={"upper": late}, routed={"handoff": late},
                    observations={"upper": obs, "handoff": obs}, weather=joint_weather(),
                    weather_forcing={"temperature": late}, operations={"american_release": late})
    assert not got["joint_forecast_ready"] and not got["verification_ready"]
    assert got["nominal_forecast_ready"] and not got["elapsed_forecast_ready"]
    assert got["elapsed_requested_end"] == ISSUE + 671 * HOUR
    support = got["outcomes"]["handoff"]
    assert support["expected_pairs"] == 336
    assert support["eligible_pairs"] == support["pairs"] == 1
    assert support["day14_expected"] == 24
    assert support["day14_eligible"] == support["day14_pairs"] == 1
    assert support["prospective_complete"] and not support["complete"]


def test_elapsed_forecast_readiness_requires_support_beyond_nominal_end():
    complete = series(340)
    got = readiness(native={"upper": complete}, routed={"handoff": complete}, weather=joint_weather(),
                    weather_forcing={"temperature": complete}, operations={"american_release": complete})
    assert got["nominal_forecast_ready"] and got["elapsed_forecast_ready"] and got["joint_forecast_ready"]
    assert got["elapsed_requested_end"] == ISSUE + 340 * HOUR
    assert got["elapsed_support"]["native_forcing"]["upper"]["required_end"] == ISSUE + 340 * HOUR
    short = readiness(native={"upper": series()}, routed={"handoff": series()}, weather=joint_weather(),
                      weather_forcing={"temperature": series()}, operations={"american_release": series()})
    assert short["nominal_forecast_ready"] and not short["elapsed_forecast_ready"]
    assert not short["joint_forecast_ready"]


@pytest.mark.parametrize("available", [END, END + HOUR])
def test_expired_nominal_window_does_not_block_complete_elapsed_forecast(available):
    src = series(720, available=available)
    obs = [Value(ISSUE + h * HOUR, 15) for h in range(337)]
    got = readiness(native={"upper": src}, routed={"handoff": src},
                    observations={"upper": obs, "handoff": obs}, weather=joint_weather(),
                    weather_forcing={"temperature": src}, operations={"american_release": src})
    assert not got["nominal_forecast_ready"]
    assert got["nominal_reasons"] == [{"code": "available_after_horizon"}]
    assert got["elapsed_forecast_ready"] and got["joint_forecast_ready"]
    assert got["reasons"] == [] and got["status"] == "ready"
    assert got["elapsed_requested_end"] == available + 336 * HOUR
    assert not got["verification_ready"]
    assert got["outcomes"]["handoff"]["pairs"] == 0
    assert got["outcomes"]["handoff"]["expected_pairs"] == 336


def test_elapsed_support_requires_the_last_bracket_for_off_hour_availability():
    def run(hours):
        src = series(hours, available=ISSUE + 1)
        return readiness(native={"upper": src}, routed={"handoff": src}, weather=joint_weather(),
                         weather_forcing={"temperature": src}, operations={"american_release": src})
    short, complete = run(336), run(337)
    assert short["elapsed_requested_end"] == END + 1
    assert short["elapsed_required_grid_end"] == END + HOUR
    assert not short["joint_forecast_ready"] and complete["joint_forecast_ready"]


def test_nearest_observation_is_selected_before_availability_cutoff_like_scorer():
    available = ISSUE + HOUR - 10
    src = series(available=available)
    observations = [Value(available, 15), Value(ISSUE + HOUR + 20, 15)]
    observations += [Value(ISSUE + h * HOUR, 15) for h in range(2, 337)]
    actual = ensemble.matched_scores({"raw": src}, observations, END, [])
    got = readiness(native={"upper": src}, routed={"handoff": src}, observations={"upper": observations})
    assert actual["support"]["pairs"] == got["outcomes"]["upper"]["pairs"] == 335
    assert ISSUE + HOUR in got["outcomes"]["upper"]["ineligible_observation_targets"]


def test_native_and_shared_availability_cutoffs_remain_distinct():
    src = series(available=ISSUE)
    observations = [Value(ISSUE + h * HOUR, 15) for h in range(337)]
    got = readiness(native={"upper": src}, routed={"handoff": series()}, observations={"upper": observations})
    assert got["native_outcomes"]["upper"]["pairs"] == 336
    assert got["native_outcomes"]["upper"]["availability_cutoff"] == ISSUE
    assert got["outcomes"]["upper"]["pairs"] == 332
    assert got["outcomes"]["upper"]["availability_cutoff"] == ISSUE + 4 * HOUR


def test_weather_linkage_json_roundtrip_and_numeric_zero_remain_valid():
    supplied = joint_weather() | {"member_links": {0: 0, 1: "perturbed"}}
    normalized = ensemble.weather_manifest((0, 1), supplied)
    assert normalized["member_links"] == {"0": 0, "1": "perturbed"}
    assert ensemble.weather_manifest((0, 1), json.loads(json.dumps(normalized))) == normalized
    src = series(340)
    got = readiness(native={"upper": src}, routed={"handoff": src}, weather=json.loads(json.dumps(normalized)),
                    weather_forcing={"temperature": src}, operations={"american_release": src})
    assert got["joint_forecast_ready"]


@pytest.mark.parametrize("links", [
    {0: "a", "0": "b", 1: "c"}, {"00": "a", "1": "b"}, {"0": "a"},
    {"0": 0, "1": "0"}, {"0": None, "1": "a"}, {"0": False, "1": "a"},
])
def test_weather_linkage_rejects_alias_collisions_missing_or_invalid_ids(links):
    with pytest.raises(ValueError, match="member"):
        ensemble.weather_manifest((0, 1), joint_weather() | {"member_links": links})


def test_single_member_remains_inspectable_but_is_not_probabilistically_ready():
    src = ensemble.Series(ISSUE, ISSUE, (0,), {ISSUE + h * HOUR: (10,) for h in range(337)})
    weather = joint_weather() | {"member_links": {0: "only"}}
    got = readiness(native={"upper": src}, routed={"handoff": src}, weather=weather,
                    weather_forcing={"temperature": src}, operations={"american_release": src})
    assert got["native_forcing"]["upper"]["complete"]
    assert got["member_count"] == 1
    assert not got["nominal_forecast_ready"] and not got["joint_forecast_ready"]
    assert any(r["code"] == "insufficient_ensemble_members" for r in got["reasons"])


def test_native_and_routed_name_collision_cannot_hide_outcome_support():
    with pytest.raises(ValueError, match="overlap"):
        readiness(native={"gauge": series()}, routed={"gauge": series(264)})
