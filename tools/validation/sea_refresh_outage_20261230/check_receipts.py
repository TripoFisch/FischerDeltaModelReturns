"""Independent accounting checks against both synthetic receipt tables."""

import csv
import itertools
import json
from collections import Counter
from pathlib import Path

import pytest
from outage_series import summary, verify
from renewal_cases import CASES, issue_hours
from renewal_policy import POLICIES

ROOT = Path(__file__).resolve().parent
TEXT = {
    "case",
    "policy",
    "state",
    "wanted",
    "requests",
    "failed",
    "malformed",
    "priority",
}


@pytest.fixture(scope="module")
def receipts():
    data = json.loads((ROOT / "results.json").read_bytes())
    assert data["inputs"] == verify()
    rows = {(case, method): [] for case in CASES for method in POLICIES}
    with (ROOT / "attempts.csv").open(encoding="utf-8", newline="") as handle:
        for raw in csv.DictReader(handle):
            item = {k: (v if k in TEXT else int(v)) for k, v in raw.items()}
            rows[(item["case"], item["policy"])].append(item)
    for (case, method), records in rows.items():
        assert summary(records) == data["cases"][case][method]
    return rows


def test_response_and_storage_accounting(receipts):
    for (case, _), records in receipts.items():
        assert [r["hour"] for r in records] == issue_hours(case)[: len(records)]
        assert records[0]["state"] == "published"
        assert records[-1]["state"] == "published"
        for r in records:
            assert Counter(r["requests"]) <= Counter(r["wanted"])
            assert r["files"] == r["entries"] >= r["rejected"]
            assert r["responses"] == len(r["requests"]) - len(r["failed"])
            assert r["good"] == r["responses"] - len(r["malformed"])
            if r["state"] == "published":
                assert 0 <= r["hour"] - r["public_issue"] < 10
                assert r["end"] == r["public_end"]
                start = 24 * (r["hour"] // 24 - int(case == "history"))
                assert r["coverage_count"] == r["end"] - start + 1
            else:
                assert r["public_issue"] == 0 and r["public_end"] == 24


def test_healthy_no_duplicate_requests(receipts):
    control = receipts[("ordinary", "control")]
    assert [r["hour"] for r in control if r["state"] == "published"] == [
        0,
        10,
        20,
        30,
        40,
        50,
    ]
    assert all(r["requests"] == ("CSTL" if r["hour"] != 1 else "") for r in control)
    for label in POLICIES:
        for expected, actual in zip(
            control, receipts[("ordinary", label)], strict=True
        ):
            assert actual == dict(expected, policy=label)


def test_disconnected_unchanged_start_and_late_extension(receipts):
    for case in CASES:
        first = receipts[(case, "control")][0]
        for label in POLICIES:
            records = receipts[(case, label)]
            assert records[0] == dict(first, policy=label)
            if case in ("ordinary", "budget", "different_failure"):
                continue
            recovery = 40 if case == "late_extension" else 50
            assert records[-1]["hour"] == recovery
            assert records[-1]["public_end"] == 96
            assert all(r["state"] != "published" for r in records[1:-1])
            assert all(r["rejected"] <= 1 for r in records[1:-1])
            if case in ("velocity", "history"):
                assert next(r for r in records if r["hour"] == 13)["failed"] == "C"
            if case == "late_extension":
                assert {r["end"] for r in records} == {24, 48, 72, 96}


def test_unrecorded_failure_does_not_enable_priority(receipts):
    for label in POLICIES:
        actual = receipts[("transport_only", label)]
        control = receipts[("transport_only", "control")]
        assert all(not r["priority"] for r in actual)
        assert [dict(r, policy=label) for r in control] == actual


def test_one_call_budget_and_independent_outage(receipts):
    for label in POLICIES:
        row = next(r for r in receipts[("budget", label)] if r["hour"] == 25)
        assert len(row["requests"]) == 1
        for r in receipts[("different_failure", label)]:
            if 25 <= r["hour"] < 37 and "L" in r["requests"]:
                assert r["failed"] == "L" and r["state"] != "published"


def test_control_and_probes_have_exact_prior_support(receipts):
    for (case, label), records in receipts.items():
        if label == "control":
            continue
        for previous, row in itertools.pairwise(records):
            if row["priority"]:
                assert previous["rejected"] > 0
                if row["requests"]:
                    assert row["requests"][0] == row["priority"][0].upper()
            if row["screen_rejected"]:
                assert label == "probe"
                assert len(row["requests"]) == 1 and row["malformed"] == row["requests"]
            if row["screen_reused"]:
                assert label == "probe" and row["requests"][0] not in row["failed"]


def test_starvation_guard_replays_exactly():
    from starvation_guard import additional_guard

    saved = json.loads((ROOT / "guard.json").read_bytes())
    assert additional_guard() == saved
    for label, case in saved["cases"].items():
        assert case["summary"]["held"] >= 15
        by_hour = {r["hour"]: r for r in case["attempts"]}
        assert "S" in by_hour[20]["failed"]
        if label != "control":
            assert by_hour[20]["requests"] == "S"
            assert by_hour[25]["failed"] == "L"
