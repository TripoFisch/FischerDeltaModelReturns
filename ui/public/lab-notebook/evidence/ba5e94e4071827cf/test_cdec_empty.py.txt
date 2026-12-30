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
    return {
        "stationId": site,
        "SENSOR_NUM": 20,
        "durCode": "H",
        "date": f"2026-06-15 {hour}:00",
        "value": 100.0,
        "units": "CFS",
        "dataFlag": " ",
        **extra,
    }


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


TEMP = "water_temperature"
HOUR = 3600


def temperature(hour, value, site="ONE", **extra):
    return row(hour, site, SENSOR_NUM=25, units="DEG C", value=value, dataFlag="R", **extra)


def fetch_temperature(store, client, end, batch):
    adapter = cdec.CdecAdapter(store, client)
    if batch:
        counts = adapter.fetch_many(["ONE"], [TEMP], START, end)
        return counts.get(("ONE", TEMP), 0)
    return adapter.fetch_values("ONE", TEMP, START, end)


@pytest.mark.parametrize("batch", [False, True], ids=["single", "batch"])
@pytest.mark.parametrize(
    ("page", "expected", "retry"),
    [
        ("ordinary-spike", 3, False),
        ("full-spike", 0, True),
        ("sparse-spike", 0, True),
        ("disputed-spike", 0, True),
        ("low-spike", 0, True),
        ("threshold", 1, True),
        ("ordinary-revision", 1, False),
    ],
)
def test_temperature_gap_and_receipts(store, batch, page, expected, retry, budget):
    # The later receipt must not change the earlier snapshot on a recovery.
    end = START + 4 * HOUR
    key = ("cdec", "ONE", TEMP)
    held = [Value(START + h * HOUR, 15.0, "A") for h in (0, 2, 3)]
    with patch("fdmr_store.time") as clock:
        clock.time.return_value = end
        store.put_values(*key, "degC", held)
        earlier = store.snapshot_values(*key, START, end, end)
        clock.time.return_value = end + 60
        # 86 F = 30 C. The cache is already in degrees Celsius.
        rows = [row(1, SENSOR_NUM=25, units="DEG F", value=86.0, dataFlag="R")]
        if page in {"ordinary-spike", "full-spike", "disputed-spike"}:
            level = 30.0 if page == "disputed-spike" else 15.0
            rows.extend(temperature(h, level) for h in (3, 0, 2))
        elif page == "ordinary-revision":
            rows = [temperature(2, 16.0)]
        elif page == "low-spike":
            rows = [temperature(1, 10.0)]
        elif page == "threshold":
            rows = [temperature(1, 18.0)]
        client = Client([], rows) if retry else Client(rows)
        assert fetch_temperature(store, client, end, batch) == expected
    later = store.snapshot_values(*key, START, end, end + 60)
    assert len(client.calls) == 1 + int(retry)
    assert budget == ([5.0] if retry else [])
    if retry:
        assert store.snapshot_values(*key, START, end, end) == earlier
        extra = [(START + HOUR, 18.0, "R", end + 60)] if expected else []
        assert later == sorted(earlier + extra)
    elif page == "ordinary-revision":
        assert later == [earlier[0], (START + 2 * HOUR, 16.0, "R", end + 60), earlier[2]]
    else:
        assert later == [(v.t, 15.0, "R", end + 60) for v in held]


@pytest.mark.parametrize("batch", [False, True], ids=["single", "batch"])
def test_recovery_keeps_peak_shared_with_prior_reading(store, batch):
    # Removing held ticks would turn 15,15,30,30,15,15,15 into 15,30,15.
    end = START + 7 * HOUR
    levels = [15.0, 15.0, 30.0, 30.0, 15.0, 15.0, 15.0]
    held = [Value(START + h * HOUR, levels[h]) for h in (1, 3, 5, 6)]
    store.put_values("cdec", "ONE", TEMP, "degC", held)
    client = Client([], [temperature(h, levels[h]) for h in (0, 2, 4)])
    assert fetch_temperature(store, client, end, batch) == 3
    assert [v.value for v in store.values("cdec", "ONE", TEMP, START, end)] == levels


