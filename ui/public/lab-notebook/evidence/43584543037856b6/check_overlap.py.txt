from datetime import UTC, datetime

import numpy as np
import pytest
from overlap import CFS, ORIGIN, archive_rows, cases, same


def test_sensor_duplicate_and_sentinel():
    r = {
        "monitoring_location_id": "USGS-1",
        "time": datetime.fromtimestamp(ORIGIN, UTC).isoformat(),
        "parameter_code": "00060",
        "statistic_id": "00011",
        "unit_of_measure": "ft^3/s",
        "value": 20.0,
    }
    for k in ("11390500",):
        r["monitoring_location_id"] = "USGS-" + k
        assert archive_rows([r], k)[0][ORIGIN] == 20 * CFS
        assert not archive_rows([r, {**r, "value": 25.0}], k)[0]
        assert not archive_rows([{**r, "value": -9999.0}], k)[0]
        assert not archive_rows([{**r, "qualifier": ["flagged"]}], k)[0]
        with pytest.raises(ValueError):
            archive_rows([{**r, "unit_of_measure": "CFS"}], k)


def test_signed_cut_and_cancelled_interior():
    q = {
        k: np.ones(2) * v
        for k, v in {
            "GRL": 2.0,
            "11421000": 4.0,
            "FSB": 7.0,
            "11390500": 10.0,
            "11424000": 3.0,
            "11425500": 25.0,
            "11446500": 1.0,
            "11447650": 24.0,
            "CDR": 5.0,
            "RCS": -1.0,
            "FWB": 2.0,
        }.items()
    }
    z = cases(q, 900)
    assert z["direct"]["middle"]["mean"] == 5.0
    assert z["expanded"]["middle"]["mean"] == 1.0
    assert z["expanded"]["through_freeport"]["mean"] == 0.0
    q["FSB"] *= 5
    q["11425500"] *= 2
    assert cases(q, 900)["expanded"]["through_freeport"]["mean"] == 0.0


def test_exact_match_no_clock_shift():
    r = same({1: 2.0, 2: 3.0}, {1: 2.0, 3: 4.0})
    assert r["shared"] == 1 and r["archive_only"] == 1 and r["gauge_only"] == 1
