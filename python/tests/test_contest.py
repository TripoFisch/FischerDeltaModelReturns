import importlib
import json
import math
import sqlite3
import subprocess
import sys
from shutil import copyfile

import pytest

from fdmr_runner import ledger
from fdmr_store import Store, Value

HOUR = 3600
DAY = 24 * HOUR
ISSUE = 20_800 * DAY


@pytest.fixture
def history(tmp_path):
    ledger_path, store_path = tmp_path / "ledger.sqlite", tmp_path / "store.sqlite"
    db, store = ledger.connect(ledger_path), Store(store_path)
    db.execute(
        "INSERT INTO points VALUES (1, 'test-reach', 'gauges', 'G', 'discharge', 'flow', 4, 'Test gauge', NULL)"
    )
    yield db, store, ledger_path, store_path
    db.close()
    store.close()


def issue(db, cycle=ISSUE, kind="live", recorded=None, code="abc", region="r", calibration="c", reach_kind="river-routing"):
    made = {
        "model_version": {"code": code, "region": region, "calibration": calibration},
        "reaches": [{"id": "test-reach", "kind": reach_kind, "source_fields": {"flow": "raw_flow"}}],
    }
    db.execute(
        "INSERT INTO cycles VALUES (?, ?, ?, ?)",
        (cycle, kind, cycle if recorded is None else recorded, json.dumps(made)),
    )
    db.execute("INSERT INTO publication_receipts VALUES (?,?,?)",
               (cycle, kind, cycle if recorded is None else recorded))


def predict(db, rows, cycle=ISSUE, kind="live", point=1):
    db.executemany(
        "INSERT INTO predictions VALUES (?, ?, ?, ?, ?, ?)",
        [(cycle, kind, point, target, model, source) for target, model, source in rows],
    )


def observe(store, rows, parameter="discharge", unit="m3/s"):
    store.put_values("gauges", "G", parameter, unit, [Value(t, v) for t, v in rows])


def report(history, now=ISSUE + 16 * DAY):
    db, _, ledger_path, store_path = history
    db.commit()
    assert importlib.util.find_spec("fdmr_runner.contest"), "matched contest runner is unavailable"
    return importlib.import_module("fdmr_runner.contest").build(ledger_path, store_path, now)


def test_source_and_persistence_use_only_the_shared_observations(history):
    db, store, *_ = history
    issue(db)
    predict(db, [
        (ISSUE + HOUR, 14, 18),
        (ISSUE + 2 * HOUR, 30, None),
        (ISSUE + 3 * HOUR, 40, 50),  # observation missing
    ])
    observe(store, [(ISSUE, 10), (ISSUE + HOUR, 12), (ISSUE + 2 * HOUR, 20)])

    out = report(history)
    [group] = out["groups"]
    assert group["classification"] == "prospective"
    assert group["model"] == pytest.approx({"bias": 6, "rmse": math.sqrt(52), "mae": 6})
    source = group["comparisons"]["source"]
    assert source["support"]["pairs"] == 1
    assert source["model"] == {"rmse": 2, "mae": 2, "bias": 2}
    assert source["source"] == {"rmse": 6, "mae": 6, "bias": 6}
    assert group["comparisons"]["persistence"]["support"]["pairs"] == 2
    joint = group["comparisons"]["source_and_persistence"]
    assert joint["support"]["pairs"] == 1
    assert joint["persistence"] == {"rmse": 2, "mae": 2, "bias": -2}
    assert out["exclusions"]["missing_observation"] == 1
    assert out["horizon_readiness"][0]["days"][0]["pairs"] == 2
    assert out["horizon_readiness"][0]["days"][13]["pairs"] == 0
    assert out["horizon_readiness"][0]["pairs_at_least_336_elapsed_hours"] == 0


def test_readiness_uses_elapsed_publication_time_not_nominal_horizon(history):
    db, store, *_ = history
    issue(db, recorded=ISSUE + 3 * HOUR)
    targets = [ISSUE + 14 * DAY, ISSUE + 14 * DAY + 3 * HOUR]
    predict(db, [(t, 4, 5) for t in targets])
    observe(store, [(ISSUE, 1), *((t, 3) for t in targets)])
    readiness = report(history)["horizon_readiness"][0]
    assert readiness["maximum_elapsed_hours"] == 336
    assert readiness["pairs_at_least_336_elapsed_hours"] == 1
    assert readiness["days"][13]["pairs"] == 2
    assert readiness["days"][13]["issue_days"] == 1


def test_recorded_but_unpublished_prediction_is_not_prospective(history):
    db, store, *_ = history
    issue(db)
    db.execute("DELETE FROM publication_receipts")
    predict(db, [(ISSUE + HOUR, 12, 13)])
    observe(store, [(ISSUE + HOUR, 11)])
    [group] = report(history)["groups"]
    assert group["classification"] == "publication_unverified"
    assert group["support"]["elapsed_lead_hours"] is None


