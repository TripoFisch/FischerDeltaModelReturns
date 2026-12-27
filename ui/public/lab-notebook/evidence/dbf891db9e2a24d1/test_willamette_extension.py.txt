"""Guard the two tributary cutoffs, reach identity and historical controls."""

from copy import deepcopy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/willamette_extension_20261227"


@pytest.fixture
def tools(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import upper_reaches
    import extend_flow
    import river_files

    return upper_reaches, extend_flow, river_files


def test_salem_river_links(tools):
    reaches, *_ = tools
    data = reaches.read(HERE / "sources.json")
    assert not data["networks"]["23791093"]["name"]
    assert data["branches"] == reaches.path_check(data["networks"])
    assert len(data["branches"]) == 3
    assert not data["stations"]["NEBO3"]["usgsId"]
    assert set(reaches.LINKS) == {"SLMO3", "MCMO3"}
    bad = deepcopy(data["networks"])
    bad["23791071"]["name"] = "South Yamhill River"
    with pytest.raises(AssertionError):
        reaches.path_check(bad)
    bad = deepcopy(data["networks"])
    bad["23791091"]["route"]["downstream"][0]["reachId"] = "0"
    with pytest.raises(ValueError):
        reaches.path_check(bad)


def test_extension_calendar_and_archive_sample(tools):
    reaches, _, files = tools
    data = reaches.read(HERE / "sources.json")
    assert data["comparisons"] == reaches.agreement(data)
    assert len(data["comparisons"]) == 30
    assert all(c["passed"] for c in data["comparisons"])
    assert data["timing"] == reaches.plan()
    assert len(set(files.requests_for(data))) == 796
    for slot in data["timing"]:
        assert 18*reaches.H <= slot["origin"]-slot["cycle"] < 24*reaches.H
        assert slot["start"] < slot["end"] <= slot["cycle"]+720*reaches.H


def test_no_step_or_lookahead_at_bulletin_edge(tools):
    r, f, _ = tools
    step = r.STEP
    curve = [(0, 1.), (step, 2.)]
    q = f.travel.KCFS
    assert f.upstream(curve, None, step//2) == pytest.approx(1.5*q)
    assert f.upstream(curve, None, step) == pytest.approx(2*q)
    series = {step: 100., 2*step: 120., 3*step: 0.}
    assert f.upstream(curve, series, step+step//2) == pytest.approx(2*q+10.)
    assert f.upstream(curve, series, 2*step) == pytest.approx(2*q+20.)
    assert f.upstream(curve, series, 3*step) == 0.


def test_missing_or_late_extension_stays_on_original(tools):
    r, f, files = tools
    members = r.read(HERE / "members.json")
    info = r.read(HERE / "sources.json")
    slot = info["timing"][0]
    task = next(files.requests_for(info))
    name, _ = r.source(*task)
    for part in ("flow", "header"):
        members[name]["receipt"][part]["modified"] = slot["origin"]-6*r.H+1
    assert f.ensemble(members, slot)[1]["reason"] == "late file"
    del members[name]
    series, reason = f.ensemble(members, slot)
    assert series is None and reason["reason"] == "missing member"
    drivers = r.read(r.RIVER / "drivers.json")
    start = r.read(r.RIVER / "newberg.json")["starts"][0]
    for lag in (1, 6):
        _, rows = f.predictions(drivers, start, lag, slot, series)
        assert all(s[-1]["trial"] == s[-1]["extended"] for s in rows)


def test_willamette_scores_and_earlier_issues(tools):
    r, f, _ = tools
    scores = f.study(r.read(HERE / "members.json"))
    assert scores == r.read(HERE / "extension.json")
    for run in scores["runs"].values():
        assert len(run["starts"]) == 10
        for d in range(1, 15):
            g = run["scores"][str(d)]
            if not g["after_edge"]:
                assert g["trial"] == g["extended"]
        assert sum(run["scores"][k]["n"] for k in f.BANDS) == 951
        assert run["scores"]["14"]["n"] == 40
