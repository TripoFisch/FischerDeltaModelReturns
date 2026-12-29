"""Original agency observations and the production, keyed and unique-visit views."""

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime

from fdmr_adapters import usgs
from fdmr_store import ChannelMeasurement, Store

from sv_sources import raw, read, save


def year_of(t):
    return datetime.fromtimestamp(t, tz=UTC).year


STARTS = {
    year: int(datetime(year, 1, 1, tzinfo=UTC).timestamp())
    for year in range(2017, 2026)
}


@dataclass(frozen=True)
class Visit:
    m: ChannelMeasurement
    visit: str
    measurement: str
    method: str
    instrument: str
    offset: float | None
    direction: str
    material: str

    @property
    def valid(self):
        return all(
            x is not None and math.isfinite(x) and x > 0
            for x in (self.m.flow, self.m.width, self.m.area)
        )


def station(site):
    info = read("sources")["available"][site]
    return raw(site, info)["features"]


def view(p):
    q = usgs._num(p, "channel_flow", usgs.FLOW)
    if q is None:
        return None
    t = usgs.iso_utc(p["time"])
    assert STARTS[2017] <= t < STARTS[2025]
    m = ChannelMeasurement(
        t,
        q,
        usgs._num(p, "channel_area", usgs.AREA),
        usgs._num(p, "channel_width", usgs.LENGTH),
        usgs._num(p, "channel_velocity", usgs.SPEED),
    )
    try:
        distance = usgs._num(p, "channel_location_distance", usgs.LENGTH)
    except ValueError:
        distance = None
    return Visit(
        m,
        str(p.get("field_visit_id") or ""),
        str(p.get("measurement_number") or ""),
        str(p.get("measurement_type") or "Unknown"),
        str(p.get("channel_measurement_type") or "Unknown"),
        distance,
        str(p.get("channel_location_direction") or "Unknown"),
        str(p.get("channel_material") or "Unknown"),
    )


class Cached:
    def __init__(self, rows):
        self.rows = rows

    def get_json(self, url):
        assert url.startswith(usgs.BASE + "/collections/channel-measurements/items?")
        return {"features": self.rows}


def replay(site, features):
    db = Store()
    try:
        adapter = usgs.UsgsAdapter(db, client=Cached(features))
        n = adapter.fetch_channel_measurements(site)
        return n, db.channel_measurements(usgs.SOURCE, site)
    finally:
        db.close()


def select(features):
    full = []
    for f in features:
        a = view(f["properties"])
        if a is not None:
            full.append(a)
    ids = Counter(f["properties"].get("field_visit_id") for f in features)
    times = Counter(usgs.iso_utc(f["properties"]["time"]) for f in features)
    keyed = {v.m.t: v for v in full}
    normal = [keyed[t] for t in sorted(keyed)]
    unique = [v for v in normal if v.visit and times[v.m.t] == 1 and ids[v.visit] == 1]
    return full, normal, unique


def observations(site, cut=None):
    fs = station(site)
    # A cutoff applies to event time. Any visit spanning a year boundary
    # is handled in the separate leakage check, never used twice.
    if cut is not None:
        fs = [f for f in fs if usgs.iso_utc(f["properties"]["time"]) < STARTS[cut]]
    return select(fs)


def report(site):
    fs = station(site)
    full, normal, unique = select(fs)
    n, from_store = replay(site, fs)
    _, reversed_store = replay(site, list(reversed(fs)))
    assert n == len(full)
    assert [v.m for v in normal] == from_store
    assert len(reversed_store) == len(from_store)
    keyed = defaultdict(list)
    ids = defaultdict(set)
    units = defaultdict(Counter)
    clocks = Counter()
    modified = []
    for f in fs:
        p = f["properties"]
        for name, value in p.items():
            if name.endswith("_unit"):
                units[name][str(value or "-")] += 1
        if p.get("last_modified"):
            modified.append(p["last_modified"])
        time = usgs.iso_utc(p["time"])
        if p.get("field_visit_id"):
            ids[p["field_visit_id"]].add(year_of(time))
        clocks[year_of(time)] += 1
    for item in full:
        keyed[item.m.t].append(item.m)
    valid = [v for v in normal if v.valid]
    speed = [v.m for v in valid if v.m.velocity and v.m.velocity > 0]
    gap = [abs(m.velocity * m.area / m.flow - 1) for m in speed]
    dates = {
        str(y): {
            "rows": clocks[y],
            "positive": sum(year_of(v.m.t) == y for v in valid),
            "unique": sum(v.valid and year_of(v.m.t) == y for v in unique),
        }
        for y in range(2017, 2025)
    }
    return {
        "raw": len(fs),
        "usable_flow": len(full),
        "at_time": len(normal),
        "duplicate_timestamps": sum(len(a) > 1 for a in keyed.values()),
        "conflicting_timestamps": sum(len(set(a)) > 1 for a in keyed.values()),
        "reversing_order_changes": sum(
            a != b for a, b in zip(from_store, reversed_store, strict=True)
        ),
        "visits": len(ids),
        "multi_year_visits": sum(len(v) > 1 for v in ids.values()),
        "missing_visit": sum(not v.visit for v in normal),
        "zero": sum(v.m.flow == 0 for v in normal),
        "reversing": sum(v.m.flow < 0 for v in normal),
        "valid": len(valid),
        "unique_valid": sum(v.valid for v in unique),
        "years": dates,
        "modified": [min(modified), max(modified)] if modified else None,
        "velocity_pairs": len(speed),
        "velocity_gap_05": sum(g > 0.05 for g in gap),
        "velocity_gap_10": sum(g > 0.10 for g in gap),
        "units": dict(units),
        "offset_count": sum(v.offset is not None for v in valid),
        "offset_far": sum(
            v.offset is not None and abs(v.offset) > 100.0 for v in valid
        ),
        "methods": Counter(v.method for v in valid),
        "instrument": Counter(v.instrument for v in valid),
        "directions": Counter(v.direction for v in valid),
        "materials": Counter(v.material for v in valid),
    }


if __name__ == "__main__":
    result = {k: report(k) for k in read("sources")["available"]}
    totals = Counter()
    for r in result.values():
        for k, v in r.items():
            if isinstance(v, int):
                totals[k] += v
    save("measurements", {"stations": result, "totals": totals})
    print(totals)