def test_publication_after_recording_controls_prospective_cutoff(history):
    db, store, *_ = history
    issue(db)
    db.execute("UPDATE publication_receipts SET published=?", (ISSUE + 2 * HOUR,))
    predict(db, [(ISSUE + HOUR, 12, 13)])
    observe(store, [(ISSUE + HOUR, 11)])
    assert report(history)["groups"][0]["classification"] == "retrospective_live"


def test_held_source_and_interpolation_beyond_native_hour_are_not_raw_model(history):
    db, store, *_ = history
    issue(db, reach_kind="2d-field")
    made = json.loads(db.execute("SELECT made FROM cycles").fetchone()[0])
    made["reaches"][0]["extension_from"] = ISSUE + 3 * HOUR
    db.execute("UPDATE cycles SET made=?", (json.dumps(made),))
    predict(db, [(ISSUE + 2 * HOUR, 12, 13), (ISSUE + 2 * HOUR + 900, 12, 13),
                 (ISSUE + 3 * HOUR, 12, 13)])
    observe(store, [(ISSUE, 10), (ISSUE + 2 * HOUR, 11), (ISSUE + 2 * HOUR + 900, 11),
                    (ISSUE + 3 * HOUR, 11)])
    [group] = report(history)["groups"]
    assert group["comparisons"]["source"]["support"]["pairs"] == 1
    assert group["comparisons"]["persistence"]["support"]["pairs"] == 3


def test_delayed_publication_checks_target_and_nearest_observation(history):
    db, store, *_ = history
    recorded = ISSUE + 2 * HOUR + 900
    issue(db, recorded=recorded)
    issue(db, kind="hindcast", recorded=ISSUE + DAY)
    predict(db, [
        (ISSUE + 2 * HOUR, 40, None),  # target before receipt
        (recorded + 150, 30, None),  # closest observation exactly at receipt
        (ISSUE + 3 * HOUR, 12, None),
        (ISSUE + 4 * HOUR, 5, None),  # nearest observation after evaluation cutoff
    ])
    predict(db, [(ISSUE + 3 * HOUR, 14, None)], kind="hindcast")
    observe(store, [
        (ISSUE, 10), (ISSUE + 2 * HOUR, 20), (recorded, 25),
        (ISSUE + 2 * HOUR + 1300, 29), (ISSUE + 3 * HOUR, 11),
        (ISSUE + 4 * HOUR + 60, 5),
    ])
    out = report(history, now=ISSUE + 4 * HOUR)
    groups = {g["classification"]: g for g in out["groups"]}
    assert groups["prospective"]["support"]["pairs"] == 1
    assert groups["prospective"]["model"]["bias"] == 1
    assert groups["prospective"]["support"]["elapsed_lead_hours"] == [0.75, 0.75]
    assert groups["prospective"]["comparisons"]["source"]["status"] == "no_source"
    assert groups["retrospective_live"]["support"]["pairs"] == 2
    assert set(groups) == {"prospective", "retrospective_live"}
    assert out["exclusions"]["recorded_after_cutoff"] == 1
    assert out["exclusions"]["missing_observation"] == 1
    assert out["prospective_exclusions"]["target_at_or_before_recording"] == 1
    assert out["prospective_exclusions"]["observation_at_or_before_recording"] == 1
    assert {g["classification"] for g in report(history)["groups"]} == {
        "prospective", "retrospective_live", "retrospective_hindcast",
    }


def test_versions_and_exact_leads_keep_distinct_support(history):
    db, store, *_ = history
    target = ISSUE + 6 * DAY
    issue(db)
    issue(db, cycle=ISSUE + 6 * HOUR)
    issue(db, cycle=ISSUE + 12 * HOUR, code="def")
    issue(db, cycle=ISSUE + 18 * HOUR, calibration="c2")
    for cycle in (ISSUE, ISSUE + 6 * HOUR, ISSUE + 12 * HOUR, ISSUE + 18 * HOUR):
        predict(db, [(target, 6, None)], cycle=cycle)
    observe(store, [(ISSUE, 10), (target, 7)])

    out = report(history)
    assert len(out["groups"]) == 3
    original = next(g for g in out["groups"] if g["model_version"] == {"code": "abc", "region": "r", "calibration": "c"})
    assert original["support"] == {
        "pairs": 2, "observations": 1, "issue_cycles": 2, "issue_days": 1,
        "target_times": 1, "target_days": 1, "observation_days": 1,
        "nominal_lead_hours": [138, 144], "elapsed_lead_hours": [138, 144],
    }
    assert out["lead_columns"][:3] == ("nominal_lead_hours", "pairs", "observations")
    assert [row[:3] for row in original["leads"]] == [[138, 1, 1], [144, 1, 1]]
    assert original["comparisons"]["persistence"]["support"]["pairs"] == 2


