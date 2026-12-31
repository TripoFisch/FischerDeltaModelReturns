"""Calendar and outage gates for the published tidal field checks."""

import copy
import json
from contextlib import closing
from pathlib import Path

import pytest
from fdmr_runner import ledger, tidal_history
from fdmr_runner import tidal_scores as ts

ROOT = Path(__file__).resolve().parents[2]
D, H = ts.DAY, ts.HOUR


@pytest.fixture()
def archive(tmp_path):
    (tmp_path / "store").mkdir()
    with closing(ts.archive(tmp_path, "sample")) as conn:
        yield conn


def insert(db, issue, proof, fields, clock=None):
    db.execute(
        "INSERT INTO issues VALUES (?,?,?,?,?,?,?)",
        (
            str(issue),
            str(issue),
            issue,
            clock or issue,
            proof,
            "{}",
            json.dumps(fields),
        ),
    )


def ordinary(region, now):
    return {
        "generated": now,
        "region": region.name,
        "window_days": 30,
        "points": [{"name": "preserve"}],
        "columns": list(ledger.FORECAST_COLUMNS),
        "rows": [[0, "hindcast"]],
    }


def test_same_day_next_day_and_two_dates_without_recovered_or_unpublished(archive):
    region = ROOT / "regions/venice-lagoon"
    gauges = ts.gauges_for(region)
    site = gauges[0].site
    t = 10 * D + H
    archive.execute("INSERT INTO radar VALUES (?,?,?)", (site, t, 2.0))
    for lead, proof, value in [
        (50, "current", 9.0),
        (26, "receipt", 1.0),
        (12, "current", 3.3),
        (6, "receipt", 1.8),
        (4, "recovered", 4.0),
        (2, "other", 5.0),
        (1, "receipt", 2.25),
    ]:
        insert(archive, t - lead * H, proof, {site: [[t, value]]})
    insert(archive, t - 900, "current", {site: [[t, 8]]}, clock=t)
    report = ts.score(archive, None, region.name, t + D, gauges)
    matrix = ordinary(region, report["generated"])
    assert tidal_history.extend(matrix, report, region) == 3
    assert matrix["points"][0] == {"name": "preserve"} and matrix["rows"][0] == [
        0,
        "hindcast",
    ]
    assert matrix["points"][1]["role"] == "boundary"
    result = {
        r[4]: dict(zip(ledger.FORECAST_COLUMNS, r, strict=True))
        for r in matrix["rows"][1:]
    }
    assert {lead: row["bias"] for lead, row in result.items()} == {
        0: 25,
        1: -20,
        2: -100,
    }
    assert all(
        r["kind"] == "tidal"
        and r["n"] == 1
        and r["persistence_n"] == 0
        and r["skill_vs_persistence"] is None
        and r["source_rmse"] is None
        for r in result.values()
    )
    legacy = copy.deepcopy(report)
    legacy["stations"][0].pop("issued_days")
    old = ordinary(region, report["generated"])
    assert tidal_history.extend(old, legacy, region) == 1
    assert old["rows"][1] in matrix["rows"]
    with pytest.raises(ValueError):
        tidal_history.extend(matrix, report, region)
    station = report["stations"][0]
    corrupt = copy.deepcopy(station)
    for field, invalid in [
        ("role", "independent"),
        ("channel", "elsewhere"),
        ("issued_days", station["issued_days"] * 2),
    ]:
        report["stations"][0] = {**corrupt, field: invalid}
        out = ordinary(region, report["generated"])
        with pytest.raises(ValueError):
            tidal_history.extend(out, report, region)
        assert out == ordinary(region, report["generated"])


def test_catalogue_explains_outage_but_creates_no_score(archive):
    gauge = ts.Gauge("x", "I", "channel", "ioc", "independent", "change")
    now = 30 * D
    issued = now - 5 * D
    insert(
        archive, issued, "current", {"x": [[issued + H, 2.0], [issued + 2 * H, 2.1]]}
    )
    calls = []

    def stale(url, **kw):
        calls.append(url)
        assert "stationlist" in url
        row = {
            "Code": "x",
            "sensor": "rad",
            "UTCOffset": 0,
            "units": "M",
            "lasttime": "1970-01-06 10:00:00.000",
        }
        return [
            row,
            {**row, "lasttime": "1970-01-30 10:00:00", "sensor": "prs"},
            {**row, "lasttime": "1970-01-28 10:00:00+04:00"},
        ]

    ts.radar_updates(archive, [gauge], now, stale)
    ts.radar_updates(archive, [gauge], now + 1800, stale)
    assert len(calls) == 1
    summary = ts.score(archive, None, "sample", now, [gauge])["stations"][0]
    assert summary["provider_last"] == 5 * D + 10 * H
    assert summary["last_reading"] is None and not any(summary["scores"].values())
    assert (
        ts.score(archive, None, "sample", now + 2 * D, [gauge])["stations"][0][
            "provider_last"
        ]
        is None
    )


