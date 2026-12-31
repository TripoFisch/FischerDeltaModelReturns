"""Check station fields without a model run or an observation download."""
import json
import sqlite3
from dataclasses import replace

import pytest

from fdmr_runner import tidal_scores as scores, tidal_stations as fields

ORIGIN = 1798692300
GAUGE = scores.Gauge("g", "Interior", "a", "noaa-tides", "independent",
                     qualifier="NAVD", section=1, datum="NAVD88")


def station(folder):
    (folder/"tidal").mkdir()
    entry = {"now": "2026-12-31T04:45Z"}
    out = {"times": [ORIGIN+i*900 for i in range(6)],
           "stations": {"g": [9., -.5, -.2, 0.1, float("nan"), .4]}}
    fields.write(folder, entry, [GAUGE], [{"id": "a"}], {"g": (0, 1)}, "NAVD88", out, ORIGIN)
    return entry


def test_section_delivery_clock_and_missing_samples(tmp_path):
    entry = station(tmp_path)
    assert scores.predictions(tmp_path, entry, [GAUGE], ORIGIN+1800) == {
        "g": [[ORIGIN+2700, 0.1], [ORIGIN+4500, 0.4]]}
    assert scores.predictions(tmp_path, {"now": entry["now"]}, [GAUGE], ORIGIN) == {}
    for g in (replace(GAUGE, datum="NAP"), replace(GAUGE, section=2), replace(GAUGE, channel="b")):
        with pytest.raises(ValueError):
            scores.predictions(tmp_path, entry, [g], ORIGIN)
    path = tmp_path/fields.FILE
    original = path.read_bytes()
    path.write_bytes(original+b" ")
    with pytest.raises(ValueError):
        scores.predictions(tmp_path, entry, [GAUGE], ORIGIN)
    path.unlink()
    with pytest.raises(ValueError):
        scores.predictions(tmp_path, entry, [GAUGE], ORIGIN)


def test_reject_duplicate_step_or_stale_origin(tmp_path):
    entry = station(tmp_path)
    bad = {"times": [ORIGIN+900, ORIGIN+900], "stations": {"g": [0., 1.]}}
    with pytest.raises(ValueError):
        fields.write(tmp_path, entry, [GAUGE], [{"id": "a"}], {"g": (0, 1)}, "NAVD88", bad, ORIGIN)
    with pytest.raises(ValueError):
        scores.predictions(tmp_path, dict(entry, now="2026-12-31T05:00Z"), [GAUGE], ORIGIN)


def test_only_matched_datum_and_observed_times(tmp_path):
    entry = station(tmp_path)
    delivered = ORIGIN+910
    candidates = dict(scores.predictions(tmp_path, entry, [GAUGE], delivered)["g"])
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE series(id,source,site,parameter,unit);
        CREATE TABLE obs(series_id,t,value,qualifier);
        INSERT INTO series VALUES(1,'noaa-tides','g','water_level','m');
    """)
    db.executemany("INSERT INTO obs VALUES(1,?,?,?)", [
        (ORIGIN+900, 1, "NAVD"), (ORIGIN+1800, 2, "MLLW"), (ORIGIN+2700, .25, "NAVD"),
        (ORIGIN+3600, 3, "NAVD"), (ORIGIN+4500, .5, "NAVD")])
    end = ORIGIN+3600
    obs = scores.observations(None, db, GAUGE, ORIGIN, end)
    db.close()
    assert list(scores.pairs(GAUGE, candidates, obs, delivered, ORIGIN, end)) == [
        (ORIGIN+2700, 10., 25.)]


def test_changed_token_cannot_backdate_station_forecast(tmp_path):
    path = tmp_path/"ledger.sqlite"
    db = scores.ledger.connect(path)
    with db:
        db.execute("INSERT INTO cycles VALUES(?, 'live', ?, ?)",
                   (ORIGIN, ORIGIN+50, json.dumps({"publication_token": "original"})))
        db.execute("INSERT INTO publication_receipts VALUES(?, 'live', ?)", (ORIGIN, ORIGIN+100))
    db.close()
    assert scores.receipt(path, {"publication_token": "different", "now": ORIGIN}) is None
    assert scores.receipt(path, {"publication_token": "original", "now": ORIGIN}) == ORIGIN+100


def test_section_requires_a_receipt_even_when_current(tmp_path):
    root = tmp_path / "publish" / "demo"
    folder = root / "early"
    folder.mkdir(parents=True)
    (root / "current").symlink_to(folder)
    entry = station(folder)
    (folder / "index.json").write_text(json.dumps({
        "publication_token": "untimed", "region": "demo", "cycle": "early",
        "now": entry["now"], "reaches": [dict(entry, id="tidal")]}))
    (tmp_path / "store").mkdir()
    db = scores.archive(tmp_path, "demo")
    try:
        assert not scores.capture(db, tmp_path, "demo", [GAUGE])
        assert db.execute("SELECT count(*) FROM issues").fetchone() == (0,)
    finally:
        db.close()


@pytest.mark.parametrize("proof", ["current", "recovered", "receipt"])
def test_regional_section_scores_require_original_publication(tmp_path, monkeypatch, proof):
    (tmp_path / "store").mkdir()
    db = scores.archive(tmp_path, "demo")
    t = ORIGIN + 900
    monkeypatch.setattr(scores, "observations", lambda *args: {t: 0.})
    try:
        with db:
            db.execute("INSERT INTO issues VALUES(?,?,?,?,?,?,?)", (
                "a", "release", ORIGIN, ORIGIN, proof, "{}", json.dumps({"g": [[t, .2]]})))
        result = scores.score(db, None, "demo", t + 900, [GAUGE])["stations"][0]["scores"]
        if proof == "receipt":
            assert result["short"]["rmse"] == pytest.approx(20.)
        else:
            assert all(row is None for row in result.values())
    finally:
        db.close()
