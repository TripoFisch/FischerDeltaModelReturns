"""River controls and their publication clocks, verified with no external calls."""

import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/green_passaic_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import intake_rivers
    import river_trial
    import later

    return intake_rivers, river_trial, later


def test_recompute_from_published_pairs(study):
    intake, earlier, later = study
    original = earlier.evaluate()
    new = later.evaluate()
    assert original == json.loads((HERE / "results.json").read_bytes())
    assert new == json.loads((HERE / "later-results.json").read_bytes())
    assert not original["passaic_pass"] and not original["green_pass"]
    assert not new["aligned"]["passed"] and not new["issued"]["passed"]
    assert sum(v["1"]["replay"]["all"]["n"] for v in original["sites"].values()) == 959
    for lid, cases in original["sites"].items():
        for case in cases.values():
            assert case["exact"] == 0
            assert case["native"]["all"]["n"] == (37 if lid == "AUBW1" else 9)
            assert all(r["support"] for r in case["split"])
    for tests in new["issued"]["stations"].values():
        for age, data in tests.items():
            assert not data["continuation_guard"]
            assert all(x["support"] and x["improved"] and x["guards"] for x in data["splits"])
            metrics = data["combined"]
            assert metrics["all"]["n"] == 740
            assert metrics["unavailable"]["n"] == (148 if age == "1" else 0)
            assert metrics["all"]["n"] == sum(
                metrics[key]["n"] for key in ["through", "later", "unavailable"]
            )
            assert metrics["later"]["n"] == metrics["transition"]["n"] + metrics["restored"]["n"]
            assert metrics["restored"]["trial"] == metrics["restored"]["model"]
    for tests in new["aligned"]["stations"].values():
        record = tests["6"]
        assert len(record["starts"]) == 10
        assert all(6 * intake.H <= r["origin"] - r["driver_issue"] <= 36 * intake.H for r in record["starts"])
        assert [r["n"] for r in record["combined"]["daily"]] == [40, 40, 40] + [0] * 11
        all_hours = record["combined"]["all"]
        assert all_hours["n"] == 120
        assert all_hours["official"]["rmse"] < all_hours["trial"]["rmse"] < all_hours["held"]["rmse"]


def test_explicit_discharge_units_and_roles(study):
    a, first, _ = study
    assert a.column("Stage", "ft", "Flow", "kcfs") == "secondary"
    assert a.column("River Discharge", "kcfs", "Stage", "ft") == "primary"
    for case in [
        ("Stage", "ft", "Flow", "cfs"),
        ("Flow", "kcfs", "Flow", "kcfs"),
        ("Stage", "ft", "Stage", "m"),
    ]:
        with pytest.raises(ValueError):
            a.column(*case)
    sites = first.read(HERE / "inventory.json")["sites"]
    assert sites["CAMN4"]["input_candidate"]
    assert not sites["GPUW1"]["input_candidate"]
    assert not sites["HAHW1"]["input_candidate"] and sites["HAHW1"]["usgs"] != sites["GPUW1"]["usgs"]
    assert all(sites[k]["role"] == "target" and k != src for k, (src, _) in first.INPUTS.items())


def test_original_issue_gaps_and_forecast_end(study):
    a, first, later = study
    t = 12 * a.DAY
    pts = [[t + a.STEP * i, 1 + i / 5] for i in range(13)]
    good = t - 2 * a.H
    bad = t - a.H
    data = {good: pts, bad: pts[:3] + pts[4:]}
    assert not a.recent(data, t, 1)["valid"]
    assert a.recent(data, t, 2)["issued"] == good
    assert a.recent(data, t, 6) is None
    assert not a.valid(pts + pts[-1:], good)
    assert not a.valid(pts, t)
    assert first.sample(pts, t - a.H) is None
    assert first.sample(pts, pts[-1][0] + 1) is None
    assert first.sample(pts, t + 3 * a.H) == pytest.approx(1.1 * first.KCFS)
    assert first.trial(dict(origin=t, held=10.0), pts, 5 * a.H, t) == 10.0
    assert first.trial(dict(origin=t, held=10.0), [], 5 * a.H, t + 3 * a.DAY) == 10.0
    assert later.blend(44, 22, 0) == 44
    assert later.blend(44, 22, 6) == 33
    assert later.blend(44, 22, 12) == later.blend(44, 22, 200) == 22
    rows = [dict(issued=good, kcfs=pts, valid=True), dict(issued=bad, kcfs=pts, valid=False)]
    assert later.latest(rows, t, 1, 24) == (None, [])
    assert later.latest(rows, t, 2, 24) == (good, pts)


def test_official_replay_uses_only_forecasts_available_earlier(study):
    a, f, later = study
    paired = f.read(HERE / "later-pairs.json")
    archive = f.read(HERE / "later-inputs.json")["issues"]
    for lid, record in paired.items():
        assert record["site"] == a.SITES[lid][0]
        for row in record["aligned"]:
            issue = row["official_issue"]
            assert row["written"] <= row["recorded"] <= row["published"] <= issue
            assert 0 < issue - row["measured"] <= 12 * a.H
            driver, curve = later.latest(archive["CAMN4"], issue, 6, 36)
            assert driver <= issue - 6 * a.H and curve[0][0] <= issue
            (direct,) = [x for x in archive[lid] if x["issued"] == issue]
            assert [t for t, _ in row["pairs"]] == [t for t, _ in direct["kcfs"]]
            assert all(issue < t <= issue + 72 * a.H and t % a.H == 0 for t, _ in row["pairs"])
