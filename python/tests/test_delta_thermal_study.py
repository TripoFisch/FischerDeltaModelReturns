"""Offline guards for the pre-issue heat experiment, with synthetic temperatures."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/delta_thermal_20261227"


@pytest.fixture
def thermal(monkeypatch):
    # Study modules use sibling imports when executed as scripts. Keep them local.
    monkeypatch.syspath_prepend(str(HERE))
    names = ("capture", "availability", "prospective")
    old = {key: sys.modules.pop(key, None) for key in names}
    try:
        import capture, availability, prospective

        yield capture, availability, prospective
    finally:
        for key, module in old.items():
            sys.modules.pop(key, None)
            if module is not None:
                sys.modules[key] = module


def test_temperature_snapshot_obeys_cutoff_and_is_read_only(thermal, tmp_path):
    c, a, _ = thermal
    db = tmp_path / "series.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE series(id,source,site,parameter,unit)")
        conn.execute("CREATE TABLE obs(series_id,t,value,qualifier,fetched_at)")
        conn.executemany(
            "INSERT INTO series VALUES (?,'cdec',?,'water_temperature','degC')", [(1, "MAL"), (2, "MRZ")]
        )
        conn.executemany(
            "INSERT INTO obs VALUES (?, ?,11.0,NULL,?)",
            [(1, c.END, c.END), (1, c.END - 1, c.END + 1), (1, c.END + 1, c.END), (2, c.END, c.END)],
        )
    conn.close()
    before = sha256(db.read_bytes()).hexdigest()
    snapshot = c.snapshot(db)
    assert before == sha256(db.read_bytes()).hexdigest()
    assert "MRZ" not in json.dumps(snapshot)
    first = snapshot["series"][0]
    assert first["rows"] == [[c.END, 11.0, None, c.END]] and first["too_late"] == 1
    assert not a.check(snapshot)["historical_support"]


def test_never_mix_forecast_issues_or_fill_gaps_from_later_writes(thermal):
    c, a, p = thermal
    origin = p.ORIGIN
    issue = datetime.fromtimestamp(origin - 3600, timezone.utc).isoformat()
    old = datetime.fromtimestamp(origin - 7200, timezone.utc).isoformat()
    hourly = {
        k: [[origin + h * c.HOUR, v, issue, origin - 900] for h in range(128)]
        for k, v in zip(c.FIELDS, [12.0, 10.0, 0.25, 2.0], strict=True)
    }
    hourly["air_temperature"][100][1] = 13
    coverage, fields = p.weather(hourly)
    assert coverage["contiguous"] == 128
    assert fields["air_temperature"][100] == 13 and np.all(fields["air_temperature"][128:] == 12)
    assert len(p.step(dict(last=10.0, mean25=11.0), fields)) == 336
    hourly["cloud_cover"][3][2] = old
    hourly["wind_speed"][7][3] = origin + 30
    hourly["dew_point"][8][2] = "unknown"
    r = a.grid(hourly, origin)
    assert r["contiguous"] == 3 and r["hours"] == 125
    assert p.weather(hourly)[1] == {}


def test_heat_starts_need_recent_independent_hours(thermal):
    c, a, p = thermal
    o = p.ORIGIN
    rows = [[o - i * c.HOUR, 10.0, None, o - 10] for i in range(1, 21)]
    rows.append([o - c.HOUR - 900, 14.0, None, o - 10])
    assert a.water(rows, o)["ok"]
    assert p.controls(rows)["mean25"] == pytest.approx(10.1)
    assert p.controls(rows)["last"] == 10
    rows[-2][3] = o + 1
    assert not a.water(rows, o)["ok"] and a.water(rows, o, False)["ok"]
    with pytest.raises(ValueError):
        p.controls(rows)
    assert not a.water([[o - i * c.HOUR, 10.0, None, o - 10] for i in range(3, 24)], o)["ok"]


def test_registered_receipts_contain_no_private_curves():
    audit = json.loads((HERE / "availability.json").read_bytes())
    assert len(audit["starts"]) == 31 and sum(x["mature"] for x in audit["starts"]) == 17
    assert not audit["historical_support"] and audit["mature_eligible"] == 0
    assert not any(r["weather"]["hours"] for r in audit["starts"])
    receipt = json.loads((HERE / "receipt.json").read_bytes())
    assert (
        receipt["weather"]["issue"]
        <= receipt["snapshot"]["retrieved"]
        <= receipt["sealed"]
        < receipt["origin"]
    )
    assert receipt["weather"]["contiguous"] == 184 and receipt["targets_per_site"] == 336
    assert len(receipt["checks"]) == 5 and len(receipt["inflows"]) == 4 and receipt["eligible"]
    assert "curves" not in receipt and len(receipt["file_sha256"]) == 64
