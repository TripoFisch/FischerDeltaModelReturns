"""Check publication filtering, matching and lead accounting against a tiny retained cycle."""

import json
import sqlite3
import zlib
from copy import deepcopy
from unittest.mock import patch

import pytest
from issued import review
from support import stamp, utc


def test_actual_publication_only():
    t = stamp("2026-12-25T18:00Z")
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE cycles(cycle,kind,recorded,made);
        CREATE TABLE publication_receipts(cycle,kind,published);
    """)
    f = {
        "issued": utc(t),
        "cutoff": utc(t - 1800),
        "datum": "NAVD",
        "inlet": "9444900",
        "inlet_observation": utc(t - 1980),
        "valid": [utc(t + h * 3600) for h in range(1, 4)],
        "stations": [
            {
                "site": "9447130",
                "last_observation": utc(t - 1800),
                "table_m": [2, 2, 2],
                "level_m": [1, 1, 1],
            }
        ],
    }
    d = {
        "region": "puget-sound",
        "publication_token": "receipt",
        "model_version": {"code": "a", "region": "b", "calibration": "c"},
        "reaches": [{"id": "tidal", "gauge_forecast": f}],
    }

    def insert(doc, i, kind="live", receipt=True):
        cycle = t - 900 * i
        encoded = zlib.compress(json.dumps(dict(doc, now=utc(cycle))).encode()).hex()
        db.execute("INSERT INTO cycles VALUES(?,?,?,?)", (cycle, kind, t + 20, encoded))
        if receipt:
            db.execute(
                "INSERT INTO publication_receipts VALUES(?,?,?)", (cycle, kind, t + 30)
            )

    insert(d, 1)
    insert(d, 2, receipt=False)
    insert(d, 3, kind="hindcast")
    insert(dict(d, reaches=[]), 4)
    insert(dict(d, publication_token=None), 5)
    points = [(t + 3420, 0.95, "NAVD"), (t + 3780, 1.05, "NAVD"), (t + 7200, 1, "MSL")]
    with patch("issued.records", return_value=points):
        x = review(db, None, t, t + 7500)["a/b/c"]
        assert x["published"] == 2 and x["absent"] == 15
        assert x["due"] == 2 and x["pending"] == 1 and x["paired"] == 1
        assert x["scores"]["9447130/1h"]["effective_lead_min"] == [59.5] * 3
        assert x["scores"]["9447130/1h"]["forecast_m"]["rmse"] == 0
        assert x["scores"]["9447130/1h"]["table_m"]["rmse"] == 1
        assert x["scores"]["9447130/2h"]["forecast_m"]["n"] == 0
        assert review(db, None, t + 60, t + 7500) == {}
        bad = deepcopy(d)
        bad["reaches"][0]["gauge_forecast"]["cutoff"] = utc(t + 1)
        insert(bad, 6)
        with pytest.raises(ValueError, match="clock"):
            review(db, None, t, t + 7500)
    db.close()
