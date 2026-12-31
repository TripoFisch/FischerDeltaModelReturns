"""Replay the two frozen NDBC collections in isolated instances of the real Store."""
from collections import defaultdict
from contextlib import closing
import csv
import hashlib
from importlib import util
import json
from pathlib import Path
import sqlite3
from statistics import median
import sys
from tempfile import TemporaryDirectory
import time
import tomllib
from unittest.mock import patch
import zlib

import fdmr_store
from fdmr_runner import baseline_archive, shadow

ISSUE = 1798692300
LATER = 1798701300
FIRST = LATER - 10 * 86400
HASHES = ("9968f4604ab5b879b5546f0c7b774d4ff79c67be213b96dd333779985788a3b9",
          "ce19cf132cb6bb338bc5cd8034ca95ada120305c417ddcaddb09fc17a1736ef5")
CONTROL = "2edc4c7a49d1b19713fd5b608499eddd021a977d280c641591f112ed70fb491e"
ROOT = Path(__file__).resolve().parents[3]


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def reference(path):
    if sha(path) != CONTROL:
        raise ValueError("the historical observation store must match the registered source")
    spec = util.spec_from_file_location("original_store", path)
    mod = util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def snapshot(path, digest, stations):
    if sha(path) != digest:
        raise ValueError("wrong observation snapshot")
    names = {(s["source"], s["site"], "specific_conductance") for st in stations
             for s in [st, *st.get("confirm", [])]}
    source = path.resolve().as_uri()+"?mode=ro&immutable=1"
    with closing(sqlite3.connect(source, uri=True)) as db:
        keys = db.execute("SELECT source, site, parameter, unit, id FROM series "
                          "WHERE source='ndbc' OR parameter='specific_conductance'")
        return {tuple(key):db.execute(
            "SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? ORDER BY t",
            (sid, FIRST, ISSUE)).fetchall()
            for *key, sid in keys if key[0] == "ndbc" or tuple(key[:3]) in names}


class CollectionClock:
    """Use the receipt from the original row, never the observation's timestamp."""

    def time(self):
        return self.at


def batches(rows, module, after=0):
    by_source = defaultdict(list)
    for key, values in rows.items():
        for t, value, qualifier, fetched in values:
            if fetched > after:
                by_source[fetched, key].append(module.Value(t, value, qualifier))
    return sorted(by_source.items())


def write(store, clock, series, keep):
    groups = defaultdict(dict)
    writes = 0
    for (receipt, key), values in series:
        source, site, parameter, unit = key
        if keep and source == "ndbc":
            # Temperature can be reported by either file. Do not guess which.
            product = parameter if parameter in {"salinity", "water_temperature"} else "weather"
            groups[receipt, source, site, product][parameter] = (unit, values)
        else:
            clock.at = receipt
            n = store.put_values(*key, values)
            assert n == len(values)
            writes += 1
    for (clock.at, source, site, _), fields in groups.items():
        n = store.put_rolling(source, site, fields)
        assert n == sum(len(v) for _, v in fields.values())
        writes += 1
    return writes


def current(store, key):
    return store._db.execute(
        "SELECT o.t, o.value, o.qualifier, o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
        "WHERE s.source=? AND s.site=? AND s.parameter=? AND s.unit=? ORDER BY t", key).fetchall()


def expected(old, new, preserve):
    state = {t:(x, q, received) for t, x, q, received in old}
    for t, x, q, received in new:
        previous = state.get(t)
        if received > ISSUE and (not preserve or previous is None or previous[:2] != (x, q)):
            state[t] = (x, q, received)
    return sorted((t, *reading) for t, reading in state.items())


def baseline(store, key, captured):
    p = dict(zip(("source", "site", "parameter", "unit"), key, strict=True))
    return baseline_archive.capture(store, p, {"kind":"2d-field"}, ISSUE, captured)


def measurements(state):
    history = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    assert hashlib.sha256(history).hexdigest() == state["history_sha256"]
    return [tuple(row[:3]) for row in json.loads(history)["rows"]]


def check(store, old, new, sealed, keep):
    """Check observed values against the actual later archive, receipts against the two snapshots."""
    metrics = dict(series=0, samples=0, eligible=0, visible=0, full_series=0, persistence=0, old_persistence=0)
    for key, later in new.items():
        if not later:
            continue
        point = key[:3]
        original = old[key]
        assert store.unit(*point) == key[-1]
        assert store.latest(*point) == (later[-1][0], later[-1][-1])
        actual = current(store, key)
        assert actual == expected(original, later, keep)
        assert [r[:3] for r in actual] == [r[:3] for r in later]
        recent = baseline(store, key, LATER)
        assert measurements(recent) == [r[:3] for r in later if r[1] is not None]
        value = next((v for t, v, _, _ in reversed(later) if v is not None and t >= ISSUE-21600), None)
        assert baseline_archive.predict(recent, ISSUE+336*3600, LATER)[0] == value

        # Reconstruct only an availability diagnostic, never an issued baseline.
        historical = baseline(store, key, ISSUE)
        before = sealed[key]
        if keep:
            assert historical == before
        metrics["series"] += 1
        metrics["samples"] += len(actual)
        metrics["eligible"] += before["history_count"]
        metrics["visible"] += historical["history_count"]
        metrics["full_series"] += int(historical["history_count"] == before["history_count"])
        metrics["persistence"] += int(value is not None)
        metrics["old_persistence"] += int(historical["persistence"] is not None)
    return metrics


