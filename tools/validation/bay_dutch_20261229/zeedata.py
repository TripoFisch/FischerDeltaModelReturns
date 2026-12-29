"""Read the predeclared four gauges without imputing missing target samples."""

import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from fdmr_adapters import rws

from catalog import ROOT as LAB
from extract import SITES, sha, stamp

ROOT = Path(os.environ["ROOT"])
REGION = ROOT / "regions/rhine-meuse"
PRIOR = ROOT / "tools/validation/scorecard_20261225/evidence/zeeland.json"
GATE = "oosterscheldekering"
BOUT, *TARGETS = SITES
CALENDAR = {
    "ordinary": ("2026-11-22", "2026-11-24", "2026-12-08"),
    "pia": ("2023-12-20", "2023-12-21", "2023-12-23T12"),
    "continuous": ("2026-11-25T07", "2026-11-27T07", "2026-12-08"),
}


def utc(t):
    return datetime.fromtimestamp(int(t), UTC).isoformat()


def save(name, data):
    Path(name + ".json").write_text(
        json.dumps(
            data, indent=2, allow_nan=False, sort_keys=True, default=lambda x: x.item()
        )
        + "\n"
    )


def sources():
    h = json.loads((LAB / "sources.json").read_text())
    for name, expected in h["sha256"].items():
        assert sha(LAB / name) == expected, name
    result = {"rws": h, "code_and_geometry": {}}
    for p in [
        REGION / "tidal.json",
        REGION / "tidal.toml",
        ROOT / "python/fdmr_plugins/open_network/rules.py",
        ROOT / "python/fdmr_plugins/open_network/__init__.py",
        ROOT / "crates/fdmr-math/src/saint_venant/gate.rs",
        ROOT / "tools/validation/scorecard_20261225/zeeland.py",
        PRIOR,
    ]:
        result["code_and_geometry"][str(p.relative_to(ROOT))] = sha(p)
    return result


def read(period):
    sources()
    streams, details = {}, {}
    ordinary = json.loads((LAB / "ordinary.json").read_bytes())
    assert set(ordinary) == set(SITES)
    for site in SITES:
        meta = {}
        if period == "pia":
            raw = json.loads((LAB / f"pia_{site}_meting.json").read_bytes())
            [series] = raw["WaarnemingenLijst"]
            loc = series["Locatie"]
            assert loc["Code"] == site
            aq = series["AquoMetadata"]
            assert aq["Eenheid"]["Code"] == "cm" and aq["Hoedanigheid"]["Code"] == "NAP"
            rows = [(v.t, v.value, v.qualifier) for v in rws.parse(raw, 0.01)]
            meta.update(
                positions={k: loc[k] for k in ("Lat", "Lon", "Coordinatenstelsel")},
                reference="NAP",
                raw_unit="cm",
                source="Rijkswaterstaat meting",
            )
            times = [r["Tijdstip"] for r in series["MetingenLijst"]]
            assert all(t.endswith("+01:00") for t in times)
            assert sorted(
                int(datetime.fromisoformat(t).timestamp()) for t in times
            ) == [r[0] for r in rows]
            meta["zone"] = "UTC+01:00 independently checked"
        else:
            rows = ordinary[site]
            assert all(r[3] == "m" for r in rows)
            meta.update(
                reference="NAP per network, no datum field in SQLite",
                raw_unit="m",
                source="archived RWS series",
            )
        t = np.array([r[0] for r in rows], dtype=np.int64)
        z = np.array([r[1] for r in rows], dtype=float)
        clean = np.array([r[2].endswith(":00") for r in rows])
        assert (
            np.all(np.diff(t) == 600) and np.isfinite(z).all() and not (t % 600).any()
        )
        assert np.max(abs(z)) < 8.0
        change = np.flatnonzero(np.diff(z) != 0.0) + 1
        details[site] = {
            **meta,
            "rows": len(t),
            "start": utc(t[0]),
            "stop": utc(t[-1]),
            "interval_seconds": 600,
            "longest_identical_duration_minutes": 10
            * (np.diff(np.r_[0, change, len(t)]).max() - 1),
            "qualifiers": dict(Counter(r[2] for r in rows)),
            "missing_10_minute_rows_inside_bounds": 0,
        }
        streams[site] = (t, z, clean)
    return streams, details


def calendar(period):
    return tuple(map(stamp, CALENDAR[period]))
