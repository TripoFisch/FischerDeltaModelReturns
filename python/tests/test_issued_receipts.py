"""Replay the first qualifying issues. A later publication cannot replace a miss."""
import copy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/issued_water_20261227"


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import review_issues

    return review_issues, review_issues.read(HERE / "receipts.json")


def test_scheduled_snapshots(audit):
    runner, records = audit
    report = runner.audit(records)
    assert report == runner.read(HERE / "summary.json")
    assert report["passed"] and len(report["issues"]) == 9 and len(report["reports"]) == 8
    assert report["counts"] == dict(positive=45, protected=60, closed=21, missing=18)
    assert report["water"]["bosporus"]["runoff"]["before"]["exact_zeros"] == 192
    assert report["water"]["bosporus"]["runoff"]["low"] > 3
    assert not runner.audit(records[:-1])["passed"]


def test_no_relabel_or_replacement(audit):
    runner, records = audit
    altered = copy.deepcopy(records)
    altered[0]["regions"]["sf-bay-delta"]["new"] = True
    with pytest.raises(AssertionError):
        runner.first_valid(altered)
    altered = copy.deepcopy(records)
    altered[-1]["regions"]["bosporus"] = altered[0]["regions"]["bosporus"]
    with pytest.raises(AssertionError):
        runner.first_valid(altered)


def test_failures_are_visible(audit):
    runner, records = audit
    station = records[0]["regions"]["bosporus"]
    station["runoff"]["valid"] -= 1
    station["habitat"]["mismatches"].append(["synthetic"])
    station["salt"]["high"] = .03
    errors = runner.audit(records)["errors"]
    assert set(errors) == {"Golden Horn flow", "bosporus salt", "bosporus habitat states"}
