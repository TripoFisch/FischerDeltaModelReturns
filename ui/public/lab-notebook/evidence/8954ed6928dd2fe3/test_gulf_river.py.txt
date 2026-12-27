"""Preserve the distinction between stage, valid river forecasts and hindsight."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "tools/validation/gulf_river_20261227"


@pytest.fixture
def gulf(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    import gulf_products
    import gulf_versions
    import gulf_members
    import gulf_daily

    return gulf_products, gulf_versions, gulf_members, gulf_daily


def test_stage_only_bulletins_do_not_supply_flow(gulf):
    prod, *_ = gulf
    saved = prod.read(ROOT / "bulletins.json")
    assert saved["within_km"]["07381590"] == []
    assert sum(row["forecast"]["stage_valid"] for row in saved["sites"].values()) == 224
    assert not any(row["accepted"] for row in saved["sites"].values())
    stamp = "2026-12-27T06:00:00Z"
    source = dict(issuedTime=stamp, wfo="A", primaryName="Stage", primaryUnits="ft",
                  secondaryName="Flow", secondaryUnits="kcfs",
                  data=[dict(generatedTime=stamp, validTime="2026-12-28T06:00:00Z", primary=21, secondary=-999)])
    row = prod.stageflow(source, {"wfo": {"abbreviation": "A"}}, prod.instant(stamp))
    assert (row["sentinel"], row["stage_valid"], row["valid_future_flow"]) == (1, 1, 0)


def test_reach_ensemble_and_archive_agree(gulf):
    prod, _, member, _ = gulf
    feeds = prod.read(ROOT / "nwm.json")
    record = prod.read(ROOT / "archive.json")
    for reach in feeds["reaches"].values():
        r = reach["products"]["long_range"]["mean"]
        assert r["reference"] == member.CURRENT
        assert r["last"] - r["reference"] == 720*prod.H
        assert r["step_hours"] == [6] and r["future"] == 119
    table = member.compare(record, feeds)
    assert table == record["comparison"]
    assert table["passed"] and len(table["rows"]) == 60
    assert sum(r["future_at_source"] for r in record["samples"].values()) == 12
    assert prod.FT3 == pytest.approx(0.028316846592)


def test_date_revisions_cannot_enter_control(gulf):
    prod, gauge, _, daily = gulf
    issue = gauge.STARTS[0]
    t = issue - 2*prod.H
    v = {t: (300, issue+1), t-prod.H: (10, issue),
         t-prod.H-gauge.DAY: (50, issue), issue+gauge.DAY: (1000, issue+gauge.DAY)}
    assert gauge.earlier(v, issue, 2)["age"] == 3
    assert not gauge.earlier(v, issue, 6)["ready"]
    day, held, capped = next(daily.forecast(v, issue, 2))
    assert day == 1 and held == pytest.approx(10*prod.FT3)
    assert capped == pytest.approx(.5*held)
    v[t-prod.H-gauge.DAY] = (50, issue+1)
    assert not gauge.earlier(v, issue, 2)["ready"]


def test_gulf_coverage_limits(gulf):
    prod, gauge, _, _ = gulf
    archive = prod.read(ROOT / "discharge.json")
    audit = gauge.assess(archive["observations"])
    assert audit == archive["audit"]
    assert {k: len(v["eligible"]) for k, v in audit["summary"].items()} == {
        "07374000": 6, "07381490": 3, "07374525": 7, "Baton Rouge to Belle Chasse": 5}
    assert {k for k, v in audit["summary"].items() if v["passed"]} == {"07374000", "07374525"}


def test_gulf_late_member_invalidates_entire_start(gulf):
    prod, gauge, member, daily = gulf
    records = prod.read(ROOT / "members.json")
    assert len(records) == 448
    issue = gauge.STARTS[0]
    key, _ = member.source(issue, 4, 24)
    ref = records[key]["receipt"]
    reach = daily.LINKS["07374525"]
    for seconds, expected in [(0, True), (1, False)]:
        for field in ("header", "flow"):
            ref[field]["modified"] = issue + 23*prod.H + seconds
        assert (daily.guidance(records, issue, reach) is not None) == expected
    del records[key]
    assert daily.guidance(records, issue, reach) is None


def test_daily_river_replay_and_overlapping_targets(gulf):
    prod, _, _, daily = gulf
    report = daily.evaluate(prod.read(ROOT / "members.json"))
    assert report == prod.read(ROOT / "matched.json")
    for site, case in report.items():
        assert case["sufficient"] and not case["passed"] and not case["excluded"]
        for lag in ("2", "6"):
            data = case["delays"][lag]["scores"]
            assert data["all"]["n"] == 14 * len(case["eligible"])
            assert data["all"]["unique"] == (80 if site == "07374000" else 98)
            assert data["8-14"]["nwm"]["rmse"] < data["8-14"]["trial"]["rmse"]
            assert data["8-14"]["nwm"]["rmse"] < data["8-14"]["held"]["rmse"]
        for lead in range(1, 15):
            a, b = [case["delays"][lag]["scores"][str(lead)] for lag in ("2", "6")]
            assert a["nwm"] == b["nwm"] and a["n"] == b["n"] == len(case["eligible"])
