import json

import pytest
from grain_audit import verified
from river_sites import FREEPORT, VERNALIS
from transfer_station import MODEL, TRAINING, matching, transfer
from transfer_station import test_intervals as phases


def test_exact_station():
    r = {
        "Location_Identifier": VERNALIS,
        "Location_Name": "SAN JOAQUIN R NR VERNALIS CA",
        "Location_Latitude": "37.67601",
        "Location_Longitude": "-121.26629",
    }
    assert matching(r)
    assert not matching({**r, "Location_Identifier": FREEPORT})
    with pytest.raises(ValueError):
        matching({**r, "Location_Name": "Mossdale"})


def test_external_reference():
    m = json.loads(verified(MODEL, TRAINING).read_bytes())
    days = [("2025-07-03", (40.0, 35.0, 42.0)), ("2025-07-04", (50.0, 40.0, 30.0))]
    out = phases(days, m)
    forward = out["results"]["forward"]
    assert forward["later"]["groups"]["all"]["particle"]["n"] == 1
    assert forward["all"]["groups"]["low"]["particle"]["n"] == 1
    assert forward["later"]["groups"]["all"]["fixed"]["mean_width"] == 52.0
    assert not any(out["passes"].values())


def test_empty():
    m = json.loads(verified(MODEL, TRAINING).read_bytes())
    p = transfer([], m["forward"])
    assert not p["guards"]["particle"]["all"] and p["groups"]["high"]["fixed"]["n"] == 0
