import pytest
from coverage_replay import study
from proposal import source
from sea_cycle_fixture import DELAY, GENERIC, MISSING


@pytest.fixture(scope="module")
def report():
    return study()


def test_unavailable_without_an_attempt(report):
    before = report["before"]
    for key in ("no_tool", "no_tool_full", "no_tool_nightly", "budget_elapsed"):
        row = before[key]
        assert row["status"] == "ok" and not row["message"]
        assert not any(key == "sea" for key, _ in row["steps"])
        assert row["runner_status"] == 0
        assert report["after"][key]["problems"] == [{"step": "linked reach sea"}]


def test_interrupted_and_partial(report):
    before = report["before"]
    assert before["interrupted"]["message"] == MISSING
    assert report["after"]["interrupted"] == before["interrupted"]
    assert before["interrupted"]["runner_status"] == 1
    assert before["interrupted"]["problems"] == [{"step": "sea"}]
    assert before["partial_zero_exit"]["status"] == "ok"
    assert not before["partial_zero_exit"]["message"]
    assert report["after"]["partial_zero_exit"]["steps"] == [
        ["fetch", True],
        ["sea", True],
    ]
    assert before["partial_directory"]["unsafe_problem"]
    assert before["partial_directory"]["message"] == GENERIC
    assert report["after"]["partial_directory"]["problems"] == [
        {"step": "linked reach sea"}
    ]


def test_no_invented_provider_failure_or_silent_public_gap(report):
    for key in report["configured_missing_standard_key"]:
        item = report["after"][key]
        assert item["message"] == MISSING and item["status"] == "degraded"
        assert not any(r["id"] == "sea" for r in item["reaches"])
        assert not item["unsafe_problem"]
    assert report["before"]["no_tool_and_fetch"]["message"] == GENERIC
    assert report["after"]["no_tool_and_fetch"]["problems"] == [
        {"step": "fetch"},
        {"step": "linked reach sea"},
    ]


def test_healthy_and_deliberate_skips(report):
    for key in (
        "river",
        "river_extra_file",
        "no_file",
        "noaa_unconfigured",
        "first_success",
        "fresh_held",
        "aged_held",
        "refresh",
    ):
        assert key not in report["changed"]
        item = report["after"][key]
        assert item["status"] == "ok" and item["message"] == ""
    assert report["after"]["fresh_held"]["steps"] == [["fetch", True]]
    assert report["after"]["first_success"]["steps"] == [["fetch", True], ["sea", True]]
    assert "fetch_only" not in report["changed"]
    assert report["after"]["fetch_only"]["message"] == GENERIC


def test_stale_report_keeps_its_time(report):
    for key in ("stale", "stale_interrupted"):
        assert key not in report["changed"]
        assert report["after"][key]["message"] == DELAY.format(
            time="2024-12-31 00:00 UTC"
        )


def test_preserve_every_freshwater_field_and_step(report):
    assert (
        len(
            {
                row["river"]
                for side in ("before", "after")
                for row in report[side].values()
            }
        )
        == 1
    )
    assert not any(row["unsafe_problem"] for row in report["after"].values())
    for label, row in report["before"].items():
        new = report["after"][label]
        assert row["steps"] == new["steps"]
        assert row["runner_status"] == new["runner_status"]
        assert row["reaches"] == new["reaches"]


def test_novel_key_visible_as_generic_warning(report):
    row = report["after"]["custom_key"]
    assert row["problems"] == [{"step": "linked reach shelf"}]
    assert row["message"] == GENERIC


def test_proposal_refuses_unknown_source():
    with pytest.raises(RuntimeError):
        source("different implementation")