def test_recovery_context_stays_with_each_sensor(store):
    end = START + 4 * HOUR
    for site, level in (("ONE", 15.0), ("TWO", 29.0)):
        held = [Value(START + h * HOUR, level) for h in (0, 2, 3)]
        store.put_values("cdec", site, TEMP, "degC", held)
    # Only ONE has an isolated spike, and turbidity allows real excursions.
    ntu = "turbidity_ntu"
    held = [Value(START + h * HOUR, 10.0) for h in (0, 2, 3)]
    store.put_values("cdec", "ONE", ntu, "NTU", held)
    client = Client([], [
        temperature(1, 30.0, "ONE"),
        temperature(1, 30.0, "TWO"),
        row(1, SENSOR_NUM=27, units="NTU", value=1000.0),
    ])
    counts = cdec.CdecAdapter(store, client).fetch_many(["ONE", "TWO"], [TEMP, ntu], START, end)
    assert counts == {("ONE", TEMP): 0, ("TWO", TEMP): 1, ("ONE", ntu): 1}


@pytest.mark.parametrize(
    ("cache", "expected"),
    [
        ([(0, 15), (180, 15), (240, 15)], 1),  # No reading at 02:00
        ([(45, 15), (75, 15), (180, 15), (240, 15)], 1),  # Quarter hours
        ([(0, 0), (120, 15), (180, 15)], 1),  # Implausible left value
        ([(0, 15), (45, 30), (75, 30), (120, 15), (180, 15)], 0),
    ],
)
def test_recovery_needs_adjacent_plausible_clock_ticks(store, cache, expected):
    held = [Value(START + minutes * 60, v) for minutes, v in cache]
    store.put_values("cdec", "ONE", TEMP, "degC", held)
    client = Client([], [temperature(1, 30.0)])
    assert fetch_temperature(store, client, START + 5 * HOUR, False) == expected


def test_ordinary_chunk_revision_precedes_stored_context(store, monkeypatch):
    # A 04:00 chunk boundary puts the same calendar day in both requests.
    # The next regular page revises 02:00 and supports the 03:00 peak.
    midnight = START + 24 * HOUR
    held = [Value(midnight + h * HOUR, 15.0) for h in (1, 2)]
    store.put_values("cdec", "ONE", TEMP, "degC", held)
    monkeypatch.setattr(cdec, "CHUNK_DAYS", 1)
    recovered = [temperature(3, 30.0, date="2026-06-16 03:00")]
    ordinary = [
        temperature(2, 30.0, date="2026-06-16 02:00"),
        temperature(4, 15.0, date="2026-06-16 04:00"),
    ]
    client = Client([], recovered, ordinary)
    adapter = cdec.CdecAdapter(store, client)
    end = midnight + 5 * HOUR
    assert adapter.fetch_values("ONE", TEMP, START + 4 * HOUR, end) == 3
    assert len(client.calls) == 3
    values = store.values("cdec", "ONE", TEMP, midnight, end)
    assert [v.value for v in values] == [15.0, 30.0, 30.0, 15.0]


@pytest.mark.parametrize("ordinary_first", [False, True])
@pytest.mark.parametrize("batch", [False, True], ids=["single", "batch"])
def test_ordinary_chunk_beats_duplicate_from_probe(store, monkeypatch, ordinary_first, batch):
    # Requests use whole dates. A clock near 04:00 on the overlapping date
    # can be returned by both pages before anything is committed to SQLite.
    midnight = START + 24 * HOUR
    hour = 5 if ordinary_first else 1
    held = [Value(midnight + h * HOUR, 15.0) for h in (hour - 1, hour + 1, hour + 2)]
    store.put_values("cdec", "ONE", TEMP, "degC", held)
    monkeypatch.setattr(cdec, "CHUNK_DAYS", 1)
    stamp = f"2026-06-16 0{hour}:00"
    ordinary = [temperature(hour, 17.0, date=stamp)]
    recovered = [temperature(hour, 16.0, date=stamp)]
    pages = [ordinary, [], recovered] if ordinary_first else [[], recovered, ordinary]
    client = Client(*pages)
    end = midnight + 8 * HOUR
    adapter = cdec.CdecAdapter(store, client)
    if batch:
        assert adapter.fetch_many(["ONE"], [TEMP], START + 4 * HOUR, end) == {("ONE", TEMP): 1}
    else:
        assert adapter.fetch_values("ONE", TEMP, START + 4 * HOUR, end) == 1
    values = store.values("cdec", "ONE", TEMP, midnight, end)
    assert [v.value for v in values] == [15.0, 17.0, 15.0, 15.0]
