"""Manufactured topology and signed order controls. All work is in memory."""

import hashlib
import importlib.util
import json
import random
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

import fdmr_store
from fdmr_adapters import usgs

ROOT = Path(__file__).resolve().parents[3]
BASE = (
    ROOT
    / "docs/lab-notebook/snapshots/survey-visits-record-20261229/python/fdmr_adapters/usgs.py"
)
STATION = ("usgs", "00000000")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def archived_reader():
    """Run the exact prior reader through the still-supported direct store API."""
    assert (
        digest(BASE)
        == "076568e1f13a5c70a5aebe7a7c6880e0c9a71d1d14ba92de51786dbbf5a65776"
    )
    spec = importlib.util.spec_from_file_location("fdmr_adapters.legacy_usgs", BASE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.UsgsAdapter


def records():
    # Seven paired clocks, including opposed flow, and three repeat sweeps.
    # No USGS observations, site geometry or measured magnitudes are copied.
    epoch = datetime(2000, 1, 1, tzinfo=UTC)
    for n in range(69):
        for k in range(1 + int(n % 10 == 0)):
            key = f"feature-{n:02}-{k}"
            sign = -1 if k and n in (10, 50) else 1
            width = 10 + n if not k else 2
            area = width * 2
            props = {
                "monitoring_location_id": "USGS-" + STATION[1],
                "id": key,
                "field_visit_id": f"visit-{max(n - 3, 0):02}",
                "measurement_number": f"{n:02}",
                "channel_name": "main" if not k else "side",
                "channel_location_distance": 20.5 * k,
                "channel_location_distance_unit": "m",
                "channel_location_direction": "Upstream",
                "time": (epoch + timedelta(minutes=n)).isoformat(),
                "last_modified": (epoch + timedelta(days=3)).isoformat(),
                "channel_flow": sign * area,
                "channel_flow_unit": "m^3/s",
                "channel_velocity": sign,
                "channel_velocity_unit": "m/s",
                "channel_width": width,
                "channel_width_unit": "m",
                "channel_area": area,
                "channel_area_unit": "m^2",
            }
            yield {"id": key, "properties": props}


class Pages:
    def __init__(self, rows):
        self.pages = [rows[i : i + 13] for i in range(0, len(rows), 13)]

    def get_json(self, url):
        rows = self.pages.pop(0)
        return {
            "features": rows,
            "links": [{"rel": "next", "href": "test://next"}] if self.pages else [],
        }


def ingest(store, rows, reader=usgs.UsgsAdapter):
    return reader(store, Pages(rows)).fetch_channel_measurements(STATION[1])


def previous(reader, rows):
    db = fdmr_store.Store()
    try:
        ingest(db, rows, reader)
        return {r.t: r for r in db.channel_measurements(*STATION)}
    finally:
        db.close()


def summary(rows):
    reader = archived_reader()
    old = previous(reader, rows)
    other = previous(reader, rows[::-1])
    differing = sorted(t for t in old if old[t] != other[t])
    assert len(differing) == 7
    expected = {r["id"]: r["properties"] for r in rows}
    fresh = None
    trials = 0
    for seed in range(12):
        order = list(rows)
        if seed == 1:
            order.reverse()
        if seed > 1:
            random.Random(seed).shuffle(order)
        for baseline in [None, old, other]:
            for split in [False, True]:
                db = fdmr_store.Store()
                try:
                    if baseline:
                        db.put_channel_measurements(*STATION, baseline.values())
                    if split:
                        ingest(db, order[::2])
                        ingest(db, order[1::2])
                    else:
                        assert ingest(db, order + order[:18]) == len(expected)
                    assert ingest(db, order[::-1] * 2) == len(expected)
                    active = db.channel_components(*STATION)
                    assert db.channel_components(*STATION, history=True) == active
                    assert {r.feature_id for r in active} == expected.keys()
                    assert len(active) == len(expected)
                    assert db.ambiguous_channel_times(*STATION) == differing
                    for r in active:
                        p = expected[r.feature_id]
                        assert (r.flow, r.width, r.area, r.velocity) == (
                            p["channel_flow"],
                            p["channel_width"],
                            p["channel_area"],
                            p["channel_velocity"],
                        )
                        assert r.field_visit_id == p["field_visit_id"]
                        assert r.measurement_number == p["measurement_number"]
                        assert r.offset_m == p["channel_location_distance"]
                    target = (
                        baseline
                        if baseline
                        else {t: m for t, m in old.items() if t not in differing}
                    )
                    assert db.channel_measurements(*STATION) == [
                        target[t] for t in sorted(target)
                    ]
                    if fresh is None:
                        fresh = active
                    assert active == fresh
                    trials += 1
                finally:
                    db.close()
    return {
        "scope": "Manufactured responses, no field values or forecasts",
        "legacy_clocks": len(old),
        "legacy_row_changes_on_reversal": len(differing),
        "features": len(fresh),
        "field_visits": len({r.field_visit_id for r in fresh}),
        "negative_components": sum(r.flow < 0 for r in fresh),
        "ambiguous_clocks": len(differing),
        "fresh_calibration_rows": len(old) - len(differing),
        "preexisting_calibration_rows_retained": len(old),
        "order_and_upgrade_trials": trials,
        "distinct_component_outcomes": 1,
        "component_digest": hashlib.sha256(
            json.dumps([asdict(r) for r in fresh], sort_keys=True).encode()
        ).hexdigest(),
        "source_sha256": {
            "old_reader": digest(BASE),
            "reader": digest(usgs.__file__),
            "store": digest(fdmr_store.__file__),
            "test": digest(ROOT / "python/tests/test_usgs_components.py"),
            "replay": digest(__file__),
        },
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(summary(list(records())), indent=2, sort_keys=True))