def test_delayed_reading_requires_match_and_retains_existing_observation(archive):
    gauge = ts.Gauge("x", "I", "channel", "ioc", "independent", "change")
    now = 30 * D
    issued = now - 5 * D
    insert(
        archive, issued, "current", {"x": [[issued + H, 2.0], [issued + 2 * H, 2.1]]}
    )
    archive.execute("INSERT INTO radar VALUES ('x',?,2)", (issued + H,))
    archive.execute("INSERT INTO radar VALUES ('x',?,2)", (now,))
    assert (
        ts.score(archive, None, "sample", now, [gauge])["stations"][0]["scores"][
            "short"
        ]
        is None
    )

    def delayed(url, **kw):
        assert "code=x" in url and "1970-01-26" in url
        return [
            {"stime": f"1970-01-26 0{hr}:00:00", "sensor": "rad", "slevel": 2.2}
            for hr in (1, 2, 3)
        ]

    ts.radar_updates(archive, [gauge], now, delayed)
    summary = ts.score(archive, None, "sample", now, [gauge])["stations"][0]
    assert summary["scores"]["short"]["n"] == 1
    assert summary["scores"]["short"]["rmse"] == 10
    assert ts.observations(archive, None, gauge, issued, issued + 3 * H) == {
        issued + H: 2,
        issued + 2 * H: 2.2,
    }


def test_nightly_writes_matched_rows_even_if_hindcast_unavailable(
    archive, tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from fdmr_runner import nightly

    region = ROOT / "regions/venice-lagoon"
    gauges = ts.gauges_for(region)
    site = gauges[0].site
    obs = 20_800 * D + H
    now = obs + D
    archive.execute("INSERT INTO radar VALUES (?,?,?)", (site, obs, 2.0))
    insert(archive, obs - 4 * H, "receipt", {site: [[obs, 2.1]]})
    report = ts.score(archive, None, region.name, now, gauges)
    val = tmp_path / "publish" / region.name / "validation"
    val.mkdir(parents=True)
    path = val / "tidal-forecasts.json"
    args = [str(region), str(tmp_path / "store" / "fdmr.sqlite"), str(tmp_path)]
    monkeypatch.setattr(nightly, "run", lambda *_: False)
    monkeypatch.setattr(nightly, "time", SimpleNamespace(time=lambda: now))
    path.write_text(json.dumps(report))
    assert nightly.main(args) == 1  # model subprocess intentionally skipped
    matrix = json.loads((val / "forecasts.json").read_bytes())
    assert len(matrix["rows"]) == 1
    row = dict(zip(matrix["columns"], matrix["rows"][0], strict=True))
    assert row["kind"] == "tidal" and row["rmse"] == 10 and row["lead_days"] == 1
    for bad in [{**report, "generated": now - D - 1}, {**report, "stations": [None]}]:
        path.write_text(json.dumps(bad))
        assert nightly.main(args) == 1
        restored = json.loads((val / "forecasts.json").read_bytes())
        assert not restored["rows"] and not restored["points"]
        assert "tidal_generated" not in restored


@pytest.mark.parametrize(
    "slug, independent, section, proxies",
    [
        ("columbia", 0, 4, 0),
        ("ny-harbor", 2, 0, 0),
        ("puget-sound", 3, 0, 0),
        ("rhine-meuse", 19, 10, 0),
        ("bosporus", 1, 0, 2),
    ],
)
def test_calendar_roles_distinguish_sections_and_proxies(slug, independent, section, proxies):
    region = ROOT / "regions" / slug
    gauges = ts.gauges_for(region)
    cell = {
        "day": D,
        "first_issue": 1,
        "last_issue": 1,
        "first_target": D + H,
        "last_target": D + H,
        "n": 1,
        "bias": 0,
        "rmse": 0,
    }
    report = {
        "schema": 1,
        "region": slug,
        "generated": 2 * D,
        "window_days": 30,
        "stations": [dict(vars(g), issued_days=[cell]) for g in gauges],
    }
    matrix = ordinary(region, report["generated"])
    assert tidal_history.extend(matrix, report, region) == len(gauges)
    points = matrix["points"][1:]
    roles = [p["role"] for p in points]
    assert roles.count("independent") == independent
    assert roles.count("section") == section
    assert roles.count("regional") == proxies
    for point, gauge in zip(points, gauges, strict=True):
        assert point.get("section") == gauge.section
        if point["role"] == "section":
            assert "no independent holdout" in point["name"]
            assert point["parameter"] == "water_level_cm"