def test_variants_require_equal_issue_and_same_physical_quantity(history):
    db, store, *_ = history
    db.execute("INSERT INTO points VALUES (2, 'test-reach', 'gauges', 'G', 'salinity', 'salinity', 4, 'Gauge', NULL)")
    db.execute("INSERT INTO points VALUES (3, 'test-reach', 'gauges', 'G', 'discharge', 'flow', 7, 'Gauge', NULL)")
    same_target, another_target = ISSUE + 3 * HOUR, ISSUE + 4 * HOUR
    issue(db)
    issue(db, kind="live:own", code="def")
    issue(db, cycle=ISSUE + HOUR, kind="live:offset")
    predict(db, [(same_target, 12, None), (another_target, 14, None)])
    predict(db, [(same_target, 9, None)], kind="live:own", point=3)
    predict(db, [(another_target, 9, None)], kind="live:own", point=2)
    predict(db, [(same_target, 9, None)], cycle=ISSUE + HOUR, kind="live:offset")
    observe(store, [(ISSUE, 12), (same_target, 10), (another_target, 10)])
    observe(store, [(another_target, 12)], parameter="salinity", unit="PSU")

    comparisons = {tuple(c["kinds"]): c for c in report(history)["variant_comparisons"]}
    own = comparisons["live", "live:own"]
    assert own["status"] == "matched"
    assert own["shared_issue_cycles"] == 1
    [group] = own["groups"]
    assert group["support"]["pairs"] == 1
    assert group["model_versions"]["live:own"]["code"] == "def"
    assert group["metrics"]["live"]["bias"] == 2
    assert group["metrics"]["live:own"]["bias"] == -1
    assert comparisons["live", "live:offset"]["status"] == "no_exact_issue"


def test_variant_pair_must_be_future_for_both_publications(history):
    db, store, *_ = history
    target = ISSUE + 3 * HOUR
    issue(db)
    issue(db, kind="live:own", recorded=target)
    predict(db, [(target, 12, None)])
    predict(db, [(target, 11, None)], kind="live:own")
    observe(store, [(target, 10)])

    [comparison] = report(history)["variant_comparisons"]
    assert comparison["shared_issue_cycles"] == 1
    assert comparison["status"] == "no_shared_prospective_pairs"


def test_tidal_fit_and_residual_only_use_observations_through_origin(history):
    db, store, *_ = history
    issue(db, reach_kind="1d-tidal-network")
    target = ISSUE + HOUR
    predict(db, [(target, 15, None)])

    def tidal(t):
        return 10 + 3 * math.cos(2 * math.pi * t / (12.4206012 * HOUR))

    history_rows = [(ISSUE - h * HOUR, tidal(-h * HOUR)) for h in range(1, 25 * 24)]
    observe(store, history_rows + [(ISSUE, 13), (target, 25)])
    first = report(history)["groups"][0]["comparisons"]
    observe(store, [(target, 1_025)])
    second = report(history)["groups"][0]["comparisons"]

    assert first["harmonic"]["status"] == "matched"
    assert first["harmonic_residual"]["status"] == "matched"
    forecast = 25 + first["harmonic"]["harmonic"]["bias"]
    assert forecast == pytest.approx(tidal(HOUR), abs=1e-6)
    assert 1_025 + second["harmonic"]["harmonic"]["bias"] == pytest.approx(forecast)
    assert first["harmonic_residual"]["harmonic_residual"]["bias"] == pytest.approx(forecast - 25)


def test_latest_pre_origin_residual_improves_harmonic_after_a_step(history):
    db, store, *_ = history
    issue(db, reach_kind="1d-tidal-network")
    predict(db, [(ISSUE + HOUR, 14, None)])
    hist = [(ISSUE - h * HOUR, 10) for h in range(1, 25 * 24)]
    observe(store, hist + [(ISSUE, 14), (ISSUE + HOUR, 14)])

    comparisons = report(history)["groups"][0]["comparisons"]
    assert comparisons["harmonic"]["harmonic"]["rmse"] > 3.9
    assert comparisons["harmonic_residual"]["harmonic_residual"]["rmse"] == pytest.approx(0, abs=1e-9)


def test_first_eligible_issue_has_full_baseline_lookback(history):
    db, store, *_ = history
    issue(db, reach_kind="1d-tidal-network")
    target = ISSUE + 15 * DAY
    predict(db, [(target, 14, None)])
    observe(store, [(ISSUE - h * HOUR, 10) for h in range(1, 25 * 24)] + [(target, 14)])

    [group] = report(history, now=target + 30 * DAY)["groups"]
    assert group["support"]["nominal_lead_hours"] == [360, 360]
    for name in ("persistence", "harmonic", "harmonic_residual"):
        assert group["comparisons"][name]["status"] == "matched"
        assert group["comparisons"][name][name]["rmse"] == pytest.approx(4)