def exercise(module, initial, update, path, keep, trial):
    clock = CollectionClock()
    original = batches(initial, module)
    refresh = batches(update, module, ISSUE)
    with patch.object(module, "time", clock):
        store = module.Store(path)
        try:
            write(store, clock, original, False)
            if path != ":memory:":
                store.close()
                store = module.Store(path)
            sealed = {k:baseline(store, k, ISSUE) for k, v in initial.items() if v}
            seal = json.dumps(list(sealed.values()), sort_keys=True)
            before = store._db.total_changes
            cpu_start, start = time.process_time_ns(), time.perf_counter_ns()
            transactions = write(store, clock, refresh, keep)
            elapsed, cpu = time.perf_counter_ns()-start, time.process_time_ns()-cpu_start
            changed = store._db.total_changes-before
            if path != ":memory:":
                store.close()
                store = module.Store(path)
            metrics = check(store, initial, update, sealed, keep)
            assert json.dumps(list(sealed.values()), sort_keys=True) == seal
            return dict(memory=path == ":memory:", trial=trial, preserve=keep, writes=changed, transactions=transactions,
                        elapsed_ms=elapsed/1e6, cpu_ms=cpu/1e6), metrics
        finally:
            store.close()


def salt(module, old, new, stations):
    """Exercise the default write path plus the configured delayed and paired gauges."""
    clock = CollectionClock()
    with patch.object(module, "time", clock), closing(module.Store()) as store:
        write(store, clock, batches(old, module), False)
        # The added clock table is present only after the candidate's first buoy update.
        write(store, clock, batches(new, module, ISSUE), module is fdmr_store)
        inputs = shadow.salt_inputs(store, stations, ISSUE, LATER)
        for key, rows in new.items():
            if key[0] != "ndbc":
                assert current(store, key) == rows
        return inputs["readings"]


def run(early, latest, prior, output):
    if not __debug__:
        raise RuntimeError("checks require Python assertions")
    old = reference(prior)
    cfg = ROOT/"regions/sf-bay-delta/dsm2.toml"
    stations = tomllib.loads(cfg.read_text())["shadow"]["salt_start"]
    x, y = (snapshot(p, d, stations) for p, d in zip((early, latest), HASHES, strict=True))
    assert set(x) == set(y)
    assert all(t <= r <= ISSUE for key, rows in x.items() for t, _, _, r in rows if key[0] == "ndbc")
    assert all(t <= r <= LATER for key, rows in y.items() for t, _, _, r in rows if key[0] == "ndbc")
    assert all(expected(x[k], y[k], False) == y[k] for k in x)
    salts = salt(old, x, y, stations)
    assert salts == salt(fdmr_store, x, y, stations)
    assert len(salts["GZL"]) == 100
    early_buoys = {k:v for k,v in x.items() if k[0] == "ndbc"}
    late_buoys = {k:y[k] for k in early_buoys}
    incoming = sum(int(r[-1] > ISSUE) for v in late_buoys.values() for r in v)
    assert incoming == 32251

    results = []
    outcomes = {}
    output.mkdir()
    with TemporaryDirectory(dir=output) as folder:
        for medium in ("memory", "file"):
            for i in range(8):
                for keep in ((False, True) if i % 2 == 0 else (True, False)):
                    path = ":memory:" if medium == "memory" else Path(folder)/f"{i}-{keep}.sqlite"
                    result, counts = exercise(fdmr_store if keep else old, early_buoys, late_buoys, path, keep, i)
                    name = "proposed" if keep else "original"
                    assert outcomes.setdefault(name, counts) == counts
                    results.append(result)
    assert outcomes["original"]["eligible"]-outcomes["original"]["visible"] == 31836
    assert outcomes["proposed"]["visible"] == outcomes["original"]["eligible"]
    assert outcomes["proposed"]["persistence"] == outcomes["original"]["persistence"]
    gates, times = {}, {}
    for medium in ("memory", "file"):
        stats = {}
        for name, keep in [("original", False), ("proposed", True)]:
            selected = [s for s in results if s["preserve"] == keep and s["memory"] == (medium == "memory")]
            stats[name] = {key:median(s[key] for s in selected) for key in ("writes", "transactions", "elapsed_ms", "cpu_ms")}
        gates[medium] = dict(writes=stats["proposed"]["writes"] <= .10*stats["original"]["writes"],
                             elapsed=stats["proposed"]["elapsed_ms"] <= 1.1*stats["original"]["elapsed_ms"])
        times[medium] = stats
    assert (sha(early), sha(latest)) == HASHES
    summary = dict(original=CONTROL, candidate=sha(Path(fdmr_store.__file__)), snapshots=HASHES,
                   start=FIRST, issue=ISSUE, capture=LATER, refreshed=incoming, counts=outcomes,
                   salt={name:len(v) for name,v in salts.items()}, times=times, gates=gates)
    (output/"checks.json").write_text(json.dumps(summary, indent=2)+"\n")
    with (output/"timing.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print(summary)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
