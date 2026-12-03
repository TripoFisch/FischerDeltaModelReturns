import gzip
from calendar import timegm

import numpy as np
import pytest

from fdmr_adapters import mrms

END = timegm((2026, 11, 30, 12, 0, 0))
AREA = {"site": "test-site", "box": [-122.001, 37.999, -121.979, 38.001]}


def test_measured_zero_counts_and_nodata_does_not():
    grid = mrms.Grid(3, 2, -122.0, 38.0, 0.01, 0.01)
    cells = np.array([0.0, 3.0, -3.0, -1.0, float("inf"), float("nan")])
    got = mrms.area_rain(grid, [AREA, {"site": "south", "box": [-122.001, 37.989, -121.979, 37.991]}],
                         lambda indices: cells[indices])
    assert got["test-site"] == mrms.AreaRain(1.5, 2, 3, 1)
    assert got["south"] == mrms.AreaRain(None, 0, 3, 0)


def test_cached_archive_respects_revision_time_and_avoids_redownloading(tmp_path):
    calls = []

    def get(url, *, reply_headers):
        calls.append(url)
        reply_headers["last-modified"] = "Mon, 30 Nov 2026 13:12:00 GMT"
        return b"original rainfall bytes"

    archive = mrms.Archive(tmp_path, get=get, clock=lambda: END + 3 * 3600)
    assert archive.get(END, as_of=END + 59 * 60) is None
    assert not calls
    assert archive.get(END, as_of=END + 3600) is None
    record = archive.get(END, as_of=END + 72 * 60)
    assert record.valid_start == END - 3600
    assert record.valid_end == END
    assert record.available_at == END + 72 * 60
    assert record.collected_at == END + 3 * 3600
    assert record.read() == b"original rainfall bytes"
    assert len(calls) == 1 and "20261130-120000.grib2.gz" in calls[0]


def test_unknown_archive_revision_cannot_establish_historic_availability(tmp_path):
    archive = mrms.Archive(tmp_path, get=lambda url, reply_headers: b"rain", clock=lambda: END + 7200)
    assert archive.get(END, as_of=END + 3600) is None
    record = archive.get(END)
    assert record.modified_at is None
    assert record.available_at == END + 7200


def test_grib_interval_product_and_mask():
    eccodes = pytest.importorskip("eccodes")
    gid = eccodes.codes_grib_new_from_samples("regular_ll_sfc_grib2")
    try:
        for key, value in {
            "discipline": 209,
            "parameterCategory": 6,
            "parameterNumber": 37,
            "Ni": 3,
            "Nj": 2,
            "latitudeOfFirstGridPointInDegrees": 38.0,
            "latitudeOfLastGridPointInDegrees": 37.99,
            "longitudeOfFirstGridPointInDegrees": 238.0,
            "longitudeOfLastGridPointInDegrees": 238.02,
            "iDirectionIncrementInDegrees": 0.01,
            "jDirectionIncrementInDegrees": 0.01,
            "dataDate": 20261130,
            "dataTime": 1200,
        }.items():
            eccodes.codes_set(gid, key, value)
        eccodes.codes_set_values(gid, [0.0, 3.0, -3.0, -1.0, 1.0, 2.0])
        blob = gzip.compress(eccodes.codes_get_message(gid))
        eccodes.codes_set(gid, "parameterNumber", 30)  # Pass 1 differs
        wrong_product = gzip.compress(eccodes.codes_get_message(gid))
    finally:
        eccodes.codes_release(gid)
    assert mrms.decode(blob, END, [AREA]) == {"test-site": mrms.AreaRain(1.5, 2, 3, 1)}
    with pytest.raises(ValueError, match="timestamp"):
        mrms.decode(blob, END + 3600, [AREA])
    with pytest.raises(ValueError, match="Pass 2"):
        mrms.decode(wrong_product, END, [AREA])
