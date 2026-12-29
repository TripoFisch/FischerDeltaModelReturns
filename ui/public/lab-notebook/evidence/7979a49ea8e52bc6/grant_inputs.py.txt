"""Auditable in-memory gauge reader. Only named archives, no network."""

import csv
import json
import os
from calendar import monthrange
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np

DATA = Path(os.environ["USGS"])
PRIOR = Path(os.environ["ROOT"]) / "tools/validation/bay_reaches_20261229"
HERE = Path(__file__).resolve().parent
SITES = {"grant": "11313240", "old": "11313405", "middle": "11312676"}
WINDOWS = {
    2026: (7, 11),
    2024: (2, 6, 7, 8),
    2023: (2, 7),
    2022: (2, 7),
    2020: (11,),
    2016: (11,),
    2021: (7,),
    2019: (7,),
}
PLANS = {
    "direction-plan.md": "2dbd293a8da042c2a424ade04305b9ee9ab8a69f221b81d6b594b6f36fb4c10b",
    "mechanism-plan.md": "976aebcea68d060b69f8476676aae188a84e64ecb56fbd0e27849903491eb076",
    "operations-plan.md": "1f3f1cf181b4e3788c403c204965408c5d32a1d9072379d5de4180a1b3ac109c",
    "pumps-plan.md": "e9a6069d8510bcad2898f0b97c1baf7d02b97edf7461fd7110929d2c53da5ab8",
    "season-plan.md": "df47a35bfb44f1b93509013ca9e52ab635fa3bf4a3587eca4de8759fa5fdab4d",
    "transfer-plan.md": "d83c3e208ce09c99d1d8d36d3561ad2889646da632b5c5148ef05eba7b1197a7",
}
TERM = "e0ccf6c54c5bd2eb3af1646c3e63ea88470dac0ad40b0925e528e171b354afb4"
STEP = 900


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def table():
    p = HERE / "term91.csv"
    assert digest(p) == TERM
    with p.open() as f:
        rows = list(csv.DictReader(f))
    d = datetime(2024, 6, 1)
    assert len(rows) == 92
    for i, x in enumerate(rows):
        assert x["date"] == (d + timedelta(days=i)).date().isoformat()
    return {x["date"]: (float(x["state_17"]), float(x["forebay_18"])) for x in rows}


def source(year):
    assert year in WINDOWS
    old = year in (2019, 2021)
    name = ("flow-earlier-" if old else "discharge-archive-") + str(year) + ".json"
    data = json.loads((PRIOR / name).read_text())
    if old:
        return {
            s: [v for k, v in data.items() if k.endswith("-" + s)]
            for s in SITES.values()
        }
    return {s: data[s]["sources"] for s in SITES.values()}


def input_files(year):
    receipts = source(year)
    for key, site in SITES.items():
        for item in receipts[site]:
            if "sha256" not in item:
                continue
            name = item["file"]
            assert name.startswith(f"{site}_{year}-") and name == Path(name).name
            # Only a response intersecting at least one registered month.
            start = datetime.fromisoformat(name[9:19])
            if not any(
                start <= datetime(year, m, monthrange(year, m)[1]) + timedelta(days=1)
                and start + timedelta(days=45) >= datetime(year, m, 1)
                for m in WINDOWS[year]
            ):
                continue
            path = DATA / name
            assert digest(path) == item["sha256"], name
            yield key, site, path, item


def readings(year):
    seen = {k: {} for k in SITES}
    for key, site, p, item in input_files(year):
        body = json.loads(p.read_bytes())
        assert len(body["features"]) == item["rows"]
        for f in body["features"]:
            r = f["properties"]
            assert r["monitoring_location_id"] == "USGS-" + site
            assert r["parameter_code"] == "00060" and r["unit_of_measure"] == "ft^3/s"
            d = datetime.fromisoformat(r["time"])
            assert d.utcoffset() == timedelta(0)
            t = int(d.timestamp())
            assert t % STEP == 0 and d.year == year
            status = r["approval_status"]
            if r["value"] is None or status not in ("Approved", "Provisional"):
                continue
            q = float(r["value"]) * 0.3048**3
            assert abs(q) < 20_000
            old = seen[key].get(t)
            assert old is None or old[0] == q, (site, t)
            seen[key][t] = (q, bool(r.get("qualifier")), status == "Approved")
    return seen


def grid(raw, year, month, offset=8):
    # Local-standard midnight in UTC. No implicit browser conversion.
    start = datetime(year, month, 1, offset, tzinfo=UTC)
    t = int(start.timestamp()) + STEP * np.arange(96 * monthrange(year, month)[1])
    values = {}
    for key, points in raw.items():
        values[key] = np.array([points.get(i, (np.nan, 0, 0)) for i in t])
    return values
