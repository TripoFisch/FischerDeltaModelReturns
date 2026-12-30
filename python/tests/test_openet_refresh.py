"""Operational OpenET feed checks with scripted responses and disposable stores."""

import json
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest

from fdmr_adapters import openet
from fdmr_adapters.units import iso_utc
from fdmr_runner import fetch, openet_poll, soil
from fdmr_store import Store, Value

DAY = 86_400
NOW = iso_utc("2026-12-30")
AREA = {"box": [-121.95, 37.65, -121.20, 38.55], "site": "area:delta"}
SAMPLES = soil.openet_samples(AREA)
S = SAMPLES[0]["site"]
P = openet.PARAMETER


def seed(store, site, days):
    store.put_values(openet.SOURCE, site, P, "mm", [Value(NOW - d * DAY, 1.) for d in days])


def test_overlap_fills_missing_days_and_leaves_held_measurements_untouched():
    store = Store()
    seed(store, S, [5, 4, 2])

    def post(body, key):
        assert body["date_range"] == ["2026-12-25", "2026-12-29"]
        return [{"time": "2026-12-25", "et": 5.}, {"time": "2026-12-26", "et": 4.},
                {"time": "2026-12-27", "et": 0.}, {"time": "2026-12-28", "et": 2.},
                {"time": "2026-12-29", "et": None}, {"time": "2026-12-30", "et": 7.}]

    adapter = openet.OpenEtAdapter(store, key="fixture", post=post)
    assert adapter.fetch(SAMPLES[0], NOW - 5*DAY, NOW - DAY, repair_gaps=True) == 1
    readings = store.values(openet.SOURCE, S, P, NOW - 5*DAY, NOW + DAY)
    assert [r.value for r in readings] == [1., 1., 0., 1.]
    assert store.unit(openet.SOURCE, S, P) == "mm"


@pytest.mark.parametrize("bad", [
    [{"time": "2026-12-26", "et": float("inf")}],
    [{"time": "2026-12-26", "et": -9999}],
    [{"time": "2026-12-25", "et": 2}],
    [{"time": "2026-12-25"}],
    [{"time": "missing", "et": 0}],
])
def test_bad_records_do_not_advance_series(bad):
    store = Store()
    rows = [{"time": "2026-12-25", "et": 1.}] + bad
    a = openet.OpenEtAdapter(store, key="fixture", post=lambda *_: rows)
    with pytest.raises(ValueError):
        a.fetch(SAMPLES[0], NOW - 6*DAY, NOW, repair_gaps=True)
    assert store.latest(openet.SOURCE, S, P) is None


@pytest.mark.parametrize("rows", [None, [], [{"time": "2026-12-25", "et": None}]])
def test_empty_reply_does_not_confirm_delivery(rows):
    store = Store()
    a = openet.OpenEtAdapter(store, key="fixture", post=lambda *_: rows)
    with pytest.raises(ValueError):
        a.fetch(SAMPLES[0], NOW - 6*DAY, NOW, repair_gaps=True)


def test_week_needs_all_six_areas_and_excludes_future_and_incomplete_days():
    store = Store()
    for s in SAMPLES[1:]:
        seed(store, s["site"], range(-8, 13))
    assert "et_7d_mm" not in soil.water_in(store, AREA["site"], NOW + 3600)
    seed(store, S, [d for d in range(-8, 13) if d != 3])
    out = soil.water_in(store, AREA["site"], NOW + 3600)
    assert out == {"et_day_end": NOW - 3 * DAY, "et_samples": 6, "et_7d_mm": 7.}
    seed(store, S, [3])
    assert soil.water_in(store, AREA["site"], NOW + 3600)["et_day_end"] == NOW
    assert "et_7d_mm" not in soil.water_in(store, AREA["site"], NOW + 55*DAY)


def make_run(tmp_path, now):
    args = SimpleNamespace(store=tmp_path / "store.db", pause=0)
    region = SimpleNamespace(id="fixture", soil_moisture={"openet": ["delta"]})
    return fetch.Run(args, region, Store(), now, now - 60*DAY)


@pytest.fixture
def key(tmp_path, monkeypatch):
    f = tmp_path / "fixture"
    f.write_text("simulated")
    monkeypatch.setattr(openet, "KEY_FILE", f)


def run_batch(tmp_path, now):
    run = make_run(tmp_path, now)
    openet_poll.plan(run, [AREA], 60)
    run.run()
    return run


@pytest.mark.parametrize("code", [404, 401, 403, 429])
def test_delayed_fallback_only_for_404_then_return_to_recent(tmp_path, key, monkeypatch, code):
    requests = []

    def fail(url, body, **kwargs):
        requests.append((body["date_range"][1], kwargs["retries"]))
        raise HTTPError(url, code, "scripted", {}, None)

    monkeypatch.setattr(openet.http, "post_json", fail)
    first = run_batch(tmp_path, NOW)
    assert first.failures == first.attempts == 6
    assert first.openet_status["samples"][S]["result"] == f"http-{code}"
    repeated = run_batch(tmp_path, NOW + DAY)
    assert repeated.attempts == 0 and repeated.openet_status == first.openet_status
    run_batch(tmp_path, NOW + 2 * DAY)
    run_batch(tmp_path, NOW + 4 * DAY)
    run_batch(tmp_path, NOW + 6 * DAY)
    assert len(requests) == 24
    assert requests[0] == ("2026-12-29", 0)
    assert requests[6] == ("2026-12-24" if code == 404 else "2026-12-31", 0)
    assert requests[12] == ("2026-12-19" if code == 404 else "2027-01-02", 0)
    assert requests[18] == ("2027-01-04", 0)


