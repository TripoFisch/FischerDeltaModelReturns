"""Offline CDEC recovery comparison against a regularly delivered six-tick page.

Only synthetic data enter these in-memory stores. The complete control and
partial stores have independent observations and remapped write clocks.
"""

import hashlib
import json
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import fdmr_store
from fdmr_adapters import cdec
from fdmr_store import Store, Value

START = cdec.to_utc("2026-06-15 00:00")
TEMP = "water_temperature"
KEY = ("cdec", "ONE", TEMP)


class Replies:
    def __init__(self, *pages):
        self.pages = iter(pages)
        self.calls = []

    def get_json(self, url):
        self.calls.append(url)
        return next(self.pages)


def make_page(levels, rate, step):
    rows = []
    for i, value in enumerate(levels):
        when = datetime.fromtimestamp(START + step * i - cdec.PST, UTC)
        rows.append(
            {
                "date": when.strftime("%Y-%m-%d %H:%M"),
                "value": value,
                "stationId": "ONE",
                "units": "DEG C",
                "SENSOR_NUM": 25,
                "durCode": rate,
                "dataFlag": "R",
            }
        )
    return rows


def complete(page, rate, end):
    store = Store()
    try:
        client = Replies(page)
        cdec.CdecAdapter(store, client).fetch_values("ONE", TEMP, START, end, rate)
        assert len(client.calls) == 1
        return {v.t: v.value for v in store.values(*KEY, START, end)}
    finally:
        store.close()


def run_case(rate, end, held, reply, batch, expected):
    store = Store()
    try:
        clock = SimpleNamespace(time=lambda: end + 10)
        with patch.object(fdmr_store, "time", clock):
            store.put_values(*KEY, "degC", held)
            previous = store.snapshot_values(*KEY, START, end, end + 10)
            clock.time = lambda: end + 70
            client = Replies([], reply)
            adapter = cdec.CdecAdapter(store, client)
            # Each independent store simulates a separate polling cycle.
            cdec._next_empty_probe = 0.0
            if batch:
                counts = adapter.fetch_many(["ONE"], [TEMP], START, end, rate)
                count = counts.get(("ONE", TEMP), 0)
            else:
                count = adapter.fetch_values("ONE", TEMP, START, end, rate)
            assert len(client.calls) == 2 and client.calls[0] == client.calls[1]
            assert previous == store.snapshot_values(*KEY, START, end, end + 10)
            final = store.snapshot_values(*KEY, START, end, end + 70)
            new = [(t, v, q) for t, v, q, receipt in final if receipt == end + 70]
            assert len(new) == count == len(final) - len(previous)
            assert all(q == "R" for _, _, q in new)
            extra = {t for t, _, _ in new} - expected.keys()
            missing = expected.keys() - {t for t, _, _ in new}
            assert all(v == expected[t] for t, v, _ in new if t in expected)
            return Counter(
                cases=1,
                mismatched_cases=int(bool(extra or missing)),
                false_accepts=len(extra),
                false_rejections=len(missing),
                retained_receipts=len(previous),
                fills=count,
                expected_fills=len(expected),
            )
    finally:
        store.close()


def measure():
    groups = defaultdict(Counter)
    for rate, step in (("E", 900), ("H", 3600), ("D", 86400)):
        end = START + 6 * step
        times = [START + i * step for i in range(6)]
        for levels in product((15.0, 30.0), repeat=6):
            page = make_page(levels, rate, step)
            baseline = complete(page, rate, end)
            # With two levels separated by 15 C, an interior outlier
            # differs from both immediate neighbours.
            assert baseline == {
                t: levels[i]
                for i, t in enumerate(times)
                if i in (0, 5) or levels[i] in (levels[i - 1], levels[i + 1])
            }
            for first in product((False, True), repeat=4):
                mask = (*first, True, True)
                if all(mask) or any(
                    kept and t not in baseline
                    for t, kept in zip(times, mask, strict=True)
                ):
                    continue
                held = [
                    Value(t, baseline[t], "A") for i, t in enumerate(times) if mask[i]
                ]
                missing = {t for i, t in enumerate(times) if not mask[i]}
                expected = {t: v for t, v in baseline.items() if t in missing}
                for batch, sparse in product((False, True), repeat=2):
                    reply = [
                        row for i, row in enumerate(page) if not sparse or not mask[i]
                    ]
                    group = "/".join(
                        (
                            rate,
                            "batch" if batch else "single",
                            "sparse" if sparse else "full",
                        )
                    )
                    groups[group].update(
                        run_case(rate, end, held, reply, batch, expected)
                    )
    totals = Counter()
    for counts in groups.values():
        totals.update(counts)
    return {
        "adapter_sha256": hashlib.sha256(Path(cdec.__file__).read_bytes()).hexdigest(),
        "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "synthetic": True,
        "by_clock_interface_payload": groups,
        "totals": totals,
    }


if __name__ == "__main__":
    with (
        patch.object(cdec, "sleep", lambda _: None),
        patch.object(cdec, "monotonic", lambda: 1000.0),
        patch.object(cdec, "_next_empty_probe", 0.0),
    ):
        print(json.dumps(measure(), indent=2, sort_keys=True))
