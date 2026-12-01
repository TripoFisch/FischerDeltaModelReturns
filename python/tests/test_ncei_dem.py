"""NCEI's CUDEM adapter (#194): elevations by point, held to the 1/9
arc-second tiles, a point off them None, many points a request."""

import json

import pytest

from fdmr_adapters import ncei_dem


def test_points_off_the_tiles_are_none_and_the_order_is_kept():
    asked = []

    def post(url, form):
        pts = json.loads(form["geometry"])["points"]
        asked.append(len(pts))
        assert "ncei19" in json.loads(form["mosaicRule"])["where"]
        # The service answers only the points on its tiles, in its own order.
        return {"samples": [{"locationId": i, "value": f"{-float(i)}"} for i in range(len(pts)) if i % 3 != 2][::-1]
                + [{"locationId": 2, "value": "-9999"}]}

    pts = [(-123.9 + i * 1e-4, 46.2) for i in range(1200)]
    z = ncei_dem.bed_levels(pts, post=post, workers=2)
    assert sorted(asked) == [200, 500, 500]  # BATCH a request (asked side by side, in any order)
    assert z[0] == 0.0 and z[1] == -1.0 and z[2] is None and z[501] == -1.0
    assert len(z) == 1200


def test_a_batch_with_no_point_on_the_tiles_is_none_and_another_error_is_raised():
    none_on = {"error": {"code": 400, "message": "Invalid or missing input parameters.", "details": []}}
    assert ncei_dem.bed_levels([(-122.65, 45.45)] * 3, post=lambda u, f: none_on) == [None] * 3
    with pytest.raises(ValueError, match="busy"):
        ncei_dem.bed_levels([(-122.65, 45.45)], post=lambda u, f: {"error": {"code": 500, "message": "busy"}})