def test_cli_writes_json_without_migrating_legacy_history(tmp_path):
    ledger_path, store_path, output = [tmp_path / n for n in ("ledger.sqlite", "store.sqlite", "contest.json")]
    with sqlite3.connect(ledger_path) as db:
        db.executescript("""
            CREATE TABLE cycles (cycle INTEGER PRIMARY KEY, recorded INTEGER, made TEXT);
            CREATE TABLE points (id INTEGER PRIMARY KEY, reach TEXT, source TEXT, site TEXT,
                                 parameter TEXT, field TEXT, element INTEGER, name TEXT);
            CREATE TABLE predictions (cycle INTEGER, point INTEGER, t INTEGER, value REAL);
            INSERT INTO points VALUES (1, 'test-reach', 'gauges', 'G', 'discharge', 'flow', 4, 'Gauge');
        """)
        db.execute("INSERT INTO cycles VALUES (?, ?, '')", (ISSUE, ISSUE))
        db.execute("INSERT INTO predictions VALUES (?, 1, ?, 20)", (ISSUE, ISSUE + HOUR))
    store = Store(store_path)
    observe(store, [(ISSUE + HOUR, 18)])
    store.close()
    original = ledger_path.read_bytes(), store_path.read_bytes()

    result = subprocess.run(
        [sys.executable, "-m", "fdmr_runner.contest", str(ledger_path), str(store_path), str(output),
         "--now", str(ISSUE + 2 * HOUR)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    if sys.platform != "win32":
        # Caddy serves reports as a different user from the model runner.
        assert output.stat().st_mode & 0o044 == 0o044
    [group] = json.loads(output.read_text())["groups"]
    assert group["model"]["bias"] == 2
    assert group["comparisons"]["source"]["status"] == "no_source"
    assert (ledger_path.read_bytes(), store_path.read_bytes()) == original


def test_nightly_publishes_contest_and_logs_coverage(history, tmp_path, monkeypatch):
    from fdmr_runner import nightly

    db, store, ledger_path, store_path = history
    issue(db)
    predict(db, [(ISSUE + HOUR, 11, None)])
    observe(store, [(ISSUE + HOUR, 10)])
    db.commit()
    (tmp_path / "ledger").mkdir()
    copyfile(ledger_path, tmp_path / "ledger" / "test.sqlite")
    region = tmp_path / "region"
    region.mkdir()
    (region / "region.toml").write_text('id="test"\nname="Test"\ntimezone="UTC"\n', encoding="utf-8")
    data = tmp_path / "data"
    monkeypatch.setattr(nightly.time, "time", lambda: ISSUE + 2 * HOUR)
    # The hindcast subprocess can fail independently of the existing ledger.
    monkeypatch.setattr(nightly, "run", lambda *_: False)

    assert nightly.main([str(region), str(store_path), str(data)]) == 1
    published = data / "publish" / "test"
    contest_json = published / "validation" / "contest.json"
    assert contest_json.is_file()
    assert json.loads(contest_json.read_text())["groups"][0]["support"]["pairs"] == 1
    [log] = (published / "nightly").glob("????-??-??.json")
    [step] = [s for s in json.loads(log.read_text())["steps"] if s["step"] == "matched contest"]
    assert step["ok"] and step["groups"] == 1


def test_reach_window_uses_actual_publication_and_same_matching(history):
    from fdmr_runner import contest
    db, store, ledger_path, store_path = history
    now = ISSUE + 15*DAY
    issue(db, ISSUE, recorded=ISSUE+HOUR)
    issue(db, ISSUE+DAY, recorded=ISSUE+DAY+10)
    predict(db, [(ISSUE+HOUR,1,None),(ISSUE+2*HOUR,2,None)])
    predict(db, [(ISSUE+DAY+2*HOUR,3,None)], cycle=ISSUE+DAY)
    observe(store, [(ISSUE+HOUR,1),(ISSUE+2*HOUR,2),(ISSUE+DAY+2*HOUR,3)])
    db.commit()
    matches = contest.prospective_matches(ledger_path, store_path, now, "test-reach")
    assert len(matches["live"]) == 1
    key, pair = next(iter(matches["live"].items()))
    assert key[0] == ISSUE and key[1] == ISSUE+2*HOUR
    assert pair.model == pair.observation == 2.
    assert not contest.prospective_matches(ledger_path, store_path, now, "other")
    with pytest.raises(ValueError):
        contest.prospective_matches(ledger_path, store_path, now, "test-reach", window_days=1)
