"""Recorded CDEC outages can produce HTTP 200 with an empty JSON array."""
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest

from fdmr_adapters import cdec, http
from fdmr_store import Store, Value

START = cdec.to_utc("2026-06-15 00:00")
END = START + 3 * 3600
PARAM = "discharge"


class Client:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def get_json(self, url):
        self.calls.append(url)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture(autouse=True)
def budget(monkeypatch):
    waits = []
    monkeypatch.setattr(cdec, "_next_empty_probe", 0.0)
    monkeypatch.setattr(cdec, "monotonic", lambda: 1000.0)
    monkeypatch.setattr(cdec, "sleep", waits.append)
    return waits


@pytest.fixture
def store():
    db = Store()
    try:
        yield db
    finally:
        db.close()


def seed(db, site="ONE", source="cdec", step=3600, start=START):
    db.put_values(source, site, PARAM, "m3/s", [Value(start, 1.), Value(start + step, 2.)])


def row(hour=2, site="ONE", **extra):
    return {**dict(stationId=site, SENSOR_NUM=20, durCode="H", date=f"2026-06-15 {hour}:00",
                   value=100., units="CFS", dataFlag=" "), **extra}


def read(db):
    return db.values("cdec", "ONE", PARAM, START, END)


def test_retry_does_not_replace_observed_rows(store, budget):
    seed(store)
    originals = read(store)
    client = Client([], [row(1), row(), row(3)])
    n = cdec.CdecAdapter(store, client).fetch_values("ONE", PARAM, START, END)
    assert client.calls == [client.calls[0], client.calls[0]]
    assert budget == [5.]
    assert n == 1
    assert read(store)[:2] == originals
    assert read(store)[2].value == pytest.approx(100 * cdec.CFS)


def test_batch_identity_and_scope(store):
    seed(store)
    client = Client([], [row(site="TWO"), row(site="OTHER"), row(SENSOR_NUM=85), row(durCode="D")])
    result = cdec.CdecAdapter(store, client).fetch_many(["ONE", "TWO"], [PARAM], START, END)
    assert result == {("TWO", PARAM): 1}
    assert len(client.calls) == 2
    assert len(read(store)) == 2
    assert not store.values("cdec", "OTHER", PARAM, START, END)


@pytest.mark.parametrize("mode", ["new", "another", "older", "later", "wrong_rate", "misaligned", "one", "null"])
def test_no_retry_without_overlapping_evidence(store, budget, mode):
    if mode == "another":
        seed(store, source="usgs")
    elif mode == "older":
        seed(store, start=START - 2 * 3600)
    elif mode == "later":
        seed(store, start=END)
    elif mode == "wrong_rate":
        seed(store, step=900)
    elif mode == "misaligned":
        seed(store, start=START + 300)
    elif mode == "one":
        store.put_values("cdec", "ONE", PARAM, "m3/s", [Value(START, 3.)])
    elif mode == "null":
        store.put_values("cdec", "ONE", PARAM, "m3/s", [Value(START, None), Value(START + 3600, 2.)])
    client = Client([])
    assert cdec.CdecAdapter(store, client).fetch_values("ONE", PARAM, START, END) == 0
    assert len(client.calls) == 1 and budget == []


@pytest.mark.parametrize("reply", [None, [row(value=-9999)], [row(site="TWO")]])
def test_no_retry_on_null_marker_or_partial_batch(store, budget, reply):
    seed(store)
    client = Client(reply)
    cdec.CdecAdapter(store, client).fetch_many(["ONE", "TWO"], [PARAM], START, END)
    assert len(client.calls) == 1 and budget == []


@pytest.mark.parametrize("failure", [[], RuntimeError("temporarily offline"), TimeoutError()])
def test_repeat_failure_keeps_prior_data(store, budget, failure):
    seed(store)
    before = read(store)
    client = Client([], failure, [])
    first = cdec.CdecAdapter(store, client)
    second = cdec.CdecAdapter(store, client)
    assert first.fetch_values("ONE", PARAM, START, END) == 0
    assert second.fetch_many(["ONE"], [PARAM], START, END) == {}
    assert len(client.calls) == 3 and budget == [5.]
    assert read(store) == before


def test_ordinary_revisions_still_win(store):
    seed(store)
    client = Client([row(1)])
    assert cdec.CdecAdapter(store, client).fetch_values("ONE", PARAM, START, END) == 1
    assert read(store)[1].value == pytest.approx(100 * cdec.CFS)


def test_recovery_refuses_unknown_units(store):
    seed(store)
    before = read(store)
    with pytest.raises(ValueError, match="unexpected unit"):
        cdec.CdecAdapter(store, Client([], [row(units="cm")])).fetch_values("ONE", PARAM, START, END)
    assert read(store) == before


def test_normal_http_policy_unchanged_and_no_nested_retries(store):
    seed(store)
    adapter = cdec.CdecAdapter(store)
    with patch.object(http, "get_json", side_effect=[[], [row()]]) as get:
        adapter.fetch_values("ONE", PARAM, START, END)
    normal, extra = get.call_args_list
    assert normal.kwargs["retries"] == http.RETRIES
    assert extra.kwargs["retries"] == 0 and extra.kwargs["timeout"] == 15.
    assert normal.args == extra.args


def test_one_reservation_across_threads(monkeypatch):
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(lambda _: cdec._reserve_empty_probe(), range(10))) == 1
    monkeypatch.setattr(cdec, "monotonic", lambda: 1119.9)
    assert not cdec._reserve_empty_probe()
    monkeypatch.setattr(cdec, "monotonic", lambda: 1120.0)
    assert cdec._reserve_empty_probe()



@pytest.mark.parametrize(("step", "duration"), [(900, "E"), (3600, "H"), (86400, "D")])
def test_complete_cache_needs_no_probe(store, budget, step, duration):
    seed(store, step=step)
    client = Client([])
    cdec.CdecAdapter(store, client).fetch_values("ONE", PARAM, START, START + 2 * step, duration)
    assert len(client.calls) == 1 and not budget


def test_interior_hole_and_invalid_retry_rows(store):
    seed(store, start=START + 3600)
    client = Client([], [None, {}, row(0)])
    assert cdec.CdecAdapter(store, client).fetch_values("ONE", PARAM, START, END) == 1
    assert read(store)[0].t == START


def test_at_most_one_probe_across_chunks(store, budget, monkeypatch):
    seed(store)
    seed(store, start=START + 86400)
    client = Client([], [], [])
    monkeypatch.setattr(cdec, "CHUNK_DAYS", 1)
    # Advance the test clock past the cooldown on every call.
    clock = iter(range(1000, 5000, 180))
    monkeypatch.setattr(cdec, "monotonic", lambda: next(clock))
    cdec.CdecAdapter(store, client).fetch_values("ONE", PARAM, START, START + 2 * 86400)
    assert len(client.calls) == 3 and len(budget) == 1
    assert client.calls[0] == client.calls[1] != client.calls[2]
