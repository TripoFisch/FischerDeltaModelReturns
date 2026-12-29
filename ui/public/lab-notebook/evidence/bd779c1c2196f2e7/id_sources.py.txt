"""Exact, offline 2017–24 survey features and non-destructive identity groups."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from sv_measure import STARTS, Visit, station, view
from sv_sources import CACHE
from sv_sources import read as previous

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
ROOT = HERE.parents[2]
SV = VAL / "bay_channel_surveys_20261229"
FREEPORT = "11447650"
BYPASS = "11453000"
WHEATLAND = "11424000"


def read(name):
    return previous(name, HERE)


def save(name, item):
    (HERE / (name + ".json")).write_text(
        json.dumps(item, allow_nan=False, indent=1, default=lambda x: x.item()) + "\n"
    )


def checksum(b):
    return sha256(b).hexdigest()


def digest(path):
    return checksum(path.read_bytes())


def stable(item):
    return json.dumps(item, allow_nan=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class Feature:
    site: str
    id: str
    v: Visit
    channel: str
    updated: float
    point: tuple | None
    original: dict

    @property
    def m(self):
        return self.v.m

    @property
    def t(self):
        return self.m.t

    @property
    def props(self):
        return self.original["properties"]

    @property
    def key(self):
        return self.site, self.t

    @property
    def visit(self):
        return self.site, self.v.visit

    @property
    def measurement(self):
        return *self.visit, self.v.measurement

    @property
    def joint(self):
        return *self.measurement, self.t


def exact(text):
    t = datetime.fromisoformat(text)
    assert t.tzinfo
    return t.timestamp()


def unpack(src):
    props = src["properties"]
    place = props["monitoring_location_id"]
    assert place.startswith("USGS-")
    s = place.removeprefix("USGS-")
    code = src["id"]
    assert props["id"] == code and code
    v = view(props)
    point = src["geometry"]
    if point is not None:
        assert point["type"] == "Point"
        point = tuple(point["coordinates"][:2])
    assert STARTS[2017] <= v.m.t < STARTS[2025]
    return Feature(
        s, code, v, props["channel_name"], exact(props["last_modified"]), point, src
    )


def inputs():
    expected = previous("chosen")["inputs"]
    assert all(digest(CACHE / k) == h for k, h in expected.items())
    return expected


@lru_cache
def archive():
    inputs()
    return {
        s: [unpack(f) for f in station(s)] for s in previous("sources")["available"]
    }


@lru_cache
def rows():
    return [v for k, r in archive().items() for v in r]


def by(rows, key):
    d = defaultdict(list)
    for r in rows:
        d[key(r)].append(r)
    return d


def groups(rows, name):
    return by(rows, lambda r: getattr(r, name))


def keyed(rows):
    d = {r.key: r for r in rows}
    return [d[k] for k in sorted(d)]


def report():
    data = rows()
    assert len(data) == 2066 and len({r.id for r in data}) == len(data)
    assert all(r.site == s for s, vv in archive().items() for r in vv)
    digest0 = checksum(stable([r.original for r in data]).encode())
    save(
        "sources",
        {
            "archived_inputs": inputs(),
            "parent_archive": digest(SV / "sources.json"),
            "fingerprint": digest0,
            "sites": {s: len(v) for s, v in archive().items()},
        },
    )
    print(
        len(data),
        len(groups(data, "visit")),
        len(groups(data, "measurement")),
        len(groups(data, "joint")),
    )


if __name__ == "__main__":
    report()
