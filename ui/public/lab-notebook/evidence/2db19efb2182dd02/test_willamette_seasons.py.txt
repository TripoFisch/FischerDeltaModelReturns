"""Keep seasonal validation on disjoint, historically supportable inputs."""

from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/willamette_seasons_20261227"


@pytest.fixture
def seasons(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import season_cases
    import season_windows
    import season_guidance
    import season_score

    return season_cases, season_windows, season_guidance, season_score


def test_fixed_dates_and_control_cutoff(seasons):
    s, *_ = seasons
    record = s.read(HERE/"support.json")
    summary = s.analyze(record["gauge"], record["issued"])
    assert summary == record["support"]
    assert len(summary["rows"]) == 12 and summary["counts"] == [0, 0]
    assert not summary["supported"]
    t = s.ISSUES[0]
    values = {t-s.H: (8, t), t-2*s.H: (7, t+1), t-3*s.H: (6, t)}
    assert s.anchor(values, t, 2)["held"] == 6*s.FT3
    assert s.anchor(values, t, 6) is None


def test_nonoverlapping_forward_windows(seasons):
    s, w, *_ = seasons
    record = s.read(HERE/"windows.json")
    summary = w.schedule(s.read(HERE/"support.json"), record["issued"])
    assert summary == record["screen"]
    chosen = [r for r in summary["checked"] if not r["excluded"]]
    assert summary["supported"] and summary["counts"] == [5, 5]
    assert len(chosen) == 10 and sum(sum(s["per_day"]) for s in chosen) == 540
    for row in chosen:
        assert min(row["per_day"]) >= 2 and row["per_day"][-1] >= 3
        assert sum(row["per_day"]) >= 51 and row["covered"]
        assert all(v["modified"] <= row["origin"] for v in row["anchors"].values())
    assert all(b["origin"]-a["origin"] >= 14*w.DAY for a, b in zip(chosen, chosen[1:]))
    assert chosen[-1]["origin"]+14*w.DAY < s.instant("2026-12-01T00:00Z")


def test_archived_ranges_and_age(seasons):
    s, _, guides, f = seasons
    members = s.read(HERE/"members.json")
    plan = guides.assemble()
    assert len(members) == len(set(guides.requests_for(plan))) == 760
    assert sum(v["receipt"]["flow"]["start"] == 680000 for v in members.values()) == 380
    for slot in plan["timing"]:
        _, delivery = f.ensemble(members, slot)
        assert delivery["eligible"] and delivery["min_age"] >= 6
    first = plan["timing"][0]
    key, _ = f.source(*next(guides.requests_for(plan)))
    del members[key]
    assert f.ensemble(members, first)[0] is None


def test_matching_targets_no_assumed_public_forecast(seasons):
    s, _, _, f = seasons
    result = f.study(s.read(HERE/"members.json"))
    assert result == s.read(HERE/"results.json")
    assert not result["passed"]
    for run in result["runs"].values():
        assert run["scores"]["14"]["n"] == 38
        assert run["scores"]["14"]["held"]["rmse"] < run["scores"]["14"]["extended"]["rmse"]
        assert len(run["decision"]["improved"]) == 4
        for d in range(1, 15):
            scores = run["scores"][str(d)]
            assert scores["n"] == scores["unique"] and "model" not in scores
            if d <= 8:
                assert scores["trial"] == scores["extended"]