def test_reserve_batch_before_first_request_and_stop_on_invalid_receipt(tmp_path, key, monkeypatch):
    path = tmp_path / "openet-poll-fixture.json"
    checks = []

    def fake(url, body, **kwargs):
        checks.append(json.loads(path.read_text())["next_attempt"])
        return [{"time": "2026-12-25", "et": 0.}]

    monkeypatch.setattr(openet.http, "post_json", fake)
    first = run_batch(tmp_path, NOW)
    assert checks == [NOW + 2 * DAY] * 6
    assert first.openet_status["samples"][S]["stored"] == 1
    path.write_text("{")
    broken = run_batch(tmp_path, NOW + 4 * DAY)
    assert broken.failures == 1 and len(checks) == 6


def test_delayed_edge_can_restore_real_prior_week_without_future_dates(tmp_path, key, monkeypatch):
    def post(url, body, **kwargs):
        end = body["date_range"][1]
        if end > "2026-12-19":
            return []
        return [{"time": f"2026-12-{d}", "et": 0.5} for d in range(13, 21)]

    monkeypatch.setattr(openet.http, "post_json", post)
    for i in (0, 2):
        run = run_batch(tmp_path, NOW + i * DAY)
        assert run.failures == 6 and run.openet_status["samples"][S]["result"] == "empty"
    run = run_batch(tmp_path, NOW + 4 * DAY)
    assert run.failures == 0
    assert run.openet_status["samples"][S]["stored"] == 7
    assert run.store.latest(openet.SOURCE, S, P)[0] == iso_utc("2026-12-19")
    assert soil.water_in(run.store, AREA["site"], NOW + 4 * DAY)["et_7d_mm"] == 3.5


def test_overlap_confirmation_is_not_a_new_reading(tmp_path, key, monkeypatch):
    run = make_run(tmp_path, NOW)
    for s in SAMPLES:
        seed(run.store, s["site"], range(12, 61))

    def old(url, body, **kwargs):
        assert body["date_range"] == ["2026-12-12", "2026-12-29"]
        return [{"time": "2026-12-16", "et": 99}]

    monkeypatch.setattr(openet.http, "post_json", old)
    openet_poll.plan(run, [AREA], 60)
    run.run()
    assert run.failures == 0
    assert run.openet_status["samples"][S]["result"] == "unchanged"
    assert run.openet_status["samples"][S]["stored"] == 0
    assert run.store.latest(openet.SOURCE, S, P)[0] == iso_utc("2026-12-18")
    assert soil.water_in(run.store, AREA["site"], NOW)["et_7d_mm"] == 7.


def test_interrupted_batch_does_not_spend_quota_again(tmp_path, key, monkeypatch):
    run = make_run(tmp_path, NOW)
    calls = []

    def interrupted(url, body, **kwargs):
        calls.append(body)
        raise KeyboardInterrupt

    monkeypatch.setattr(openet.http, "post_json", interrupted)
    with pytest.raises(KeyboardInterrupt):
        openet_poll.poll(run, SAMPLES, 60)
    repeated = run_batch(tmp_path, NOW + 1)
    assert len(calls) == 1 and repeated.attempts == 0
    assert repeated.openet_status["samples"][S]["result"] == "incomplete"


def test_missing_configuration_and_invalid_area_do_not_stop_other_sources(tmp_path, monkeypatch):
    run = make_run(tmp_path, NOW)
    monkeypatch.setattr(openet, "KEY_FILE", tmp_path / "missing")
    openet_poll.plan(run, [AREA], 60)
    assert "openet" not in run.queues
    assert run.openet_status == {"result": "not-configured"}
    monkeypatch.setattr(openet, "KEY_FILE", tmp_path / "fixture")
    openet.KEY_FILE.write_text("simulated")
    openet_poll.plan(run, [], 60)
    run.run()
    assert run.failures == 1 and not list(tmp_path.glob("openet-poll-*"))


def test_scheduler_does_not_republish_later_status_or_reset_a_broken_clock(tmp_path, key, monkeypatch):
    monkeypatch.setattr(openet.http, "post_json", lambda *args, **kw: [{"time": "2026-12-25", "et": 0.5}])
    first = run_batch(tmp_path, NOW)
    assert first.openet_status["samples"][S]["latest_day"] == iso_utc("2026-12-25")
    old = run_batch(tmp_path, NOW - 3600)
    assert old.failures == 1 and not old.openet_status
    (tmp_path / "openet-poll-fixture.json").write_text("{}")
    assert run_batch(tmp_path, NOW).failures == 1


def test_known_dates_cannot_hide_a_continuing_outage():
    store = Store()
    seed(store, S, range(1, 31))

    def missing(url_body, key):
        assert url_body["date_range"] == ["2026-12-16", "2026-12-22"]
        raise HTTPError(openet.URL, 404, "scripted", {}, None)

    a = openet.OpenEtAdapter(store, key="fixture", post=missing)
    with pytest.raises(HTTPError):
        a.fetch(SAMPLES[0], NOW - 30 * DAY, NOW - 8 * DAY, repair_gaps=True)
